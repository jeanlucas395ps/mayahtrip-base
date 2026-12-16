# 205 — Município do Nominatim decide a cidade do lugar na divisa (KAN-179)

Status: implementada · Origem: KAN-179 (QA 10579) · Repo: mayahtrip-backend

## Problema
- Lugares sem city_id (OSM, seed) tinham a cidade escolhida pelo centro mais próximo (caixa de ±0,5°), na lista OSM e no detalhe.
- Perto da divisa de um município grande, o centro da cidade vizinha fica mais perto: a Praça Cidade de Lisboa (São Paulo) caía em Osasco e a Praça Venâncio José Lisboa em Guarulhos. A lista mostrava «São Paulo» (Nominatim) e o detalhe outra cidade.

## Comportamento
1. dicaDeCidade(...) junta os textos que citam o município: cidade do Nominatim e displayName (hit OSM e upsert), e linha, bairro e CEP do endereço (detalhe).
2. A dica vai para cidadeMaisProxima → escolherCidadeDoLugar, que já dá peso 0,05 à cidade citada (regra do endereço do Google da KAN-359, spec 359 #92).
3. A lista OSM grava o city_id escolhido com a dica (COALESCE com o novo valor), então o detalhe do mesmo lugar devolve a mesma cidade e o mesmo cityId.
4. Sem dica, o comportamento continua o da KAN-359 (centro mais próximo com peso de relevância). Sem cidade perto, null.

## Fora de escopo
- Recalcular em lote os city_id já gravados: lugares gravados com a cidade errada são corrigidos quando voltam na busca (o upsert sobrescreve o city_id).

## Testes
- cidade-do-lugar.kan179-r2.spec.ts: Osasco sem dica (reprovado) × São Paulo com dica; Guarulhos × São Paulo; dicaDeCidade.
- catalogo.use-case.spec.ts: hit OSM chama cidadeMaisProxima com o município e grava cityId/cityName iguais.
- catalogo.use-case.cidade.spec.ts: detalhe passa o endereço como dica.
