# Spec 245 — KAN-335: Matcher do catálogo, normalização pt-BR, custo nulo e coordenadas de áreas

- **Jira:** KAN-335 (épico KAN-306)
- **Branch:** fix/kan-335-match-ptbr-coordenadas
- **Target:** stage
- **PRs mergeados na stage:**
  - mayahtrip-backend: PR #123 (0b0dcfd)
  - mayahtrip-app: PR #183 (1912fde)

## Escopo implementado

### AC-O1 — Matcher do catálogo e Google Places sem vínculos errados
- src/modules/roteiro/domain/resolucao-lugar.ts:
  - Rejeita nomes ruidosos com prefixo de código ([LA] ...) ou sufixo de barraca/stand (banco di ..., barraca ..., stand ...).
  - Impede vínculo de paradas de bairro/parque/mercado/monumento com estabelecimentos comerciais não pedidos (Taberna do Bairro alto, Marina Parque das Nações).
  - Exige preservação de mercado/market/mercato quando a parada é um mercado (Time Out Market != Monte Mar Time Out).
  - Impede vínculo de monumento (Duomo di Milano) com praça (Piazza del Duomo).
  - Prioriza candidatos com menor quantidade de tokens extras e maior popularidade (userRatingsTotal).

### AC-O2 — Títulos e cidades 100% em pt-BR
- src/modules/roteiro/domain/normalizacao-dia.ts, geracao-dia.ts, cidade-planejada-dia.ts, geracao-progressiva.service.ts:
  - Adicionadas normalizarNomeCidadePtBr e normalizarTituloPtBr (Milan/Milano MI -> Milão, Lisbon -> Lisboa, Sempione Park -> Parque Sempione, Zürich Lake -> Lago de Zurique, Schweizerisches Nationalmuseum -> Museu Nacional Suíço), mantendo Zürich conforme padrão KAN-274.
  - Aplicadas aos destinos carregados de geography.cities, cidades planejadas dos dias, transições e blocos de tempo livre.

### AC-O3 — Custos sem «Grátis» por padrão
- Backend: validarAtividade converte estimated_cost === 0 para null.
- App (lib/ui/features/detalhe_da_parada/views/seu_plano.dart, topo_da_parada.dart e lib/l10n/): adicionada chave roteiroPrecoNaoInformado («Preço não informado») exibida quando preco == null ou precoPorPessoa == null; «Grátis» só aparece quando o valor for explicitamente 0.

### AC-O4 — Coordenadas de bairros/áreas e monumentos
- src/modules/roteiro/domain/resolucao-lugar.ts: equivalência multilíngue (duomo <-> catedral, museu <-> kunsthaus, etc.) para aceitar traduções pt-BR do Google Places (Duomo di Milano -> Catedral de Milão).
- src/modules/roteiro/application/resolucao-lugar.service.ts: persiste location_lat/location_lng ao resolver no catálogo/Google e usa fallback geográfico da busca na cidade (ou centro da cidade do dia) para bairros/áreas sem place_id (ex.: Navigli).

## Testes executados
- mayahtrip-backend: npx vitest run src/modules/roteiro -> 42/42 arquivos, 362/362 testes passando (incluindo resolucao-lugar.kan335.spec.ts e ajuste do assert antigo em geracao-progressiva.kan282-r2.spec.ts).
- mayahtrip-app: flutter analyze (0 issues nos arquivos alterados) e flutter test test/ui/features/detalhe_da_parada -> 55/55 testes passando.
