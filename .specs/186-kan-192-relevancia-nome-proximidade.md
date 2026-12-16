# 186 — KAN-192 (retrabalho QA 10456): relevância do nome e proximidade da cidade ao resolver lugares

**Repo:** mayahtrip-backend (roteiro / resolução de lugar Redis → BD → Google)
**Branch:** fix/kan-192-relevancia-nome-proximidade

## Problema (AC-O4)
Lugares sem relação com o nome da IA eram ligados à parada, com foto e coordenadas, e inflavam o AC-O5: «Café Progresso» → «Casa Guedes Oliveiras», «Igreja de São Francisco» → «Igreja do Carmo», «Palácio da Bolsa» → «Restaurante O Comercial - Palácio…», «Palácio de Cristal» → «Clínica Palácio de Cristal», «Ribeira» → «Monumento a Almeida Garrett», «Chiado» → «Kossies Cafe - Mouraria», e «Transição para Belém» (viagem só Lisboa) → «Aeroporto Internacional de Belém» (Belém do Pará). As «Transição para…» dentro da mesma cidade (from = to) também iam ao Google.

## Decisão (na dúvida, not_found)
1. **Nome relevante:** `lugarERelevante` deixou de usar similaridade solta de caracteres (`similar_text > 40%`). Exige token distintivo em comum e pelo menos 2/3 dos tokens distintivos da parada presentes no lugar (com 1 ou 2 tokens, todos; palavras longas aceitam variação mínima). Rejeita ainda: lugar com negócio sem relação com turismo que a parada não cita (clínica, hospital, farmácia, banco, aeroporto…); lugar «Estabelecimento - Local» cuja parte do estabelecimento tem palavras que a parada não tem (um negócio dentro do local).
2. **Proximidade:** o lugar tem de estar a até 50 km do centro da cidade do dia (cobre bate-volta como Sintra; exclui Belém do Pará). Sem coordenadas do lugar, não vincula. Sem centro de cidade, usa as coordenadas da parada. O nome da cidade da parada casa com o destino também por alias (Lisbon/Lisboa).
3. **Mesma exigência em todas as fontes:** Google (como antes, agora com proximidade), **catálogo** (nome igual + relevância + proximidade) e **Redis** (o place do cache é relido e revalidado; se não confere, é ignorado).
4. **Cache v3** (`roteiro:place:v3:`): descarta os casamentos errados da v2.
5. **Transições nunca vão ao Google, ao catálogo nem ao Redis:** vale para `from ≠ to`, `from = to`, sem origem/destino e título «Transição para/de/entre…». As já gravadas são limpas (`place_id` nulo, status ready) e saem da seleção.

## Testes
- `resolucao-lugar.spec.ts` (domínio): os 8 casos do QA não casam; casos legítimos continuam (Cervejaria Ramiro, Torre de Belém, Ribeira ↔ Cais da Ribeira…); proximidade; título de transição.
- `resolucao-lugar.service.spec.ts`: «Café Progresso» não vira «Casa Guedes Oliveiras» (not_found, sem upsert, cache negativo); o certo é escolhido quando vem junto com o errado; mesmo nome em outro país não casa; «Transição para Belém» não chama Redis/catálogo/Google; transições já gravadas; hits de Redis e catálogo que não conferem.

## Estimativa da taxa de enrich (só estimativa)
Antes, no QA: 100% das paradas com place_id, mas só ≈ 79–80% eram casamentos corretos (A ≈ 15/19, B ≈ 16/20). Os casamentos errados passam a `not_found`; os corretos continuam, salvo os poucos que a regra mais estrita recusar. Estimativa: taxa bruta de place_id ≈ 75–80% e taxa de casamentos corretos ≈ 75–80%, perto da meta de 80% do AC-O5. Não foi medido com Google real.

## AC-O4 (como testar)
Stage, PRO, 5 dias Lisboa+Porto → `GET /v1/trips/:id/itinerary` e `SELECT` de stops × `catalog.places`: nenhuma parada ligada a lugar de nome sem relação; «Transição para…» sem place_id; log `resolucao_roteiro` com `notFound` > 0 no lugar dos casamentos errados.
