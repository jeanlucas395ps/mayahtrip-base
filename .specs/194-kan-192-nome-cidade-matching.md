# 194 — KAN-192 (retrabalho QA 10545): nome que não bate, cidade e transição fora dos destinos

**Repo:** mayahtrip-backend (roteiro / resolução de lugar e normalização do dia)
**Branch:** fix/kan-192-nome-cidade-matching-stage (a partir da origin/stage; o pipeline do roteiro ainda não está na main, a entrega na main vai com o grupo da 187)

## Problema (QA 10545, AC-O3 e observação do AC-O4)
- **(a)** Com o Redis vazio e o lugar já no BD, 5 de 10 paradas foram buscadas no Google porque o nome não bate: «Café Majestic» × «Majestic Café», «Miradouro de Santa Catarina» × «Miradouro Santa Catarina», «Palácio de Cristal» × «Jardins do Palácio de Cristal», «Fundação de Serralves» × «Fundação Serralves».
- **(b)** Numa viagem só do Porto apareceu «Transição para Lisboa» e paradas de Lisboa.
- **(c)** «Castelo de São Jorge» foi ligado a «São Jorge Padaria e Pastelaria», uma padaria do Porto.

## Causa
- **(a)** `buscarNoCatalogo` só aceitava nome normalizado **igual**; e os candidatos eram os 80 primeiros lugares da cidade por ordem alfabética.
- **(b)** Cidade fora dos destinos era sempre tratada como bate-volta (Sintra), qualquer que fosse a distância.
- **(c)** Duas causas: a relevância do nome aceitava «São Jorge» (2 de 3 palavras) sem a palavra «castelo»; e a cidade da parada («Lisboa»), que não é destino e não era resolvida (a busca em `geography.cities` olhava só as 500 primeiras por nome), herdava o destino (Porto) como cidade de referência, então a padaria do Porto passava na checagem de proximidade.

## Decisão
1. **Catálogo:** o lugar casa por **relevância** (`lugarERelevante`) e proximidade, não por igualdade exata; nome idêntico tem prioridade. Os candidatos vêm da busca por palavra distintiva do nome (`lower(unaccent(name)) LIKE ANY`), na cidade da parada quando conhecida, até 200 linhas; sem resultado, cai na listagem anterior.
2. **Tipo de lugar:** se a parada tem uma palavra de tipo de monumento (castelo, palácio, mosteiro, convento, torre, ponte, miradouro, capela, basílica, catedral, forte, farol, aqueduto, teatro, estação, oceanário, aquário, fundação), o lugar também tem de ter.
3. **Cidade da parada:** destino da viagem (como antes); sem cidade na parada, o destino principal; **cidade fora dos destinos** procura-se em `geography.cities` por nome sem acento, com alias (Lisbon/Lisboa), sem `ORDER BY name LIMIT 500`. Se não for resolvida, **não herda o destino**: sem coordenadas da parada não há viés e a parada fica `not_found`; com coordenadas, usa as da parada.
4. **Bate-volta longe demais:** uma cidade fora dos destinos que fica a mais de **150 km** de todos eles (`DISTANCIA_BATE_VOLTA_MAX_KM`) não é bate-volta: as paradas e as transições nela saem do dia (`cidadesLonge` em `normalizarDia`). As coordenadas vêm de `geography.cities` (destinos e cidade); se faltarem, a regra não age e o comportamento anterior continua (ex.: Sintra, ~25 km de Lisboa, segue como bate-volta). **150 km é uma heurística** (Porto–Lisboa ≈ 274 km); o PO pode mudar o número.

## Testes
- `resolucao-lugar.spec.ts`: tipo de lugar (castelo × padaria) e os casos legítimos; `cidadeLongeDosDestinos`.
- `resolucao-lugar.service.spec.ts`: os 4 nomes do QA acham o lugar no BD com 0 Google; candidatos por token; cidade não resolvida não herda o destino (Castelo × padaria, sem Google e sem upsert); a cidade é procurada por nome sem `LIMIT 500`.
- `normalizacao-dia.spec.ts`: viagem só do Porto remove «Transição para Lisboa» e as paradas de Lisboa; sem `cidadesLonge` nada muda; Sintra e destinos não são removidos.
- `geracao-progressiva.service.spec.ts`: Porto com resposta da IA com Lisboa → fora do dia; sem coordenadas a regra não age.

## Como testar (stage)
1. **(a)** Viagem do Porto já gerada; apagar as chaves `roteiro:place:v3:*` com lugar e gerar de novo: o log `resolucao_roteiro` mostra `google` 0 para os lugares que já estão em `catalog.places` (inclui «Café Majestic», «Miradouro de Santa Catarina», «Palácio de Cristal», «Fundação de Serralves»).
2. **(b)** Viagem só do Porto: nenhum dia com «Transição para Lisboa» nem paradas de Lisboa. Viagem de Lisboa com Sintra continua com bate-volta.
3. **(c)** «Castelo de São Jorge» não fica ligado à padaria do Porto (fica sem lugar ou ligado ao Castelo de Lisboa).
