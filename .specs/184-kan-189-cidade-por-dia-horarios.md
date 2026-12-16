# 184 — KAN-189 (retrabalho QA 10457): cidade coerente por dia e horários sem sobreposição

**Repo:** mayahtrip-backend (roteiro / geração IA)
**Branch:** fix/kan-189-cidade-por-dia-horarios

## Problema
Viagem PRO Lisboa+Porto de 5 dias: depois da transição para o Porto no dia 1, os dias 2 a 5 alternavam Lisboa e Porto no mesmo dia, sem nova transição, e havia paradas no mesmo horário (ex.: duas às 09:00).

## Decisão
Validação e correção **determinísticas** no pós-processamento de cada dia (`domain/normalizacao-dia.ts`), sem depender só do prompt. A regra "o modelo escolhe a cidade de cada dia e as transições" continua.

Para cada dia (e de novo depois do complemento do mínimo de paradas):
1. **Cidade coerente:** o backend acompanha a cidade em que o viajante termina cada dia (`startingCity` do dia seguinte). Cidades escritas de outro jeito (Lisbon/Lisboa, Oporto/Porto) viram o nome do destino da viagem.
2. **Dia sem transição:** a cidade do dia é a das paradas em maioria (empate: continuidade com o dia anterior, depois a declarada pela IA). Paradas de outra cidade saem do dia; o mínimo de 3 paradas é refeito pelo fluxo existente (complemento da IA e, por último, tempo livre).
3. **Mudança de cidade sem transição:** se o dia começa numa cidade diferente de onde o viajante terminou o dia anterior, o backend insere uma transição (`Transição para X`, from/to, style transporte). A transição só existe quando a cidade muda.
4. **Transição da IA no meio do dia:** antes dela valem as paradas da cidade de origem, depois as da cidade de destino; as demais saem.
5. **Horários:** nenhuma parada começa antes do fim da anterior. Parada comum tem a duração encurtada até o início da próxima (mínimo 30 min entre inícios); depois de uma transição a próxima parada começa ao fim do deslocamento. O que não cabe antes das 23:30 sai do dia. Horários em passos de 5 min.
6. O prompt do dia ganha `day.starting_city`, a cidade de cada dia anterior no `previous_days_summary` e a instrução de uma cidade por dia, transição só na troca e horários distintos.
7. O tempo livre de complemento fica na cidade em que o viajante está naquele horário.

## Fora do escopo
- Casamento de lugar do Google (KAN-192) e teto de paradas por ritmo / concorrência (KAN-153) têm spec própria.

## Testes
- `normalizacao-dia.spec.ts`: cenário do QA (dia alternando cidades, paradas no mesmo horário), empate, transição inserida, transição no meio do dia, aliases, idempotência do ajuste de horários.
- `geracao-progressiva.service.spec.ts`: Lisboa+Porto em 5 dias com respostas alternando cidades e repetindo horários → uma cidade por dia, transições só na troca, sem horários repetidos; o prompt traz `starting_city`.

## AC (ponto reprovado)
`POST /v1/trips/:id/itinerary/generate` (Lisboa+Porto, 5 dias) → `GET /v1/trips/:id/itinerary`: cada dia numa cidade, «Transição» só onde a cidade muda e sem paradas no mesmo horário.
