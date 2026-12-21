# 229 — KAN-408: Ordenar relevância da pesquisa por hierarquia geográfica e match específico

## Contexto
Pedido do Jean (21/12/2026): ao pesquisar no app, os resultados precisam seguir uma ordem clara de relevância geográfica e turística, evitando estabelecimentos antes de países, estados e cidades, mas promovendo resultados de nome específico quando buscados diretamente.

## Hierarquia e Regras
1. **Tier 1 — País** (`pais`)
2. **Tier 2 — Estado / Região** (`estado`)
3. **Tier 3 — Cidade** (`cidade`)
4. **Tier 4 — Ponto turístico** (`ponto_turistico`)
5. **Tier 5 — Experiências e estabelecimentos** (`experiencia_estabelecimento`) — itens sem tipo classificado ficam no fallback ao fim do Tier 5.

### Regra de nome específico (AC-O4)
- Quando não há entidade geográfica (País/Estado/Cidade) com match exato para o termo buscado, resultados específicos de Tier 4 ou Tier 5 com match exato normalizado ou alta similaridade de tokens significativos (ex.: «Copacabana Palace», «A Casa do Porco», «Restaurante Figueira Rubaiyat», «Torre Eiffel») são promovidos para o topo.
- Entre promovidos: match exato > menor tier (Ponto turístico acima de Estabelecimento) > maior similaridade > popularidade/rating > ordem alfabética.

### Normalização e desempate intra-tier
- Normalização de acentos/diacríticos, caixa e pontuação («sao paulo» == «São Paulo»).
- Desempate intra-tier: match exato > prefixo exato > contém termo > popularidade (`averageRating * log10(totalReviews + 1)`) > `averageRating` > ordem alfabética.

## Solução
- **Backend (`mayahtrip-backend`):**
  - Novo módulo de domínio `src/modules/catalogo/domain/relevancia-busca.ts` (`normalizarTermoBusca`, `classificarTipoEntidadeBusca`, `rotuloTipoEntidadeBusca`, `ordenarPorRelevanciaBusca`).
  - `CatalogoRepositorio` / `CatalogoPgRepositorio`: novo método `buscarEntidadesGeograficas(termo, idioma)` consultando `geography.countries`, `geography.regions` e `geography.cities` (com traduções e normalização acento-insensível) em uma única query `UNION ALL`.
  - `CatalogoUseCase.buscar`: classifica `entityType` e `entityTypeLabel` em `deGoogleHit`, enriquece buscas globais sem filtro de cidade (preservando KAN-371) com entidades geográficas deduplicadas, ordena com `ordenarPorRelevanciaBusca` e atualiza a versão do cache (`text-v5`).
- **App (`mayahtrip-app`):**
  - `Lugar` e `LugaresApi._deBusca`: leitura de `entityType` e `entityTypeLabel` + getter `rotuloTipo`.
  - `BuscaView`: preserva integralmente a ordem recebida da API e exibe `lugar.rotuloTipo` em pt-BR (País, Estado, Cidade, Ponto turístico, Restaurante/Experiência).

## Testes
- Backend: `relevancia-busca.spec.ts` (7 testes) + `catalogo.use-case.relevancia.spec.ts` (4 testes); suíte `src/modules/catalogo/`: 27 arquivos, 244 testes OK.
- App: `kan_408_relevancia_busca_test.dart`; suíte `test/ui/features/busca/`: 25 testes OK + `flutter analyze` limpo.
