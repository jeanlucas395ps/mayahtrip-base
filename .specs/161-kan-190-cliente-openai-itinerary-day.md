# [Roteiro IA][api-v2] Cliente OpenAI partilhado com agente configurável, timeout e retry (KAN-190)

- Slug: `kan-190-cliente-openai-itinerary-day`
- Status: `rascunho`
- Data: 2026-12-03
- Última atualização: 2026-12-03
- Responsável: Developer MayahTrip
- Repositório: `mayahtrip-backend`
- Docs relacionados: `.docs/ARCHITECTURE.md`, `.docs/QA.md` §3 API
- Specs relacionadas: fatias irmãs do épico KAN-187 ainda não gravadas (`kan-191-gerar-roteiro-dia-a-dia`, `kan-192-resolver-lugar-redis-bd-places`, `kan-193-sse-progresso-geracao`, `kan-194-app-geracao-dias-corridos`); relacionadas: `kan-153-distribuir-paradas-roteiro-sugerido` (`143-…`), `kan-170-roteiro-zero-paradas-apos-geracao` (`142-…`)
- ADRs relacionados: `mayahtrip-backend/adrs/0023-geracao.md`
- Issue: [KAN-190](https://mayahtripdev.atlassian.net/browse/KAN-190) · épico [KAN-187](https://mayahtripdev.atlassian.net/browse/KAN-187)
- Dependência: nenhuma (é a base do épico)

## 1. Contexto

**Problema:** a api-v2 chama a OpenAI com dois `fetch` soltos (`geracao-progressiva.service.ts` e `maya.use-case.ts`). Os erros são engolidos (`return []` / `return null`). Não há cliente partilhado, nem retry, nem agente de tipo `itinerary_day`, e `maya_usage` grava comprimento de texto em vez dos tokens reais de `usage`.

**Quem sente:** geração de roteiro com IA (fluxo PRO) e a Maya; o QA no mayahtrip-hml.

**Fatos:**

1. O PHP centraliza em `ChatGptService` / `ChatGpt5CallerService` com agente vindo do BD, log e classificação de erro (retryable em 429, 5xx e timeout).
2. A tabela `maya.maya_model_configs` já existe (`configuration.conversationType`, `is_active`).
3. Inserir um segundo agente ativo sem filtrar por tipo faria a Maya deixar de usar o agente dela.

## 2. Necessidade de negócio

P0 do Jean (03/12/2026): o roteiro com IA é o centro do PRO. Sem cliente estável (timeout, retry, agente, erro tipado) as fatias seguintes do épico não fecham.

## 3. Objetivo e resultado observável

1. Um `OpenAiCliente` injetável usado pelo roteiro e pela Maya.
2. Retry até 2 novas tentativas (backoff 1 s e 3 s) só em 429, 5xx e timeout; 4xx (exceto 429) falha na 1.ª tentativa com `ErroOpenAi`.
3. Migration compatível semeia o agente ativo `itinerary_day` (`gpt-4o-mini`, temperature 0.1, timeout 180 s, `json_object`) se não existir, sem alterar o agente da Maya.
4. Sem `OPENAI_API_KEY`, o cliente lança `ChaveAusente` (não lista vazia silenciosa).
5. `maya_usage` passa a gravar tokens reais de `usage`.

## 4. Usuários e permissões

| Persona/papel | O que pode fazer | Restrições |
| ------------- | ---------------- | ---------- |
| Serviços internos (roteiro, Maya) | Chamar o cliente com tipo de agente e mensagens | Não recebem nem logam a chave |
| Admin Maya | Continua a gerir agentes em `/v1/admin/maya/models` | O seed não desativa nem reescreve o agente da Maya |
| QA | Corre `migration:run` e inspeciona `maya.maya_model_configs` / testes unitários | Sem imprimir segredos; mayahtrip-hml local |

## 5. Escopo

### 5.1 Dentro do escopo

- Cliente NestJS injetável: lê o agente ativo do tipo pedido; entrada (mensagens, `response_format`, timeout, max tokens); saída `{conteúdo, modelo, tokens de usage, latência}` ou erro tipado (`AgenteAusente`, `ChaveAusente`, `Timeout`, `LimiteOpenAi`, `RespostaInvalida`, `ErroOpenAi`).
- Retry: até 3 tentativas no total, backoff 1 s e 3 s, só 429 / 5xx / timeout.
- Log estruturado por tentativa: tamanhos, modelo, status, latência, `tentativa`. Sem a chave e sem o texto completo do utilizador.
- Migration segura e idempotente do agente `itinerary_day`.
- A Maya e o caminho de geração que hoje faz `fetch` direto passam a usar o cliente; a Maya filtra o agente por tipo (com fallback que exclui `itinerary_day`) para não partirmos o drawer.
- `maya_usage` grava `prompt_tokens` / `completion_tokens` de `usage`.

### 5.2 Fora de escopo

- Streaming de tokens.
- Geração dia a dia em dias corridos (KAN-191).
- Resolução Redis → BD → Places (KAN-192).
- Contrato SSE de progresso / `agent_missing` no POST generate (KAN-193).
- UI do app (KAN-194).
- Chat Maya do épico KAN-188.
- Abrir, imprimir ou commitar `.env`, `Keys/`, tokens ou GitHub secrets.

## 6. Comportamento esperado

1. O cliente lê o agente ativo com `configuration.conversationType` igual ao tipo pedido. Sem agente: `AgenteAusente`. Sem `OPENAI_API_KEY`: `ChaveAusente`, imediatamente.
2. Timeout vem do pedido ou do agente (seed: 180 s). `response_format: json_object` no seed; o cliente garante a palavra JSON no input quando esse formato está activo.
3. 500 (ou 429 / timeout) retria até 2 vezes com backoff; a 3.ª tentativa pode concluir 200. O log mostra `tentativa=1..3` e nunca a chave.
4. 400 (e outros 4xx excepto 429) falha na 1.ª tentativa com `ErroOpenAi`, sem retry.
5. A migration só insere `itinerary_day` se ainda não existir; não faz update do agente da Maya (`trip_advisor` ou equivalentes já ativos).
6. Chamada com `usage` grava tokens reais em `maya.maya_usage`, não `content.length`.

## 7. Critérios de aceite

### Obrigatórios (AC-O)

- [ ] **AC-O1** — Dado o cliente com um mock da OpenAI que responde 500 duas vezes e 200 na terceira, quando o roteiro chama o cliente, então a chamada termina com sucesso após 3 tentativas e o log mostra `tentativa=1..3` sem a chave; verificado por teste unitário + trecho do log; ambiente: api-v2 / mayahtrip-hml local (stage).

- [ ] **AC-O2** — Dado um mock que responde 400, quando o cliente é chamado, então falha na 1.ª tentativa com erro tipado `ErroOpenAi` (sem retry); verificado por teste unitário; ambiente: api-v2 / mayahtrip-hml local (stage).

- [ ] **AC-O3** — Dado o DB local do mayahtrip-hml depois de `npm run migration:run`, quando consulto `maya.maya_model_configs`, então existe um agente ativo de tipo `itinerary_day` com model `gpt-4o-mini`, e o agente da Maya continua intacto; verificado por saída do `SELECT` (sem segredos); ambiente: mayahtrip-hml local (stage).

- [ ] **AC-O4** — Dado `OPENAI_API_KEY` ausente, quando o roteiro é gerado (via cliente), então o erro tipado `ChaveAusente` é propagado (não lista vazia silenciosa); verificado por teste unitário; ambiente: api-v2 / mayahtrip-hml local (stage).

### Desejáveis (AC-D)

- [ ] **AC-D1** — Dado o cliente pronto, quando há chamada com `usage`, então tokens reais são gravados (`maya_usage` passa a guardar tokens, não caracteres); verificado por teste unitário e, no hml, `SELECT` em `maya.maya_usage`; ambiente: mayahtrip-hml local (stage).

## 8. Premissas e decisões

| ID  | Tipo     | Descrição | Dono | Validação |
| --- | -------- | --------- | ---- | --------- |
| P-1 | premissa | A chave vive só em `OPENAI_API_KEY`; testes unitários usam mock, nunca a chave real. | Developer | Revisão do diff: zero valores de segredo |
| D-1 | decisão  | Reaproveitar `maya.maya_model_configs` com `configuration.conversationType = itinerary_day`, sem criar tabela nova. | KAN-190 / Jean | Migration + SELECT |
| D-2 | decisão  | A Maya (`trip_advisor`) filtra por tipo; fallback só entre agentes que não sejam `itinerary_day`. | KAN-190 | Testes da Maya |
| D-3 | decisão  | Dias corridos e cidade/transição pelo modelo ficam na KAN-191; esta fatia só deixa o cliente e o seed prontos. | KAN-187 | Fora de escopo |

## 9. Impactos

| Área                   | Impacto |
| ---------------------- | ------- |
| Arquitetura/contratos  | Novo `OpenAiCliente` exportado pelo `MayaModule` e injectado no roteiro e na Maya |
| Dados                  | Seed idempotente em `maya.maya_model_configs`; `maya_usage` passa a significar tokens reais (linhas antigas podem ter caracteres) |
| UI/UX e acessibilidade | nenhum nesta fatia |
| Segurança              | Log sem chave e sem prompt completo; OWASP LLM01 nas notas fica para a geração (KAN-191) |
| Observabilidade        | Log estruturado por tentativa (modelo, status, latência, tamanhos) |

## 10. Plano de testes

- Widget/unitário: mock de `fetch` para AC-O1, AC-O2, AC-O4; tokens de `usage` para AC-D1; SQL da migration (idempotência e não mexer no agente Maya).
- Integração: `npm run migration:run` no hml (QA) + `SELECT` do AC-O3.
- Manual no frame 390×844: não se aplica (sem UI).
- Casos de borda: 429 retria; timeout retria; 400 não retria; agente ausente; chave só com espaços conta como ausente.

## 11. Riscos e rollback

| Risco | Probabilidade | Impacto | Mitigação |
| ----- | ------------- | ------- | --------- |
| Seed ativo passa a ser escolhido pela Maya se o filtro por tipo falhar | média | Maya responde com o prompt de roteiro | Filtro por `conversationType` + testes; fallback exclui `itinerary_day` |
| `maya_usage` histórico mistura caracteres e tokens | baixa | métricas de cota por caracteres deixam de ser comparáveis | Documentar a mudança; a cota da Maya continua a contar linhas, não tokens |

- Rollback: reverter o PR na `stage` (não na `main`). A migration `down` remove só o seed `itinerary_day` inserido por esta fatia.
- Critério para abortar: necessidade de credencial ou decisão do Jean; ambiguidade que mude AC.

## 12. Perguntas em aberto

| Pergunta | Bloqueante? | Dono | Prazo |
| -------- | ----------- | ---- | ----- |
| Linhas antigas de `maya_usage` com caracteres devem ser migradas? | não | Jean / orquestrador | ciclo seguinte |

## 13. Resultado

O cliente OpenAI partilhado, com retry/timeout, erros tipados, seed `itinerary_day` e tokens reais em `maya_usage`, está pronto para a geração dia a dia (KAN-191) sem partir o agente da Maya.

## 14. Definition of Ready

- [x] Problema, usuário e valor claros
- [x] Escopo e fora de escopo explícitos
- [x] Critérios de aceite mensuráveis (`AC-*`)
- [x] Premissas com dono e validação
- [x] Impactos mapeados
- [x] Plano de testes definido
- [x] Riscos e rollback definidos
- [x] Sem pergunta bloqueante em aberto
- [ ] Spec revisada com `refine-spec`
- [ ] Aprovada pelo responsável
