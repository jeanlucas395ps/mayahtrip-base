# 197 — KAN-153 (retrabalho QA 10564): cidade fora do destino, parada órfã e bate-volta sem transição

**Repo:** mayahtrip-backend (roteiro: `domain/geracao-dia.ts`, `domain/normalizacao-dia.ts`, `application/geracao-progressiva.service.ts`, `application/resolucao-lugar.service.ts`)
**Branch:** fix/kan-153-cidade-destino-stage (a partir da origin/stage 15bf910; sem merge da stage em nada) — PR #55, squash 8b69543 na stage. A entrega na main vai com o grupo da KAN-187.
**Base anterior:** specs 192 (KAN-192, distância de bate-volta 150 km), 195 (KAN-153, invariante das transições).

## Problema (QA 10564, stage backend 15bf910)
1. «Cervejaria Ramiro» (Lisboa) como parada do Porto sem lugar: Porto + Sintra Equilibrado, dia 2 «19:00»; só Porto Equilibrado, dia 1 «18:00».
2. Viagem só ao Porto, 3 dias, trazia Lisboa (2/2): dia 2 «13:00 Transição para Lisboa» com paradas de Lisboa; dia 3 terminando em Lisboa sem transição.
3. Lisboa Equilibrado, dia 3: «11:30 Museu Nacional de Arte Antiga» → «15:00 Palácio da Pena» (Sintra) sem transição.

## Causa
1. O próprio prompt do dia usava «Cervejaria Ramiro» como exemplo de nome de lugar, e o modelo copiava-o para o Porto. Sem coordenadas, a regra de 150 km (spec 195) não age; a resolução (KAN-192) recusa o lugar de Lisboa e só marca `not_found`, mas a parada continuava.
2. `cidadeEstaLonge` (spec 192) procurava a cidade só em `geography.cities.name` com `unaccent`, que não existe no banco (cai no `lower(name)`). O nome é o do GeoNames («Lisbon»); «Lisboa» só existe em `geographic_translations`/`geographic_aliases`. Lisboa nunca era encontrada → «não está longe». Cidade desconhecida também ficava, e a parada de Lisboa sem transição do dia 3 passava pelo ramo «bairro fora dos destinos».
3. Parada numa cidade fora dos destinos (bate-volta) era aceita sem transição antes dela.

## Decisão
- **Origem (prompt):** sem nomes reais de exemplo; linha «Cidades permitidas: <destinos> e, no máximo, passeios de um dia a cidades a menos de 150 km delas».
- **Classificação das cidades fora dos destinos** (consulta por `cities.name`, traduções e aliases, chaves com e sem acento, sem `unaccent`; homónimos → o mais perto; fora do catálogo → coordenadas que o modelo deu às paradas):
  - longe (> 150 km de todos os destinos) **ou desconhecida** (não resolve nem tem coordenadas) → sai do dia (paradas e transições);
  - perto → bate-volta, **só a partir de um destino a ≤ 150 km dele** (Lisboa numa viagem Porto + Sintra só a partir de Sintra);
  - banco indisponível → não remove nada; sem coordenadas dos destinos → a regra não age (como na 192).
- **Parada órfã (ponto 1):** parada sem coordenadas numa cidade-destino cujo nome exato só existe no `catalog.places` a > 150 km desse destino sai na geração. Na resolução, se o Google só conhece esse nome (resultado relevante, não localidade) a > 150 km da cidade declarada, a parada é apagada com as transferências que a referenciam (o app recarrega o roteiro no `done`). Na dúvida (nada relevante, homónimo a ≤ 150 km, parada com coordenadas) mantém.
- **Bate-volta sem transição (ponto 3):** `garantirBateVoltas()` (passada final, depois de juntar/reordenar, também após o complemento) insere «Transição para X» antes da primeira parada em X, entre a parada anterior e ela (parada − 60 min, ou o meio do intervalo). Transição não conta no teto (decisão 10547). A transição de bate-volta do modelo passa a sair de onde o viajante está.
- **Invariantes:** região (acima) reaplicada no fim, depois do complemento/mínimo; `garantirTransicoes` exige que o item seguinte à transição seja uma parada na cidade de chegada (ou uma transição que sai dela); a cidade onde se dorme ignora bate-volta (dia que termina em Cascais a partir de Sintra dorme em Sintra); a «cidade do dia» só pode ser um destino.

**Regra «só Porto e região»:** mantida a regra atual de 150 km. Sintra numa viagem só a Lisboa continua permitida como bate-volta (< 150 km); restringir além disso é decisão de produto.

## Testes
- `application/geracao-progressiva.kan153-qa10564.spec.ts` (pipeline real `rodar` com OpenAI simulada, geografia como no seeder: «Lisbon» + tradução «Lisboa», Porto, Sintra, Cascais): cenários exatos do QA (Ramiro nos dois roteiros; gerações #0 e #1 do só Porto; Lisboa dia 3 MNAA → Pena; Lisboa Equilibrado completo com Sintra e Cascais; teto com transição; Lisboa a partir do Porto numa viagem Porto + Sintra; prompt). **Propriedade:** 5 cenários × 150 gerações aleatórias (com complementos) = 750 roteiros, verificando região, transição antes de bate-volta, transições, teto e onde se dorme.
- `application/resolucao-lugar.service.spec.ts`: Ramiro só em Lisboa → parada e transferências apagadas; na dúvida mantém.
- `geracao-progressiva.service.spec.ts`: KAN-192 atualizado (cidade desconhecida sai; sem coordenadas dos destinos não age).
- Suíte do backend: 162 arquivos, 1828 testes OK. A consulta nova foi conferida só leitura no Postgres de dev («Lisboa» → Lisbon pela tradução).

## Limites
Sem OpenAI real (sem segredos) e sem o catálogo/geography de stage (o dev tem 121 cidades, sem Porto/Sintra).

## Riscos
- Cidade desconhecida tratada como longe pode tirar bairros escritos como cidade ou cidades ausentes em `geography.cities`.
- A remoção na resolução pode deixar um dia abaixo do mínimo de 3 paradas (KAN-191).
- Sintra numa viagem só a Lisboa continua permitida (< 150 km).

## Como testar (stage)
Gerar várias vezes: só Porto 3 dias Equilibrado; Porto + Sintra 3 dias Equilibrado; Lisboa 4 dias Equilibrado e Tranquilo. Nenhuma parada/transição de Lisboa (ou outra cidade > 150 km) no só Porto; nenhuma «Cervejaria Ramiro» no Porto; toda parada em Sintra/Cascais numa viagem a Lisboa vem depois de uma «Transição para …» no mesmo dia; teto por ritmo mantido (transição fora da contagem); KAN-189/191 sem regressão.
