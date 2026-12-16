# 208 — Cidade por dia na geração com IA (KAN-282, rodada 2)

## Contexto
QA 11139: moderado, Lisboa + Porto + Paris, 7 dias. Os dias saíram com 3 a 8 paradas, quando o esperado eram cerca de 10, e com cidades misturadas. Os dias 1 e 2 tinham Lisboa e Porto, e os dias de Porto e de Paris tinham só lugares de Lisboa.
A causa: o caminho real da geração (`gerarDiasCorridos`, com a OpenAI) deixava a IA escolher a cidade de cada parada. Esse comportamento vinha do prompt da KAN-202 (#88). Esse caminho ignorava a cidade planejada do dia, `itinerary_days.trip_destination_id`, e só completava o dia até o mínimo de 3 paradas. A r1 (#97) corrigiu apenas a redistribuição do caminho sem a OpenAI.

## Regras
1. A cidade do dia é a do `trip_destination_id` do dia, a mesma que o app mostra.
2. Cada dia só tem paradas da sua cidade ou de um passeio de um dia perto dela. Paradas em outro destino da viagem saem.
3. No dia de troca de cidade, há uma única transição, da cidade anterior para a do dia, antes de todas as paradas. Se a IA não mandar a transição, ela é criada. A transição não conta no teto (decisão do Jean de 05/12).
4. O dia é completado até o teto do ritmo (6, 10 ou 14) com lugares ativos do catálogo da cidade do dia, sem repetir lugares de dias anteriores.
5. Catálogo curto: nunca completar com outra cidade. Os lugares livres são repartidos entre os dias restantes dessa cidade. Por exemplo, Paris com 6 lugares em 2 dias fica com 3 + 3.
6. Viagem sem cidade planejada nos dias: vale o comportamento anterior (KAN-202).

## Implementação
- `domain/cidade-planejada-dia.ts`: `restringirACidadeDoDia` e `completarComCatalogoDaCidade`.
- `geracao-dia.ts`: o prompt recebe `plannedCity` / `city_of_the_day`.
- `geracao-progressiva.service.ts`: lê a cidade planejada, aplica as duas funções antes de gravar e faz cache do catálogo por cidade.

## Testes
- `geracao-progressiva.kan282-r2.spec.ts`: reproduz o cenário do QA.
- `cidade-planejada-dia.kan282.spec.ts`: testes unitários das duas funções.
