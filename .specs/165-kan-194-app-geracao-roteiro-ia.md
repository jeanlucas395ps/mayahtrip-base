# App: geração do roteiro com IA em dias corridos, com cidade, transições e erros (KAN-194)

- Slug: `kan-194-app-geracao-roteiro-ia`
- Status: `rascunho`
- Data: 2026-12-03
- Última atualização: 2026-12-03
- Responsável: Developer (Grok Bot) para Jean Lucas
- Repositório: `mayahtrip-app`
- Docs relacionados: `.docs/BUSINESS/14-nova-viagem.md`, `.docs/BUSINESS/17-roteiro-lista.md`, `.docs/BUSINESS/18-roteiro-mapa-e-otimizacao.md`
- Specs relacionadas: `016-nova-viagem.md`, `019-roteiro-lista.md`, `020-roteiro-mapa.md`, `081-layout-roteiro-lista.md`, `162-kan-191-gerar-roteiro-dia-a-dia.md`, `163-kan-192-resolver-lugar-redis-bd-places.md`, `164-kan-193-sse-progresso-geracao.md`
- ADRs relacionados: nenhum

## 1. Contexto

Story KAN-189, épico KAN-187. No app V2 o roteiro gerado aparecia com «0 paradas» (KAN-170). A api-v2 já entrega dias corridos, a cidade escolhida pelo modelo, transições (KAN-191), lugares resolvidos (KAN-192) e o SSE com progresso e erros estáveis (KAN-193). Falta o app disparar, acompanhar e mostrar o resultado e os erros.

## 2. Necessidade de negócio

O roteiro com IA é o centro do plano PRO (P0 do Jean, 03/12/2026). Sem o app consumir o contrato, o viajante não vê o roteiro nem entende por que falhou.

## 3. Objetivo e resultado observável

Ao concluir o assistente PRO com «sugerido», a aba Roteiro mostra os dias a aparecerem um a um, com horário e cidade. Uma transição tem visual próprio, a geração parcial é avisada e a falha mostra a mensagem traduzida com «Tentar de novo».

## 4. Usuários e permissões

- Dono e editores: veem o progresso e podem «Tentar de novo».
- Assistente júnior: vê o progresso e os avisos, sem o botão (regra 4 de `17-roteiro-lista.md`).
- Free: mantém o bloqueio do roteiro com IA do plano. O app não chama generate fora do fluxo atual.

## 5. Escopo

### 5.1 Dentro do escopo

- POST `/v1/trips/:id/itinerary/generate` com `Idempotency-Key`. 202 `{jobId, status}` abre a aba em «gerando». 409 `{code}` (ex.: `agent_missing`) mostra o erro.
- SSE `GET .../generate/:jobId/stream`: `day_started`, `stop_created`, `stop_ready`, `day_failed`, `done` (`completed` | `done_partial` | `failed`), `error` (`code`).
- Cidade, horário e transição (`transition`, `fromCity`, `toCity`, `durationMinutes`) vindos da API.
- Estados: gerando (dia N), parcial (dias em falta + «Tentar de novo»), falha (mensagem do código + «Tentar de novo»), concluída.
- Queda do stream: recarrega pelo GET. Ao voltar à tela, o SSE reabre e o servidor reenvia o histórico sem duplicar paradas.
- i18n `pt`, `pt_BR`, `en`, `es`.

### 5.2 Fora de escopo

- Chat Maya (KAN-195 a KAN-198, épico 188).
- Preferências estilo PHP (roteiro_tipo, notes, hora de chegada/partida) no body de generate.
- Regenerar um único dia; editor por chat.
- Mudanças na api-v2 (contrato da KAN-193 já está na stage).

## 6. Comportamento esperado

1. Assistente PRO com «sugerido» → POST generate com `Idempotency-Key: nova-viagem-<tripId>`. O app guarda o `jobId` na viagem local e abre a capa.
2. Aba Roteiro com `jobId`: abre o SSE. `day_started` mostra «Gerando o dia N…». `stop_created` acrescenta a parada no dia `dayNumber` (sem duplicar o `stopId`) com horário, título e cidade; a cidade passa a ser o rótulo do dia.
3. `done completed`: recarrega o GET, que é a fonte do contador (KAN-170 / AC-O4).
4. `done done_partial`: aviso «Alguns dias não foram gerados: Dia X…» com «Tentar de novo». Recarrega o GET.
5. `error` ou `done failed` ou 409: cartão de erro com a mensagem do código e «Tentar de novo». Nunca há «0 paradas» sem explicação.
6. «Tentar de novo»: novo POST com outra `Idempotency-Key` e novo SSE.
7. Parada de transição: cartão próprio «Transição · A → B · horário · duração», em vez do cartão de lugar.
8. Códigos → mensagens: `agent_missing`, `openai_key_missing`, `openai_timeout`, `openai_rate_limited`, `invalid_ai_response`, `places_unavailable`, genérico.

## 7. Critérios de aceite

- AC-O1 — Dado uma viagem PRO de 5 dias e 2 destinos no app local, quando termino o assistente, então vejo os 5 dias corridos aparecerem progressivamente e, no fim, paradas em todos os dias com horário e cidade; verificado por gravação/3 screenshots no mayahtrip-hml e por teste de view model (`kan_194_geracao_progresso_test.dart`).
- AC-O2 — Dado o roteiro gerado, quando abro um dia com mudança de cidade, então a transição aparece entre as paradas das duas cidades; verificado por screenshot e teste de widget (`roteiro-transicao`).
- AC-O3 — Dado a api-v2 sem a chave da OpenAI no ambiente local, quando gero o roteiro, então o app mostra a mensagem de erro traduzida e «Tentar de novo», nunca «0 paradas» sem explicação; verificado por screenshot e teste de widget em pt, pt_BR, en e es.
- AC-O4 — Dado a regressão KAN-170, quando abro a aba Roteiro de uma viagem gerada, então o contador de paradas bate com o GET `/v1/trips/:id/itinerary`; verificado por screenshot + JSON mascarado e pelo teste de mapeamento do GET.
- AC-O5 — Dado 390x844 em pt, en e es, quando vejo a lista, então não há cortes nem overflow nos títulos longos e nas transições; verificado por 3 screenshots e teste de widget sem exceção de layout.
- AC-D1 — Dado o tema escuro, quando vejo a geração, então o contraste é legível nas transições e nos esqueletos; verificado por screenshot.

## 8. Premissas e decisões

- D-1 — O GET é a fonte da verdade do contador; o SSE só antecipa as paradas. Dono: Developer. Validação: AC-O4.
- D-2 — A `Idempotency-Key` do assistente é `nova-viagem-<tripId>`; a de «Tentar de novo» inclui o timestamp. Dono: Developer. Validação: teste da API.
- D-3 — O rótulo da cidade do dia é a última cidade não-transição do dia vinda da API; sem cidade na API, mantém a local. Dono: Developer. Validação: AC-O1/AC-O2 no hml.
- P-1 — A api-v2 da stage (KAN-193, backend #22) está no mayahtrip-hml com as migrations aplicadas. Dono: QA. Validação: `migration:run`.

## 9. Impactos

- App Flutter: `roteiro_api.dart`, `viagens_api.dart`, `viagens_repository.dart`, `viagem.dart`, assistente de nova viagem, aba Roteiro (lista).
- Dados: reais pela api-v2; nenhum dado mocado novo.
- UI: cartão de erro/parcial, linha de progresso, cartão de transição; uma correção de overflow na linha de dicas do cartão de parada.
- Segurança: nenhum segredo no app; o token vai só no header Authorization do SSE.
- Observabilidade: não se aplica no app.

## 10. Plano de testes

- `flutter test` (unitários e widget), incluindo `test/ui/features/roteiro_lista/kan_194_geracao_progresso_test.dart` e `test/data/api/roteiro_api_test.dart`.
- `flutter analyze` sem erros.
- QA no mayahtrip-hml (stage): AC-O1 a AC-O5 e AC-D1 com evidências.

## 11. Riscos e rollback

- SSE bloqueado por proxy: o app cai para o GET e o poll já existentes.
- Rollback: reverter o squash do app na stage; a api-v2 continua retrocompatível.

## 12. Perguntas em aberto

- Nenhuma bloqueante.

## 13. Resultado

O viajante PRO vê o roteiro com IA nascer dia a dia, com cidade e transições, e entende qualquer falha com a opção de tentar de novo.

## 14. Definition of Ready

- ACs da KAN-194 copiados do Jira sem requisitos novos; contrato da KAN-193 na stage; escopo e fora de escopo explícitos.
