# [Maya][api-v2] Garantir agente ativo da Maya e devolver erros claros em vez de resposta falsa (KAN-196)

- Slug: `kan-196-maya-agente-ativo-erros-claros`
- Status: `rascunho`
- Data: 2026-12-05
- Última atualização: 2026-12-05
- Responsável: Developer MayahTrip
- Repositório: `mayahtrip-backend`
- Docs relacionados: `.docs/QA.md` §3 API; PHP `TripChatController.php` L270-318, `MayaBDrawerAgenteService.php`, `AgenteIAMayaBDrawerSeeder.php` (só leitura)
- Specs relacionadas: irmãs ainda não gravadas: `kan-197-maya-contexto-historico-boas-vindas`, `kan-198-app-chat-maya-drawer`
- Issue: [KAN-196](https://mayahtripdev.atlassian.net/browse/KAN-196) · story [KAN-195](https://mayahtripdev.atlassian.net/browse/KAN-195) · épico [KAN-188](https://mayahtripdev.atlassian.net/browse/KAN-188)
- Dependência: nenhuma (o cliente OpenAI partilhado da KAN-190 ainda não está na main; esta fatia só tipa os erros no fetch do módulo maya)

## 1. Contexto

**Problema:** no HML a Maya devolvia 409 «Nenhum agente ativo» (KAN-182) porque `maya.maya_model_configs` estava vazia. Quando a OpenAI falha, `maya.use-case.ts` troca a falha por `RESPOSTA_FALLBACK` («Posso tirar a dúvida…»), grava essa frase como resposta da Maya e conta na cota: o viajante acha que a Maya respondeu.

**Quem sente:** viajante (Free e PRO) no drawer da viagem; QA no mayahtrip-hml.

**Fatos:** o PHP lê o agente `trip_advisor` do BD (timeout 30 s) e, se falhar, devolve uma desculpa explícita com `metadata.error`. No app novo a Maya **não edita o roteiro** (regra do Jean, 05/12): é só conversa.

## 2. Necessidade de negócio

P0 do Jean. Sem agente semeado e sem erro honesto, a conversa com a Maya (centro do PRO) não funciona nem diz porquê. Bloqueia KAN-197 e KAN-198.

## 3. Objetivo e resultado observável

1. Depois de `npm run migration:run` num BD sem agente ativo `trip_advisor`, existe um agente ativo e a Maya responde de verdade.
2. Falha da OpenAI (chave ausente, 401, 429, 5xx, timeout, resposta vazia) → `503` com `code: maya_unavailable` e a desculpa do PHP no idioma do usuário; nada gravado como resposta da Maya; cota intacta; a mensagem do usuário fica gravada.
3. Sem agente ativo → `409` com `code: agent_missing`.
4. Sucesso grava em `maya.maya_usage` os tokens reais devolvidos pela OpenAI.

## 4. Usuários e permissões

| Persona/papel | O que pode fazer | Restrições |
| ------------- | ---------------- | ---------- |
| Viajante logado | Envia mensagem à Maya (com ou sem viagem) | Cota diária Free/PRO inalterada |
| Admin | Gerir agentes em `/admin/maya/models` | A migration não altera agentes dele |
| QA | Captura HTTP e SELECTs | Sem tokens, chaves nem texto pessoal nas evidências |

## 5. Escopo

### 5.1 Dentro do escopo

- Migration idempotente que semeia o agente `trip_advisor` («Maya drawer»: openai, `gpt-4o-mini`, temperature 0.2, max_tokens 800, timeout 30 s, prompt do drawer do PHP sem placeholders) só se não houver agente ativo `trip_advisor`.
- Erros tipados da chamada OpenAI no módulo maya e o código HTTP/`code` estável.
- Tokens reais em `maya_usage`.
- Log estruturado da falha (modelo, motivo, status HTTP, latência), sem texto do usuário nem chave.
- Sandbox do admin também deixa de devolver a frase falsa.

### 5.2 Fora de escopo

- Contexto da viagem, histórico, boas-vindas e limpar conversa (`kan-197-…`).
- Tela do chat no app (`kan-198-…`).
- Qualquer edição do roteiro pela Maya (regra do Jean, 05/12).
- Trocar para o cliente OpenAI partilhado da KAN-190 (ainda não está na main).
- `.env`, Keys/, valores de chaves.

## 6. Comportamento esperado

- Envio: valida agente → cota → grava mensagem do usuário → chama OpenAI (timeout do agente, padrão 30 s).
- OK: grava resposta `assistant` com o modelo; grava `maya_usage` com `prompt_tokens`/`completion_tokens` da OpenAI (se a OpenAI não devolver `usage`, cai para o tamanho em caracteres).
- Falha: `503 { code: 'maya_unavailable', message: <desculpa localizada>, conversationId }`. A desculpa é a do PHP: pt «Desculpe, estou com dificuldades para responder no momento. Pode tentar novamente?», en e es traduzidas. Nenhuma linha `assistant`, nenhuma linha `maya_usage`.
- Sem agente ativo: `409 { code: 'agent_missing', message }`.
- Outros erros mantêm o contrato atual e passam a ter `code` (`conversation_not_found`, `trip_not_found`, `quota_exceeded`).

## 7. Critérios de aceite

- [ ] **AC-O1** — Dado o BD do mayahtrip-hml após `npm run migration:run`, sem configurar nada no admin, quando envio uma mensagem à Maya, então recebo resposta real do ChatGPT (não 409); verificado por resposta HTTP mascarada + `SELECT model_name, is_active, configuration FROM maya.maya_model_configs` + teste da migration.
- [ ] **AC-O2** — Dada a chave da OpenAI inválida (só no teste local), quando envio uma mensagem, então `503` com `code: maya_unavailable` e a desculpa no idioma do usuário; `maya_usage` não aumenta; nenhuma linha `assistant` com `RESPOSTA_FALLBACK`; verificado por teste unitário + (hml) HTTP e SELECTs.
- [ ] **AC-O3** — Dados todos os agentes desativados, quando envio uma mensagem, então `409` com `code: agent_missing`; verificado por teste do controller + (hml) HTTP.
- [ ] **AC-O4** — Dado um agente configurado pelo admin antes da migration, quando rodo a migration, então o agente do admin continua igual; verificado por teste da migration (SQL só `INSERT … WHERE NOT EXISTS`) + (hml) SELECT antes/depois.
- [ ] **AC-D1** — Dada uma resposta OK, quando consulto `maya.maya_usage`, então tem os tokens reais da OpenAI; verificado por teste unitário + SELECT.

## 8. Premissas e decisões

| ID  | Tipo     | Descrição | Dono | Validação |
| --- | -------- | --------- | ---- | --------- |
| D-1 | decisão  | Falha da OpenAI → 503 (o ticket aceita 503 ou 200 com error; 503 é inequívoco para o app). | Dev | AC-O2 |
| D-2 | decisão  | Valores do agente semeado seguem o ticket (temp 0.2, max 800, 30 s), não o seeder PHP (0.1/1000). | Jean (ticket) | AC-O1 |
| D-3 | decisão  | Prompt semeado = instruções do drawer PHP sem a secção de placeholders; o contexto da viagem é anexado pelo api-v2 (KAN-197 completa). | Dev | revisão |
| D-4 | decisão  | A migration semeia se não houver agente **ativo** `trip_advisor` (texto do ticket); nunca faz UPDATE/DELETE. | Jean (ticket) | AC-O4 |
| P-1 | premissa | Locales do usuário: `pt-BR`, `en`, `es` (pt-PT foi removido); outro locale cai em pt. | Dev | `identity.user_preferences` |

## 9. Impactos

| Área                   | Impacto |
| ---------------------- | ------- |
| Arquitetura/contratos  | Novo `503 maya_unavailable`; `code` nos erros da Maya. App (KAN-198) consome; KAN-182 já trata 409. |
| Dados                  | 1 linha nova em `maya.maya_model_configs` quando não há agente ativo `trip_advisor`. Rollback: a migration `down` apaga só a linha que semeou (marcada `seededBy: KAN-196`). |
| UI/UX e acessibilidade | nenhum neste incremento. |
| Segurança              | Log sem chave nem texto do usuário; mensagens ao usuário sem detalhe técnico. |
| Observabilidade        | Log JSON `evento: maya_openai_falha` com modelo, motivo, status e latência. |

## 10. Plano de testes

- Unitário (vitest): AC-O1 a O4 e AC-D1; regressão dos testes atuais do módulo maya; `tsc --noEmit`.
- Integração: hml (QA) com curl e SELECTs.
- Manual no frame 390×844: não se aplica (API).

## 11. Riscos e abertos

- Se o admin desativou de propósito o agente `trip_advisor` antes da migration, a migration semeia um novo ativo (texto do ticket). Não bloqueante; o admin pode desativá-lo depois.
- Pergunta não bloqueante: alinhar mais tarde a Maya ao cliente OpenAI partilhado (KAN-190) quando ele chegar à main.

## 12. Resultado

A Maya responde de verdade num BD recém-migrado e, quando não consegue, diz isso com `maya_unavailable` sem gastar cota nem gravar resposta falsa.
