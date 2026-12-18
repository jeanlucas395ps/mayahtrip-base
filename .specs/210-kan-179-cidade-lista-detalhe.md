# Spec 210 — KAN-179: Cidade consistente entre lista e detalhe (displayName + lista local)

## Contexto
No reteste da KAN-179 (comentário Jira 11157), lugares OSM já persistidos no banco com `city_id IS NULL` vinham com `cityId: null` e `cityName: null` na lista (`GET /v1/catalog/places?q=...`), enquanto o detalhe (`GET /v1/catalog/places/:id`) resolvia a cidade. Além disso, a «Praça Venâncio José Lisboa» (Vila Buenos Aires, São Paulo) resolvia como «Guarulhos» no detalhe porque o endereço local só tinha o bairro (`Vila Buenos Aires`) sem o nome do município.

## Causa raiz
1. `CatalogoPgRepositorio.buscar` lia `p.city_id` diretamente sem aplicar a resolução de cidade quando `p.city_id IS NULL`; em `CatalogoUseCase.mesclarComOsm`, hits OSM cujo `place_id` já estava na lista local eram ignorados mantendo `cityId: null`.
2. `CatalogoUseCase.comCidade` montava a dica de município apenas a partir de `addresses` (`line1`, `neighborhood`, `postalCode`), ignorando `provider_metadata.displayName` salvo em `catalog.place_external_references` (que contém o município do Nominatim, ex. «São Paulo»).
3. O `city_id` resolvido não era persistido de volta quando estava `NULL` no banco.

## Alterações
- `src/modules/catalogo/domain/cidade-do-lugar.ts`: adiciona `dicaDeCidadeDeReferencias` para extrair `displayName` / endereço de `providerMetadata`.
- `src/modules/catalogo/application/catalogo.use-case.ts`:
  - `comCidade` combina `addresses` + `dicaDeCidadeDeReferencias(lugar.externalReferences)` e persiste `city_id` via `atualizarCidadeSeVazia` quando ausente;
  - `mesclarComOsm` enriquece itens locais ainda sem `cityId` usando o município do hit OSM.
- `src/modules/catalogo/infrastructure/persistence/catalogo-pg.repositorio.ts`:
  - `buscar` chama `preencherCidadesDaLista`, que aplica exatamente a mesma resolução (`addresses` + `provider_metadata` → `cidadeMaisProxima`) para itens locais sem `city_id` e persiste via `atualizarCidadeSeVazia`.
- Testes em `catalogo.use-case.cidade.spec.ts` e `catalogo-pg.repositorio.cidade.spec.ts` cobrindo lista e detalhe para «Praça Venâncio José Lisboa».

