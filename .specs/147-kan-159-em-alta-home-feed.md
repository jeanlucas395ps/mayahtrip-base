# [Bug][app-v2] «Em alta na semana» na Home via GET /v1/feed?aba=em-alta (KAN-159)

- Slug: `kan-159-em-alta-home-feed`
- Status: `rascunho`
- Data: 2026-12-02
- Última atualização: 2026-12-05
- Responsável: Developer MayahTrip
- Repositório: `mayahtrip-app`
- Docs relacionados: `.docs/BUSINESS/05-inicio.md`, `.docs/BUSINESS/09-explorar-feed.md`, `.docs/BUSINESS/10-comentarios-e-curtidas.md`, `.docs/QA.md`
- Specs relacionadas: `kan-147-views-em-alta-semanal` (`133-…`); `kan-119-feed-publico-convidado` (`127-…`); `kan-132-feed-em-alta-convidado` (`128-…`); irmãs deste lote: `kan-155-moeda-viagem-alinhada`, `kan-152-posts-placeid-uuid-v5`, `kan-156-destino-idioma-interface`, `kan-157-convidado-vaga-adulto`
- ADRs relacionados: nenhum
- Issue: [KAN-159](https://mayahtripdev.atlassian.net/browse/KAN-159) · lote [KAN-151](https://mayahtripdev.atlassian.net/browse/KAN-151) · ranking API [KAN-147](https://mayahtripdev.atlassian.net/browse/KAN-147)
- Dependência: ranking «Em alta» já na API (KAN-147 / contrato `GET /v1/feed?aba=em-alta`)

## 1. Contexto

**Problema:** a secção **«Em alta na semana»** da Home autenticada ainda chama `GET /v1/catalog/places` e mostra lugares do seed com `totalReviews` (ex.: «293 MIL»), em vez do feed semanal de posts/reviews.

**Quem sente:** utilizador logado no Início; QA a validar o bloco «Em alta».

**Fatos:**

1. Decisões fechadas (02/12 11:44 e 10:58): a secção vem de `GET /v1/feed?aba=em-alta` (posts e reviews, janela semanal; semana actual vazia → anterior); se `items` estiver vazio, a secção **não** aparece; kicker «{Cidade} · {N} curtida(s)».
2. O ranking (KAN-147) já está na API; esta fatia é **app puro**.
3. Contrato actual do feed: objecto com `items` / `janela` (aceitar também array legado se ainda existir).
4. Like: `POST /v1/posts/<id>/likes` (para preparar cenário de teste com 1 curtida).

## 2. Necessidade de negócio

A Home deve reflectir o que está em alta na comunidade esta semana, não um catálogo de seed com contagem de reviews inventada.

## 3. Objetivo e resultado observável

1. Home logada consome `GET /v1/feed?aba=em-alta` para «Em alta na semana».
2. Sem itens → secção ausente; com itens → cartões de post/review e kicker correcto.
3. Rede: nenhum `GET /v1/catalog/places` para esta secção.
4. Fallback de janela «anterior» (API já devolve `janela:"anterior"`) é respeitado na UI.

## 4. Usuários e permissões

| Persona/papel | O que pode fazer | Restrições |
| ------------- | ---------------- | ---------- |
| Conta autenticada | Ver «Em alta na semana» na Home quando há itens | Leitura do feed; like exige conta (já existente) |
| QA | Forçar feed vazio / post com 1 like; inspeccionar rede | HML/staging, 390×844 |

## 5. Escopo

### 5.1 Dentro do escopo

- `mayahtrip-app`: substituir a fonte de dados da secção «Em alta na semana» na Home por `GET /v1/feed?aba=em-alta`.
- Aceitar contrato actual (`{ items, janela, … }`) e, se ainda existir, array legado.
- Ocultar a secção quando `items` (ou lista equivalente) estiver vazio.
- Kicker: «{Cidade} · {N} curtida(s)» (singular/plural conforme N).
- Rede da Home: esta secção **não** dispara `GET /v1/catalog/places`.
- Mostrar itens quando a API devolver `janela: "anterior"` (AC-D1 / fallback já na API).

### 5.2 Fora de escopo

- Algoritmo de ranking / views / score — **KAN-147** (`kan-147-views-em-alta-semanal`).
- Capas placeholder — **KAN-160**.
- Redesign do carrossel além do necessário para ligar posts/kickers.
- Specs irmãs: `kan-155-moeda-viagem-alinhada`, `kan-152-posts-placeid-uuid-v5`, `kan-156-destino-idioma-interface`, `kan-157-convidado-vaga-adulto`.

## 6. Comportamento esperado

1. Home logada carrega → pedido de rede `GET /v1/feed?aba=em-alta` (e não `GET /v1/catalog/places` para montar esta secção).
2. Resposta com `items: []` (ou lista vazia) → a secção «Em alta na semana» **não** é renderizada.
3. Resposta com pelo menos um post/review → secção aparece; cada cartão reflecte o item do feed; kicker «{Cidade} · 1 curtida» quando N=1 (e plural quando N>1).
4. Se `janela` for `"anterior"` e houver itens → UI mostra esses itens (não esconde por ser semana anterior).
5. Toque no cartão segue o fluxo existente de página do lugar / post conforme o contrato do item (sem inventar navegação nova fora do produto).

## 7. Critérios de aceite

### Obrigatórios (AC-O)

- [ ] **AC-O1** — Dado HML sem posts em alta (`GET /v1/feed?aba=em-alta` com `items` vazio), quando o utilizador abre a Home logada, então a secção «Em alta na semana» **não** aparece; verificado por inspeção UI + resposta de rede; ambiente: HML/staging, 390×844.

- [ ] **AC-O2** — Dado um post de teste com **1 like** na janela semanal, quando a Home carrega, então a secção aparece com esse post e kicker «{Cidade} · 1 curtida»; verificado por UI + payload do feed (like via `POST /v1/posts/<id>/likes` se necessário para montar o cenário); ambiente: HML/staging.

- [ ] **AC-O3** — Dado a Home logada, quando a secção «Em alta» é carregada, então a rede mostra `GET /v1/feed?aba=em-alta` e **nenhum** `GET /v1/catalog/places` atribuível a esta secção; verificado por log/HAR de rede; ambiente: HML/staging.

### Desejáveis (AC-D)

- [ ] **AC-D1** — Dado semana actual vazia e semana anterior com itens (`janela: "anterior"` na API), quando a Home carrega, então a secção mostra os itens da anterior; verificado por payload + UI; ambiente: HML (cenário de teste / seed).

## 8. Premissas e decisões

| ID  | Tipo     | Descrição | Dono | Validação |
| --- | -------- | --------- | ---- | --------- |
| D-1 | decisão  | Fonte = `GET /v1/feed?aba=em-alta`; vazio → secção oculta; kicker «{Cidade} · {N} curtida(s)». Decisões 02/12 11:44 e 10:58. | Jean / produto | BUSINESS/05; AC-O* |
| D-2 | decisão  | Aceitar contrato actual do feed (objecto `items`/`janela`) e array legado se ainda existir. | Pedido KAN-159 | parsing no app |
| P-1 | premissa | Ranking e fallback de janela já estão correctos na API (KAN-147); o app só consome. | Developer | AC-D1 |
| P-2 | premissa | Like de teste usa `POST /v1/posts/<id>/likes`. | Pedido KAN-159 | AC-O2 |

## 9. Impactos

| Área                   | Impacto |
| ---------------------- | ------- |
| Arquitetura/contratos  | Home deixa de depender de `catalog/places` para «Em alta»; consome feed |
| Dados                  | Posts/reviews do feed; não lugares seed |
| UI/UX e acessibilidade | Secção pode desaparecer (vazio); kicker com singular/plural |
| Segurança              | Token da sessão nas chamadas autenticadas do feed, se exigido |
| Observabilidade        | não se aplica |

## 10. Plano de testes

- Widget/ViewModel: mock feed vazio → secção ausente; mock com 1 item e 1 like → kicker; mock `janela: anterior`.
- Manual + rede: Home logada; confirmar URL do feed e ausência de `catalog/places` nesta secção.
- Casos de borda: array legado vs objecto; N=0 oculto; N=1 singular; N≥2 plural.

## 11. Riscos e rollback

| Risco | Probabilidade | Impacto | Mitigação |
| ----- | ------------- | ------- | --------- |
| Feed autenticado exigir query extra (GPS) não documentada | média | média | Seguir contrato actual; não reintroduzir catalog |
| Capas ausentes nos posts | média | baixa | KAN-160 fora de escopo; aceitar estado actual da API |

- Rollback: reverter o commit do app desta fatia.
- Critério para abortar: endpoint `aba=em-alta` indisponível em HML — bloquear implementação até API estável (KAN-147).

## 12. Perguntas em aberto

| Pergunta | Bloqueante? | Dono | Prazo |
| -------- | ----------- | ---- | ----- |
| Copy do subtítulo «Os mais curtidos dos últimos 7 dias» deve mudar nesta fatia? | não | Produto | pós-merge (já sinalizado em BUSINESS/05) |
| Quantidade máxima de cartões no carrossel (protótipo = 4)? | não | Produto | `A DEFINIR` em BUSINESS/05 |

## 13. Resultado

Home logada mostra «Em alta na semana» a partir do feed semanal; some quando vazio; deixa de usar o catálogo de lugares do seed para esta secção.

## 14. Definition of Ready

- [x] Problema, usuário e valor claros
- [x] Escopo e fora de escopo explícitos
- [x] Critérios de aceite mensuráveis (`AC-*`)
- [x] Premissas com dono e validação
- [x] Impactos mapeados
- [x] Plano de testes definido
- [x] Riscos e rollback definidos
- [x] Sem pergunta bloqueante em aberto
- [ ] Spec revisada com `refine-spec`
- [ ] Aprovada pelo responsável

## Retrabalho 05/12/2026 (QA flow stage, 03/12 20:58 — AC-O3)

- **Achado do QA:** AC-O2 passa (cityName ok). AC-O3 falha: além de GET `/v1/feed?aba=em-alta`, a Home pedia GET `/v1/catalog/places/{id}/cover` (404) para a imagem do cartão.
- **Correção (app):** `LugaresRepositoryApi.sincronizarEmAltaDoFeed` não aponta mais `fotoUrl` para o catálogo; o cartão usa o placeholder. A API não tem rota pública para a mídia do post, e a capa do lugar viola o AC-O3.
- **Teste:** `test/ui/features/inicio/kan_159_em_alta_feed_test.dart` (cartão sem URL de `/catalog/places`).
- **Branch / PR:** `fix/kan-159-em-alta-sem-catalogo` → `stage` (mayahtrip-app).
- **Como testar:** AC-O1 sem posts em alta → seção ausente. AC-O2 post com 1 like → «{Cidade} · 1 curtida». AC-O3 rede da Home: GET /feed?aba=em-alta e nenhum GET /catalog/places (inclusive /cover).
