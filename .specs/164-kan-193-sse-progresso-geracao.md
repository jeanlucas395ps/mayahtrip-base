# [Roteiro IA][api-v2] Expor progresso por dia e erros claros na geração do roteiro (SSE) (KAN-193)

- Slug: `kan-193-sse-progresso-geracao`
- Status: `rascunho`
- Data: 2026-12-03
- Última atualização: 2026-12-03
- Responsável: Developer MayahTrip
- Repositório: `mayahtrip-backend`
- Docs relacionados: `.docs/BUSINESS/17-roteiro-lista.md`, `.docs/QA.md` §3 API
- Specs relacionadas: `kan-191-gerar-roteiro-dia-a-dia` (`162-…`), `kan-192-resolver-lugar-redis-bd-places` (`163-…`), `kan-170-roteiro-zero-paradas-apos-geracao` (`142-…`); irmã ainda não gravada: `kan-194-app-geracao-dias-corridos`
- ADRs relacionados: `mayahtrip-backend/adrs/0023-geracao.md`
- Issue: [KAN-193](https://mayahtripdev.atlassian.net/browse/KAN-193) · story [KAN-189](https://mayahtripdev.atlassian.net/browse/KAN-189) · épico [KAN-187](https://mayahtripdev.atlassian.net/browse/KAN-187)
- Dependência: `162-…` e `163-…`

## 1. Contexto

**Problema:** o SSE atual só emite `titles` / `stop_ready` / `done` / `error`, com timeout global de 90 s e buffer só em memória. Se a OpenAI falha, o job podia terminar `completed` sem paradas (KAN-170). Reconectar após restart da API perdia o histórico.

**Quem sente:** viajante PRO a acompanhar a geração no app; QA no mayahtrip-hml.

**Fatos:** a geração dia a dia (KAN-191) e o enrich Redis→BD→Places (KAN-192) já existem. O PHP gravava `ai_metadata` (tokens, custo, tempo, dias/atividades, places found/not_found) e podia correr até 15 min.

## 2. Necessidade de negócio

P0 do Jean: a tela do app (KAN-194) precisa de progresso por dia e erros com código estável. Sem isso o PRO mostra «0 paradas» ou um spinner cego.

## 3. Objetivo e resultado observável

1. O stream emite `day_started`, `stop_created`, `stop_ready` (com `status` ready|not_found), `day_failed`, `done` (com `stats`) e `error` (com `code` e mensagem localizada).
2. Códigos estáveis: `agent_missing`, `openai_key_missing`, `openai_timeout`, `openai_rate_limited`, `invalid_ai_response`, `places_unavailable`.
3. Sem agente `itinerary_day` ativo, `POST generate` responde 409 com `agent_missing` — nunca 202 seguido de sucesso vazio.
4. Reconectar o SSE reenvia os eventos já ocorridos a partir do BD, sem duplicar paradas.
5. O job nunca termina `completed` com 0 paradas. Timeout passa a ser orçamento por dia (180 s) e total proporcional a N dias; o que faltar vira `done_partial`.

## 4. Usuários e permissões

| Persona/papel | O que pode fazer | Restrições |
| ------------- | ---------------- | ---------- |
| Viajante (participante) | Abre o SSE do job da própria viagem | Job de outra viagem → 404 |
| QA | Captura o stream (curl -N) e o SELECT do job | Sem tokens nem chaves nas evidências |

## 5. Escopo

### 5.1 Dentro do escopo

- Eventos SSE e persistência de `stats` / `error_code` no job.
- Replay a partir de `itinerary_generation_jobs` + dias/paradas já gravados.
- 409 `agent_missing` no POST (viagem PRO com IA).
- Manter a notificação `itinerary.ready` (AC-D1) com o nº de dias, em gerações concluídas (completed ou done_partial).

### 5.2 Fora de escopo

- Tela do app (KAN-194).
- Alterar a ordem Redis→BD→Places ou o contrato dia a dia (só eventos e timeouts).
- `.env`, Keys/, valores de chaves.

## 6. Comportamento esperado

- Por dia: `day_started` → pedidos OpenAI (timeout 180 s) → `stop_created` por parada → no fim do enrich, `stop_ready`. Se o dia falhar: `day_failed` com código; fallback «Dia livre» (KAN-191) não esvazia o dia.
- Se **todos** os dias falharem na IA, ou não houver paradas: `error` + job `failed`. Nunca `done completed` com 0 paradas.
- Se alguns dias passarem e outros não (ou estourar o orçamento total N×180 s): `done_partial` com `stats` e lista do que faltou; job `completed`.
- Reconexão: se o buffer em memória estiver vazio, os eventos são reconstruídos do BD; `stop_created` / `stop_ready` não se repetem para o mesmo `stopId`.
- `done.stats`: `{ days, stops, placesResolved, placesNotFound, tokens }`. Os mesmos números (mais tempo e custo estimado) ficam no job.

## 7. Critérios de aceite

- [ ] **AC-O1** — Dado um mock da OpenAI que falha sempre, quando gero o roteiro, então o stream emite `error` com `code` (ex.: `openai_timeout`) e o job fica `failed`; não há `done completed` com 0 paradas. Verificado por teste unitário + (hml) curl -N e SELECT.
- [ ] **AC-O2** — Dada uma geração em curso, quando desconecto e reconecto o SSE, então recebo de novo os eventos já emitidos (a partir do BD) e os seguintes, sem duplicar paradas. Verificado por teste unitário + (hml) captura do stream.
- [ ] **AC-O3** — Dada uma viagem de 5 dias, quando a geração termina, então `done` traz `stats {days, stops, placesResolved, placesNotFound, tokens}` e o job tem esses números gravados. Verificado por teste unitário + (hml) SSE e SELECT.
- [ ] **AC-O4** — Dado sem agente ativo `itinerary_day`, quando chamo POST generate (PRO com IA), então 409 com `code: agent_missing`, nunca 202 seguido de sucesso vazio. Verificado por teste HTTP/repositório.
- [ ] **AC-D1** — Dada geração concluída e dono com push ativo, então recebe `itinerary.ready` com o nº de dias (já existe). Verificado por teste unitário do aviso.

## 8. Premissas e decisões

| ID  | Tipo     | Descrição | Dono | Validação |
| --- | -------- | --------- | ---- | --------- |
| P-1 | premissa | KAN-191 e KAN-192 já estão na stage. | Jean | PRs 20/21 |
| D-1 | decisão  | POST sem agente → 409 (preferido pelo AC-O4), não 202 + erro no stream. | Jean | AC-O4 |
| D-2 | decisão  | Job BD usa `completed` também para `done_partial`; `failed` só na falha total. Enum existente não tem done_partial. | Dev | schema |
| D-3 | decisão  | Replay a partir das tabelas já existentes, sem tabela nova de eventos. | Jean | briefing |

## 9. Impactos

| Área                   | Impacto |
| ---------------------- | ------- |
| Arquitetura/contratos  | Novos tipos de evento SSE; POST 409 com `code`. App (KAN-194) deve consumir este contrato. |
| Dados                  | Colunas aditivas `stats` e `error_code` em `itinerary_generation_jobs`. |
| UI/UX e acessibilidade | nenhum neste incremento. |
| Segurança              | Mensagens sem prompt nem chave; códigos estáveis. |
| Observabilidade        | Stats no job; log sem texto do viajante. |

## 10. Plano de testes

- Widget/unitário: AC-O1 a O4 e AC-D1; regressão KAN-191/192; `tsc --noEmit`.
- Integração: hml (QA) com curl -N.
- Manual no frame 390×844: não se aplica (API).

## 11. Riscos e abertos

- Clientes antigos que só entendiam `titles` deixam de vê-lo; a tela nova é a KAN-194 e ainda não está na stage.
