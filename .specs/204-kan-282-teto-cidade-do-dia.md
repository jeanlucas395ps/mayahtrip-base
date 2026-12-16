# 204 — Teto do prompt e cidade de cada dia na geração progressiva (KAN-282)

Status: implementada · Origem: KAN-282 (QA 11123) · Repo: mayahtrip-backend

## Problema
- O prompt de títulos (sugerirTitulosComOpenAi) fixava o limite em 3 paradas por dia no tranquilo e em 6 nos demais ritmos, abaixo de tetoParadasPorDia (6/10/14).
- O prompt não dizia em que cidade o viajante está a cada dia.
- A redistribuição mandava as sobras para qualquer dia com vaga. Num roteiro Lisboa/Porto/Paris, os dias 6 e 7 ficavam marcados como Paris mas com lugares de Lisboa e do Porto.
- O catálogo (fallback) era lido com LIMIT 200 por ordem alfabética, juntando todas as cidades, e a última cidade podia ficar sem candidatos.

## Comportamento
1. O prompt usa tetoParadasPorDia(ritmo), sem número fixo, e lista "Dia N: Cidade", com os mesmos blocos de atribuirDestinosAosDias. A transição entre cidades não conta no teto (decisão do Jean, 05/12).
2. Uma parada de uma cidade de destino só vai para os dias dessa cidade. Se não houver vaga, ela sai e não vai para o dia de outra cidade. O mesmo vale para o bate-volta sem dia de passeio.
3. Um dia abaixo do alvo completa com lugares do catálogo da cidade daquele dia (por cityId ou nome), sem repetir lugar.
4. O catálogo é lido com limite de 80 lugares por cidade (row_number por city_id).

## Testes
distribuicao-roteiro.kan282-cidade.spec.ts:
- teto 6/10/14 no prompt e a linha "Dia 6: Paris";
- sobras de Lisboa e do Porto fora dos dias de Paris;
- dias de Paris completados com o catálogo de Paris, até o alvo de 10.
