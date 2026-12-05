# 193 — KAN-194 (retrabalho QA 10538, AC-O3): falha da geração vira erro com «Tentar de novo», sem «Dia livre»

**Repos:** mayahtrip-backend (roteiro / geração dia a dia e GET do itinerário) e mayahtrip-app (aba Roteiro)
**Branches:** fix/kan-194-falha-geracao-erro-retry-stage nos dois repos (criadas a partir da origin/stage; o pipeline do roteiro e o app da KAN-194 ainda não estão na main, a entrega na main vai com o grupo da 187)

## Problema
Com a OpenAI fora do ar (API local com `OPENAI_API_KEY` inválida), o job terminava `failed`, mas a aba Roteiro mostrava cada dia como «1 parada · 09:00 Dia livre», sem mensagem de erro e sem «Tentar de novo».

## Causa
1. **Backend:** quando um dia falhava, o serviço gravava uma parada de fallback «Dia livre» nesse dia. Numa falha total (todos os dias), essas paradas continuavam no roteiro, e o `GET /v1/trips/:id/itinerary` devolvia 1 parada por dia.
2. **App:** o erro só chegava pelo evento SSE `error`. Quando a tela abre depois de o job ter falhado (reabrir a viagem, outro dispositivo, POST externo), não há job em curso nem SSE, e o `GET` não dizia que o último job tinha falhado. O app ficava sem estado de erro.
3. Erro HTTP da OpenAI (≠ 429) era classificado como `invalid_ai_response` («resposta inválida»), o que não descreve «OpenAI fora do ar».

## Decisão
**Backend**
- **Falha total** (todos os dias falharam, incluindo estouro do orçamento de tempo): apaga as paradas e os deslocamentos de fallback do roteiro, os dias ficam com o `generationError` de cada um, o job termina `failed` com `error_code`/`error_message` e é emitido o evento `error`. Não resolve lugares nem emite `stop_ready`.
- **Falha parcial** (alguns dias): mantém o comportamento atual, «Dia livre» só nos dias que falharam, `done_partial` e `day_failed`.
- `GET /v1/trips/:id/itinerary` → `generation`:
  - job em curso (como hoje): `{ jobId, status: 'running' }`;
  - **novo:** sem job em curso, roteiro sem nenhuma parada e último job da viagem `failed`: `{ jobId, status: 'failed', code, message }` (`code` = `error_code` do job, `invalid_ai_response` se vazio). Com paradas no roteiro, ou último job `completed`, continua `null`.
- Novo código estável `openai_unavailable` («A OpenAI está indisponível no momento.») para o erro HTTP da OpenAI (não 429). 429 continua `openai_rate_limited`, timeout `openai_timeout`, chave ausente `openai_key_missing`.

**App**
- `RoteiroApiLido` lê `generation.status = failed` (`codigoFalha`). Ao carregar o roteiro, com esse código, sem job em curso, sem erro já conhecido e sem paradas na API, a viagem fica com `erroGeracao` e a aba entra no estado de falha (mensagem traduzida + «Tentar de novo»), sem POST automático.
- `openai_unavailable` usa o texto já existente `roteiroErroChave` («A geração com IA está indisponível no momento.», em pt, en e es). Sem chave nova nos ARB.
- «Tentar de novo» reaproveita o fluxo existente (`regerarRoteiro` e SSE).

## Testes
- Backend `geracao-progressiva.service.spec.ts`: OpenAI 503 em todos os dias → `error` com `openai_unavailable`, job `failed`, DELETE de paradas e deslocamentos depois dos inserts, sem `done` nem `stop_ready`; teste `timeout` existente passa a exigir a limpeza; falha parcial não apaga nada (`done_partial`).
- Backend `roteiro-pg.repositorio.ler.spec.ts`: `generation` failed (com e sem `error_code`); `null` com último job `completed`; `null` com paradas no roteiro.
- App `viagens_repository_api_test.dart`: GET com `generation failed` e sem paradas → `erroGeracao`, dias vazios, nenhum POST; sem `code` → `invalid_ai_response`; com paradas não marca erro.
- App `kan_194_geracao_progresso_test.dart`: widget em 390x844 (pt-BR, en, es) com erro vindo do GET mostra a mensagem e o botão e não mostra «1 parada»; VM em falha e retry reabre a geração.

## Como testar (stage)
1. Reiniciar a API só com `OPENAI_API_KEY` inválida no ambiente do processo (não mexer no `.env`).
2. Criar uma viagem de 3 dias e gerar o roteiro (ou `POST /generate`) e esperar o job terminar.
3. `GET /v1/trips/:id/itinerary`: dias sem paradas e `generation = { status: 'failed', code: 'openai_unavailable', … }`.
4. App 390x844, aba Roteiro: bloco «Não foi possível gerar o roteiro», mensagem traduzida e «Tentar de novo»; nenhum dia com «1 parada · Dia livre».
5. Restaurar a chave, tocar em «Tentar de novo»: gera normalmente e o aviso some.
