# 192 — KAN-153 (retrabalho QA 10523): transição de bate-volta só com paradas no destino

**Repo:** mayahtrip-backend (roteiro / `domain/normalizacao-dia.ts`)
**Branch:** fix/kan-153-transicao-solta-teto-stage (criada a partir da origin/stage: o pipeline do roteiro ainda não está na main; a entrega na main vai com o grupo da 187)

## Problema
QA 10523, defeito 2: no ritmo Tranquilo, o dia 3 terminava com uma «Transição para Sintra» solta (17:30), sem paradas em Sintra depois dela e sem regresso. A transição não levava a lugar nenhum.

## Causa
Em `normalizarDia`, o ramo de bate-volta (cidade fora dos destinos da viagem, ex.: Sintra) mantinha a transição sempre, mesmo quando não havia nenhuma parada não-transição no destino com horário posterior.

## Decisão
A transição de bate-volta só é mantida se existir pelo menos uma parada (não transição) na cidade de destino depois dela. Caso contrário é removida. Paradas no destino *antes* da transição não a justificam. Quando há visitas em Sintra depois da transição, o comportamento anterior permanece (a transição continua e as paradas de Lisboa não saem).

A regra de contagem do teto (se a transição conta ou não no «máximo de N paradas por dia») **não muda neste retrabalho**. O defeito 1 do mesmo comentário de QA (Equilibrado, dia 3 com 7 paradas na API, incluindo a «Transição para Cascais») aguarda decisão do PO.

## Testes
`normalizacao-dia.spec.ts`:
- «Transição para Sintra» solta no fim do dia, sem paradas em Sintra, é removida (Tranquilo, teto 3, cidade final Lisboa).
- Transição para Sintra com paradas em Sintra depois dela continua.
- Paradas em Sintra *antes* da transição não a justificam.

## Como testar (stage)
Gerar um roteiro Tranquilo com Lisboa (e destino de bate-volta típico como Sintra). Nenhum dia deve terminar com «Transição para Sintra» (ou outra cidade fora dos destinos) sem paradas nessa cidade depois da transição, nem ficar sem regresso. O teto por ritmo e a concorrência do generate (spec 185) continuam iguais.
