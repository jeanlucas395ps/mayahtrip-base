# 175 — KAN-164: nota e categoria reais no cartão do lugar do feed

**Repos:** mayahtrip-backend (comunidade), mayahtrip-app (explorar)
**Branch:** feat/kan-164-nota-categoria-feed

## Problema
No Explorar → Para você, o cartão do lugar mostrava «★ 0 · Outros». Os `places` do feed só traziam `{id, name, cityId, cityName}` e o app usava valores padrão.

## Contrato (aditivo)
Cada item de `places` nas listagens de posts (`GET /v1/feed` e afins) passa a trazer:

| campo | tipo | regra |
|---|---|---|
| `averageRating` | number \| null | `catalog.place_ratings_summary`, 1 casa decimal; null sem avaliações |
| `totalReviews` | number | 0 sem avaliações |
| `categorySlug` | string \| null | mesma regra do `GET /catalog/places/{id}` (slug oficial → alias → `outros`); null sem categoria |
| `categoryName` | string \| null | nome da categoria no idioma do pedido (`CATEGORIAS_LUGAR.nomes`) |

## App
- `PublicacaoApi.resumoDosLugares` lê `averageRating` e `categoryName`.
- `PostFeed` passa a ter `notaLugar` e `categoriaLugar`.
- O cartão (`ResumoLugarCard`) mostra «4,5 · Restaurante» (pt/es) ou «4.5 · Restaurant» (en).
  - Sem dados do post, usa o lugar do catálogo, se tiver avaliações.
  - Omite a parte desconhecida (sem nota não há estrela); nunca mostra «★ 0 · Outros».

## AC-O1
Post com lugar que tem nota e categoria → o cartão mostra a nota e a categoria da API (4,5 · Restaurante).
