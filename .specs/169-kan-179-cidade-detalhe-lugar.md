# [Bug][api-v2] Cidade no detalhe do lugar (KAN-179)

- Slug: `kan-179-cidade-detalhe-lugar`
- Status: `em execução`
- Data: 2026-12-05
- Última atualização: 2026-12-05
- Responsável: Mayahtrip Developer 2
- Repositório: `mayahtrip-backend`
- Docs relacionados: `.docs/BUSINESS/07-busca.md`, `.docs/BUSINESS/08-pagina-do-lugar.md` (kicker «categoria · cidade»)
- Specs relacionadas: KAN-129 (busca com cidade), KAN-192 (resolver de lugares, Developer 1 — não alterado)
- ADRs relacionados: nenhum
- Issue: [KAN-179](https://mayahtripdev.atlassian.net/browse/KAN-179)

## 1. Contexto
Busca «Lisboa» → «Praça João Francisco Lisboa». Na lista (GET /v1/catalog/places?q=Lisboa) o item vem com cityName «São Paulo». No detalhe (GET /v1/catalog/places/{id}) cityName e cityId vêm null e o endereço só tem bairro (cityId null). A página do lugar mostra «PARQUE E NATUREZA ·» sem cidade.
**Fato:** lugares gravados por seed/Google/OSM podem ficar sem `catalog.places.city_id`; o detalhe só lê a cidade por esse vínculo. A lista de hits OSM usa o cityName do Nominatim.

## 2. Necessidade de negócio
A ficha do lugar precisa do kicker «{categoria} · {cidade}» coerente com a lista.

## 3. Objetivo e resultado observável
1. Lugar sem city_id, com coordenada, → detalhe com cityId e cityName da cidade mais próxima, no idioma pedido.
2. Endereços sem cityId recebem o mesmo cityId.
3. Sem coordenada ou sem cidade perto (±0,5°) → null, sem inventar.

## 4. Usuários e permissões
| Persona/papel | O que pode fazer | Restrições |
| --- | --- | --- |
| Qualquer visitante | Ler a ficha pública do lugar | — |

## 5. Escopo
### 5.1 Dentro do escopo
- `CatalogoRepositorio.cidadeMaisProxima(lat, lng, idioma)` (Postgres: `geography.cities` + `geographic_translations`).
- `CatalogoUseCase.lugar`: completa cidade só na leitura (não grava).
### 5.2 Fora de escopo
- Backfill de `city_id` no banco e resolução de cidade no upsert/enriquecimento (resolver de lugares, Developer 1).
- Cidade dos hits Google na busca (KAN-129) e coordenada padrão sem GPS.

## 6. Comportamento esperado
- `city_id` gravado → usa o gravado, sem consulta extra.
- Sem `city_id` e com lat/lng → cidade mais próxima na caixa ±0,5°, ordenada por distância equiretangular; nome traduzido quando houver.
- Falha da consulta → loga aviso e devolve a ficha sem cidade (nunca 500 por isso).

## 7. Critérios de aceite
- [ ] **AC-1** — Dado lugar da busca com cidade, quando GET /catalog/places/{id}, então cityName e cityId preenchidos e cityName igual ao da lista; verificado por resposta da API.
- [ ] **AC-2** — Dado o mesmo lugar no app, quando abre a página do lugar, então kicker «Parque e natureza · São Paulo»; verificado por print.
- [ ] **AC-3** — Dado lugar sem coordenada ou sem cidade perto, então cityName null (sem inventar); verificado por teste unitário.

## 8. Premissas e decisões
- Caixa de ±0,5° (~55 km) e cidade mais próxima: em metrópoles com subdistritos cadastrados como cidade, pode vir o subdistrito; a base local tem só cidades (GeoNames), aceitável para o kicker.
- Sem gravação: evita mexer no pipeline de upsert/enriquecimento.

## 9. Testes
- Unitário: `src/modules/catalogo/application/catalogo.use-case.cidade.spec.ts` (preenche, não consulta quando há city_id, null sem coordenada/sem cidade, falha não derruba).
- SQL validado com EXPLAIN no Postgres local; integração com API fica para o QA.

## 10. Como testar
- AC-1: GET /v1/catalog/places/{id}?idioma=pt-BR de um lugar listado com «São Paulo» → cityName «São Paulo» e cityId preenchido.
- AC-2: abrir a página do lugar no app → «Parque e natureza · São Paulo».
