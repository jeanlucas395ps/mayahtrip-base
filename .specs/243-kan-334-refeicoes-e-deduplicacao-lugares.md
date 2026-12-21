# 243 — KAN-334: Refeições coerentes (1 almoço + 1 jantar), cafés como lanche e deduplicação de lugares

## Contexto
Na reprovação de QA da KAN-334 (comentário 10952), dias gerados ficavam sem almoço ou sem jantar, cafés como «Café de Flore» e «Café Majestic» ocupavam o lugar do almoço, e `placeId` repetidos apareciam entre dias diferentes (ex.: Time Out Market, Castello Sforzesco, Museu Nacional Suíço).

## Solução
- Criado `src/modules/roteiro/domain/refeicoes-e-deduplicacao.ts`:
  - `classificarTipoAlimentacao` e `garantirRefeicoesDoDia`: reclassificam cafés/docerias/pastelarias como lanche fora das janelas de refeição (AC-O3) e garantem exatamente 1 almoço (12:00–14:00) e 1 jantar (19:00–21:30) por dia (exceto jantar no último dia até 15:00 — AC-O1).
  - `chaveCanonicaLugar` e `idsDeParadasDuplicadas`: deduplicam títulos equivalentes durante a geração e removem paradas duplicadas por `place_id` / `google_place_id` após `ResolucaoLugarService.resolverDoRoteiro` (AC-O2).
- Integrado em `GeracaoProgressivaService.gerarDiasCorridos`.

## Verificação
- PR backend (`stage`): https://github.com/jeanlucas395ps/mayahtrip-backend/pull/122
- Testes: 41/41 arquivos, 355/355 testes passando (`npx vitest run src/modules/roteiro`).

