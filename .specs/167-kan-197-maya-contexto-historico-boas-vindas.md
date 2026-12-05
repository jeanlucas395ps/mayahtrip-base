# [Maya][api-v2] Montar contexto da viagem, histórico e boas-vindas da Maya como no PHP (KAN-197)

- Slug: `kan-197-maya-contexto-historico-boas-vindas`
- Status: `rascunho`
- Data: 2026-12-05
- Última atualização: 2026-12-05
- Responsável: Developer MayahTrip
- Repositório: `mayahtrip-backend`
- Docs relacionados: `.docs/BUSINESS/27-maya.md`, `.docs/BUSINESS/35-idioma-e-moeda.md`, `.specs/029-maya.md`; PHP `TripChatController.php` L27-462 (só leitura)
- Specs relacionadas: `kan-196-maya-agente-ativo-erros-claros` (`166-…`); irmã ainda não gravada: `kan-198-app-chat-maya-drawer`
- Issue: [KAN-197](https://mayahtripdev.atlassian.net/browse/KAN-197) · story [KAN-195](https://mayahtripdev.atlassian.net/browse/KAN-195) · épico [KAN-188](https://mayahtripdev.atlassian.net/browse/KAN-188)
- Dependência: `166-…` (agente ativo e `maya_unavailable`)

## 1. Contexto

**Problema:** o api-v2 manda à OpenAI as últimas 10 mensagens (incluindo a atual) e um contexto curto (título, datas, destinos, paradas). Faltam os campos do prompt do PHP, o resumo da conversa, a instrução de idioma, as boas-vindas, o limite de 2000 caracteres, a conversa única por viagem e o limpar histórico.

**Quem sente:** viajante no drawer da viagem; QA no mayahtrip-hml.

**Fatos:** no PHP o histórico é por viagem, o system prompt é um template com placeholders (`{trip_name}`, `{destination}`, …, `{conversation_summary}`, vazio = «Não informado»), o resumo usa as últimas 5 mensagens com 100 caracteres, e o GET sem mensagens devolve as boas-vindas. No app novo a Maya **não edita o roteiro** (Jean, 05/12): é só conversa.

## 2. Necessidade de negócio

P0 do Jean: a Maya precisa conhecer a viagem e lembrar a conversa para ser útil. Bloqueia a tela do chat no app (KAN-198).

## 3. Objetivo e resultado observável

1. O system prompt traz o prompt do agente + os campos da viagem do PHP + paradas + resumo + instrução de idioma.
2. O payload tem no máx. 10 mensagens de histórico e a atual uma vez só, dentro de um teto de ~10000 tokens.
3. 1 conversa por (usuário, viagem), reaproveitada.
4. GET da conversa da viagem sem mensagens → boas-vindas em pt-BR/en/es com o primeiro nome.
5. Mensagem fora de 1-2000 caracteres → 422 com mensagem clara.
6. Limpar apaga as mensagens da conversa da viagem; o próximo GET volta às boas-vindas.
7. Viagem de outra pessoa → 404 sem gravar nada.

## 4. Usuários e permissões

| Persona/papel | O que pode fazer | Restrições |
| ------------- | ---------------- | ---------- |
| Participante da viagem (dono ou convidado ativo) | Ler, enviar e limpar a própria conversa da viagem | Conversa é por usuário; cota diária inalterada |
| Não participante | — | 404 `trip_not_found` em todas as rotas, nada gravado |
| QA | HTTP + SELECTs | Sem tokens nem dados reais nas evidências |

## 5. Escopo

### 5.1 Dentro do escopo

- Rotas: `GET /v1/maya/trips/:tripId/conversation`, `POST /v1/maya/trips/:tripId/messages`, `DELETE /v1/maya/trips/:tripId/conversation`.
- `POST /v1/maya/conversations` com `tripId` passa a reaproveitar a conversa da viagem.
- Montagem do system prompt, resumo, idioma, teto de tokens (AC-D1).
- Validação 422 nas rotas de mensagem da Maya.
- Log do contexto sem dados pessoais (só campos preenchidos/vazios e contagens).

### 5.2 Fora de escopo

- Tela do chat no app (`kan-198-…`).
- Qualquer edição de viagem ou roteiro pela Maya.
- Summarizer por IA do chat híbrido (o resumo aqui é o do drawer: últimas 5 mensagens).
- Novos campos na viagem (objetivo, transporte): o modelo atual não os tem → «Não informado».

## 6. Comportamento esperado

- **Enviar:** agente → cota → (viagem alheia → 404, nada gravado) → conversa da viagem (reaproveita ou cria) → lê as 10 mensagens anteriores → grava a do usuário → system prompt → corta o histórico mais antigo até system + histórico + atual ≤ 10000 tokens (≈ caracteres/4) → OpenAI com `[system, …histórico, atual]`.
- **System prompt:** se o prompt do agente tiver placeholders do PHP, são substituídos; senão o bloco «INFORMAÇÕES DA VIAGEM» é anexado. Campos: nome, destino(s), origem (cidade do perfil), ida/volta dd/mm/aaaa, duração em dias, objetivo, companhia (adultos/crianças e total), transporte, estilo (ritmo da última geração), orçamento com moeda, tipo (nacional/internacional pelo país do perfil × país dos destinos), paradas do roteiro ativo e resumo. Vazio = «Não informado». Por fim: «IDIOMA: responda sempre em <idioma da interface>».
- **GET da viagem:** com mensagens, devolve-as em ordem; sem mensagens, `welcome: true` e 1 mensagem `assistant` (id null) com as boas-vindas traduzidas. As boas-vindas não são gravadas.
- **Limpar:** apaga feedback e mensagens das conversas do usuário naquela viagem (mantém a conversa e o `maya_usage`); devolve `{tripId, cleared}`.
- **422:** `{code: 'invalid_message', message: 'A mensagem é obrigatória e deve ter entre 1 e 2000 caracteres.'}`; texto aparado antes de validar.

## 7. Critérios de aceite

- [ ] **AC-O1** — Dada uma viagem PRO Lisboa 12-16/03 com 2 adultos e orçamento, quando pergunto «para onde vou, quando e com quantas pessoas?», então a resposta cita Lisboa, as datas e 2 pessoas; verificado por teste do system prompt + log `maya_contexto` (sem dados) + (hml) resposta.
- [ ] **AC-O2** — Dadas 3+ trocas, quando faço uma pergunta dependente, então o payload tem ≤ 10 mensagens de histórico em ordem e a atual uma vez só; verificado por teste unitário do payload.
- [ ] **AC-O3** — Dada uma viagem sem mensagens, quando faço GET da conversa da viagem, então recebo as boas-vindas em pt-BR, en ou es conforme o idioma do usuário; verificado por teste + (hml) 3 respostas JSON.
- [ ] **AC-O4** — Dada uma mensagem de 2001 caracteres, quando envio, então 422 com a mensagem clara; verificado por teste HTTP + (hml) resposta.
- [ ] **AC-O5** — Dada a viagem de outro usuário, quando envio com esse tripId, então 404 e nenhuma linha gravada; verificado por teste + (hml) resposta e SELECT.
- [ ] **AC-O6** — Dado histórico existente, quando chamo o limpar, então a conversa da viagem fica sem mensagens e o próximo GET volta às boas-vindas; verificado por teste + (hml) respostas HTTP.
- [ ] **AC-D1** — Dada conversa com > 40 mensagens, quando envio mais uma, então o contexto respeita o teto de 10000 tokens cortando o mais antigo; verificado por teste unitário.

## 8. Premissas e decisões

| ID  | Tipo     | Descrição | Dono | Validação |
| --- | -------- | --------- | ---- | --------- |
| D-1 | decisão  | Boas-vindas sem a frase do PHP «Em breve poderei fazer alterações na sua viagem…», porque a Maya não edita o roteiro (Jean, 05/12). | Jean | AC-O3 |
| D-2 | decisão  | Boas-vindas devolvidas pelo GET sem gravar (o PHP gravava): assim o limpar volta às boas-vindas e o histórico enviado à OpenAI só tem conversa real. | Dev | AC-O3/O6 |
| D-3 | decisão  | Conversa por (usuário, viagem), como pede o ticket (o PHP era por viagem). | Jean (ticket) | AC-O2 |
| D-4 | decisão  | Rotas novas sob `/v1/maya/trips/:tripId/…`; as rotas atuais continuam. | Dev | contrato |
| D-5 | decisão  | Validação de mensagem responde 422 também em `/maya/conversations` e `/maya/conversations/:id/messages` (antes 400). | Dev | AC-O4 |
| D-6 | decisão  | Teto de tokens estimado por caracteres/4 (sem tokenizer). | Dev | AC-D1 |
| P-1 | premissa | Origem = `home_city_label` do perfil; estilo = ritmo da última geração; objetivo e transporte não existem no modelo → «Não informado». | Dev | revisão |

## 9. Impactos

| Área                   | Impacto |
| ---------------------- | ------- |
| Arquitetura/contratos  | 3 rotas novas; 422 `invalid_message` nas rotas de mensagem; resposta do GET com `welcome`. App (KAN-198) consome. |
| Dados                  | Sem migration. Limpar faz DELETE em `maya_messages`/`maya_feedback` só das conversas do usuário naquela viagem. |
| UI/UX e acessibilidade | nenhum neste incremento. |
| Segurança              | 404 sem vazar existência; o log não leva prompt, texto nem dados da viagem; instrução anti-injeção no prompt semeado (166). |
| Observabilidade        | Log JSON `maya_contexto` (locale, campos ok/vazio, contagens de histórico). |

## 10. Plano de testes

- Unitário (vitest): AC-O1 a O6 e AC-D1; domínio do contexto; regressão do módulo maya; `tsc --noEmit`.
- Integração: hml (QA) com curl e SELECTs.
- Manual no frame 390×844: não se aplica (API).

## 11. Riscos e abertos

- Clientes que esperavam 400 na validação da Maya passam a receber 422 (o app novo ainda não tem a tela; KAN-198).
- Pergunta não bloqueante: criar campos de objetivo e transporte na viagem num ciclo futuro?

## 12. Resultado

A Maya responde com o contexto completo da viagem e a memória da conversa, saúda no idioma do usuário, recusa mensagens fora do limite com 422 e limpa o histórico da viagem sob pedido.
