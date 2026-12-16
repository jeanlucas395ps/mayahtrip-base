# [Roteiro IA][api-v2] Resolver o lugar de cada parada na ordem Redis, BD e Google Places (KAN-192)

- Slug: `kan-192-resolver-lugar-redis-bd-places`
- Status: `rascunho`
- Data: 2026-12-03
- Última atualização: 2026-12-03
- Responsável: Developer MayahTrip
- Repositório: `mayahtrip-backend`
- Docs relacionados: `.docs/BUSINESS/17-roteiro-lista.md`, `.docs/QA.md` §3 API
- Specs relacionadas: `kan-191-gerar-roteiro-dia-a-dia` (`162-…`), `kan-190-cliente-openai-itinerary-day` (`161-…`); irmã ainda não gravada: `kan-193-sse-progresso-geracao`; relacionadas: `kan-153-distribuir-paradas-roteiro-sugerido`
- ADRs relacionados: `mayahtrip-backend/adrs/0023-geracao.md`
- Issue: [KAN-192](https://mayahtripdev.atlassian.net/browse/KAN-192) · story [KAN-189](https://mayahtripdev.atlassian.net/browse/KAN-189) · épico [KAN-187](https://mayahtripdev.atlassian.net/browse/KAN-187)
- Dependência: `162-kan-191-gerar-roteiro-dia-a-dia`

## 1. Contexto

**Problema:** a geração dia a dia (KAN-191) grava paradas `skeleton` com nome, cidade e coordenadas da IA, mas não liga `place_id`. O enriquecimento antigo só faz ILIKE no `catalog.places`. Sem Redis nem Google, a maioria fica sem foto, endereço ou coordenada de um lugar real.

**Quem sente:** viajante PRO a gerar o roteiro; QA no mayahtrip-hml.

**Fatos:**

1. A ordem alvo desta task (não a do PHP) é Redis → `catalog.places` → Google Places API New (já usada no catálogo).
2. Chave de cache: `roteiro:place:v1:{sha1(nome normalizado | city_id | lat 3 casas | lng 3 casas | idioma)}` → `{placeId, googlePlaceId}`; TTL = `cacheTtlSegundos` (padrão 30 dias, ~2592000 s). Cache negativo 24 h.
3. Relevância do PHP: o 1.º resultado só é aceite se o nome contém o outro ou `similar_text` > 40% do comprimento do nome da atividade; senão a parada fica `not_found` com os dados da IA.

## 2. Necessidade de negócio

P0 do Jean: o roteiro com IA só fecha como produto PRO quando as paradas têm lugar real (foto e coordenadas). Esta fatia desbloqueia a tela do app e o AC de enriquecimento do KAN-153.

## 3. Objetivo e resultado observável

1. Depois da geração dia a dia, cada parada skeleton é resolvida na ordem Redis → BD → Google, com concorrência limitada (4) e timeout de 10 s por chamada de busca.
2. Hit no Redis ou no BD não chama o Google; hit no BD regrava a chave no Redis. O que vier do Google entra em `catalog.places` (upsert existente, com detalhes/fotos) e no Redis.
3. Similaridade insuficiente ou busca vazia: `enrichment_status = not_found`, sem `place_id`, dados da IA preservados. Nova geração em < 24 h não repete a chamada paga (cache negativo).

## 4. Usuários e permissões

| Persona/papel | O que pode fazer | Restrições |
| ------------- | ---------------- | ---------- |
| Viajante PRO | Gera o roteiro e vê paradas com lugar | Depende de chave Places no ambiente; Free segue o catálogo da KAN-153 |
| QA | Confere Redis 6380, SELECT e logs sem segredos | Não imprime chaves do Places ou Redis |

## 5. Escopo

### 5.1 Dentro do escopo

- Resolução por parada após a geração KAN-191, sem alterar o contrato dia a dia.
- Cliente Places API New e upsert de `catalog.places` reutilizados, não duplicados.
- `enrichment_status` passa a admitir `not_found` (migration retrocompatível).
- GET aditivo: `enrichmentStatus` pode ser `not_found`.

### 5.2 Fora de escopo

- SSE detalhado por parada / stats do job (KAN-193).
- Tela do app (KAN-194).
- Alterar `.env`, Keys/ ou valores de chaves.

## 6. Comportamento esperado

Para cada parada sem `place_id` (ou `skeleton`/`not_found`):

1. **Redis.** Hit positivo liga `place_id` e marca `ready`. Hit negativo (`notFound`) marca `not_found` e não chama o Google.
2. **BD.** `catalog.places` por `google_place_id` conhecido, ou nome normalizado + `city_id` (e distância ≤ 300 m se houver coordenadas). Hit: liga, grava Redis (TTL 30 d), `ready`.
3. **Google.** `searchText` com `locationBias` nas coordenadas da IA (ou da cidade); se vazio, `searchNearby` raio 200 m. Descarta resultado que é só locality/political. Aceita o 1.º relevante (regra PHP). Upsert no catálogo (fluxo existente, com details/fotos), grava Redis, liga a parada.
4. Se nada servir: `not_found` + cache negativo 24 h. A parada mantém título, endereço e coordenadas da IA.
5. Até 4 resoluções em paralelo. Falha num lugar não aborta os outros nem a geração dos dias. Logs estruturados (fonte, buscas Google, TTL) **sem chave e sem texto do viajante**.

## 7. Critérios de aceite

- [ ] **AC-O1** — Dado Redis vazio e lugar ausente no `catalog.places`, quando a geração resolve a parada, então há 1 busca ao Google, a linha aparece no catálogo, existe `roteiro:place:v1:*` com TTL ~2592000 s e a parada tem `place_id`. Verificado por teste unitário + (hml) log, SELECT e redis-cli TTL.
- [ ] **AC-O2** — Dado o mesmo lugar já resolvido, quando gero outro roteiro com a mesma parada, então 0 buscas ao Google (hit no Redis). Verificado por teste unitário (contador).
- [ ] **AC-O3** — Dada a chave Redis apagada e o lugar já no BD, quando gero de novo, então 0 buscas ao Google, o lugar vem do BD e a chave volta ao Redis. Verificado por teste unitário.
- [ ] **AC-O4** — Dado um título cujo 1.º resultado Google tem similaridade < 40%, quando a parada é resolvida, então o lugar NÃO é ligado e a parada fica `not_found` com os dados da IA. Verificado por teste unitário.
- [ ] **AC-O5** — Dado um roteiro de 5 dias gerado no hml, quando consulto as paradas, então ≥ 80% das paradas não-transição têm `place_id` com foto e coordenadas. Verificado por SELECT no mayahtrip-hml (QA).
- [ ] **AC-D1** — Dada parada `not_found`, quando gero de novo em < 24 h, então não chama o Google (cache negativo). Verificado por teste unitário.

## 8. Premissas e decisões

| ID  | Tipo     | Descrição | Dono | Validação |
| --- | -------- | --------- | ---- | --------- |
| P-1 | premissa | A geração dia a dia da KAN-191 já persiste `location_*`, `city` e `skeleton`. | Jean | 162 / código |
| D-1 | decisão  | Ordem Redis → BD → Google (alvo api-v2), mesmo o PHP não usar Redis para Places. | Jean | briefing |
| D-2 | decisão  | Reusar `GooglePlacesCliente` (API New) e `upsertDeOsm` / `enriquecerUpsertGoogle`. | Jean | briefing |
| D-3 | decisão  | «1 chamada ao Google» no AC-O1 conta a busca (searchText / searchNearby). Details e foto fazem parte do upsert do mesmo lugar. | Dev | testes |

## 9. Impactos

| Área                   | Impacto |
| ---------------------- | ------- |
| Arquitetura/contratos  | GET aditivo com `not_found`; geração AI chama o resolvedor após os dias. |
| Dados                  | Constraint de `enrichment_status` inclui `not_found`; novos `catalog.places` via upsert. |
| UI/UX e acessibilidade | nenhum neste incremento (KAN-194). |
| Segurança              | Não logar chaves nem texto do viajante; timeout e cache negativo limitam custo. |
| Observabilidade        | Log por parada: fonte (`redis`/`catalog`/`google`/`not_found`), buscas, TTL. |

## 10. Plano de testes

- Widget/unitário: chave de cache, relevância/similaridade, AC-O1 a O4 e AC-D1 com Redis/Google/BD falsos; regressão da geração KAN-191; `tsc --noEmit`.
- Integração: não neste incremento (hml é do QA).
- Manual no frame 390×844: não se aplica (API).
- mayahtrip-hml: AC-O1/O2/O3/O5 após `migration:run` (Redis 6380, Places no `.env` sem imprimir valores).

## 11. Riscos e abertos

- Cota da Places API New em gerações grandes — mitigado por Redis, BD, cache negativo e concorrência 4.
- Extensão `unaccent` pode faltar no hml — fallback de normalização em JS.
