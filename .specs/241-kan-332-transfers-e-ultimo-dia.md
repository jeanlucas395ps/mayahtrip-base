# 241 — KAN-332: Transfers entre cidades e regra do último dia na geração de roteiro

## Contexto
Na reprovação de QA da KAN-332 (comentário 10950), a geração dia-a-dia (`gerarDiasCorridos`) retornava `transfers: []` em todos os dias, criava paradas genéricas «Transição para …» em vaivém entre cidades e em viagens de 1 cidade (ex.: Porto → Vila Nova de Gaia), e o último dia continuava até 19:30 sem cartão de retorno.

## Solução
- Criado módulo de domínio `src/modules/roteiro/domain/transfer-intercidade.ts`:
  - `estimarTransferEntreCidades`: escolhe `train` para ≤ 600 km e `flight` para > 600 km usando distância haversine e duração estimada.
  - `planejarCidadesDosDias`: garante atribuição contígua de cidades por dia sem vaivém.
  - `aplicarTransferDeTrocaNoDia`: gera o cartão de transporte oficial (`kind`, `origin_label`, `destination_label`, `end_time`, `enrichment_status='ready'`) e desloca as paradas do dia para começarem após o fim do transfer + margem, sem sobreposição.
  - `removerTransicoesDoDia`: elimina transições em viagens de 1 cidade (AC-O4) e em dias sem troca planejada.
  - `aplicarRegraUltimoDia`: limita paradas do último dia até 15:00 e adiciona o cartão «Volta para casa» às 15:00 (AC-O3).
- Integrado em `GeracaoProgressivaService.gerarDiasCorridos` gravando também o registro correspondente em `itinerary.itinerary_transfers`.

## Verificação
- PR backend: https://github.com/jeanlucas395ps/mayahtrip-backend/pull/119 (commit `b58449c` na `stage`).
- Testes: 39/39 arquivos, 349/349 testes passando (`npx vitest run src/modules/roteiro`), incluindo `transfer-intercidade.spec.ts` e `geracao-progressiva.kan332.spec.ts`.

