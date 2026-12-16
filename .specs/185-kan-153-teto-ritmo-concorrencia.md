# 185 — KAN-153 (retrabalho QA 10455): teto por ritmo, transição só com troca de cidade e geração concorrente

**Repo:** mayahtrip-backend (roteiro / geração IA e `POST /v1/trips/:id/itinerary/generate`)
**Branch:** fix/kan-153-teto-ritmo-concorrencia

## Problema
- **AC-O1:** Equilibrado em 4 dias deu 5/7/7/6 (teto 6 por dia). **AC-O3:** Tranquilo deu 4/6/9/7 (teto 3). A geração dia a dia (KAN-191) não respeitava o ritmo, e parte do excesso eram «Transição para…» dentro da própria cidade (from = to).
- Achado extra: dois `POST /generate` simultâneos davam um 202 e um 500 (`duplicate key trip_itineraries_version_unique`).

## Decisão
**Teto por ritmo, imposto no pós-processamento** (`domain/normalizacao-dia.ts`, `tetoParadasPorDia`): Tranquilo ≤ 3, Equilibrado e Intenso ≤ 6 por dia. Conta só paradas que não são transição; a transição real entre cidades (Lisboa→Porto) não conta. Ao cortar, ficam as paradas com lugar nomeado e, entre elas, as mais cedo. O prompt também informa o teto. O mínimo de 3 por dia (KAN-191) continua valendo (teto ≥ 3).

**Transição só quando a cidade muda:** transição com origem = destino, sem origem/destino, ou com título «Transição para…» sem lugar é descartada. Troca real entre destinos da viagem é mantida. Bate-volta para fora dos destinos (ex.: Sintra) também é mantido.

**Concorrência no `generate`:**
- `pg_advisory_xact_lock` por viagem no início da transação: a segunda requisição espera, vê o job em curso da primeira e devolve o **mesmo jobId** (como no POST sequencial).
- `garantirRoteiro` cria a versão 1 com `ON CONFLICT DO NOTHING` e relê a existente.
- Defesa final: violação de unicidade (23505) refaz a transação até 3 vezes (com chave de idempotência continua devolvendo a resposta guardada). Nenhum caminho devolve 500 por essa corrida.

## Testes
- `normalizacao-dia.spec.ts`: Tranquilo com 9 paradas (4 transições internas + 5 visitas) → ≤ 3; Equilibrado com 7 → 6; transição real não conta; transição same-city removida; Sintra mantido; `limitarParadas`.
- `geracao-progressiva.service.spec.ts`: 4 dias nos ritmos tranquilo e equilibrado, respostas com 8 visitas + 4 transições internas → ≤ 3 / ≤ 6 por dia e nenhuma transição interna; prompt traz o teto.
- `roteiro-pg.repositorio.gerar.spec.ts`: banco simulado com isolamento READ COMMITTED e violação de unicidade: dois `gerar` simultâneos devolvem o mesmo job (falha sem a correção); retry da 23505; erro persistente é propagado.

## AC (ponto reprovado)
- Equilibrado, Lisboa 4 dias: nenhum dia > 6 e total ≤ 24; sem «Transição para…» com from = to.
- Tranquilo, Lisboa 4 dias: nenhum dia > 3.
- Dois `POST /generate` simultâneos: ambos 202 com o mesmo jobId.
