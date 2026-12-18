# Spec 211 — KAN-285: Modos de rota (a pé / carro) por distância entre paradas

## Contexto
Decisão do Jean Lucas em 16/12/2026 às 11:22 (reprovação do AC-O2 no comentário Jira 11132):
A rota entre cada par de paradas consecutivas deve escolher o modo de deslocamento conforme a distância em linha reta:
- `< 1 km`: só a pé (`WALK` / `travelmode=walking`);
- `1 km` a `5 km` (inclusive): a pé e de carro (`WALK` e `DRIVE`; no app o usuário escolhe entre os dois);
- `> 5 km`: só de carro (`DRIVE` / `travelmode=driving`).

## Alterações — Backend (`mayahtrip-backend`)
- `src/modules/roteiro/domain/rota-google.ts`:
  - `modosPorDistanciaMetros(distanciaMetros)` e `modosPorPontos(pontos)` implementando os limites exatos (`< 1000`, `1000..5000`, `> 5000`).
  - `calcularRotaGoogle` calcula cada par consecutivo de paradas na Routes API com `travelMode: 'WALK'` e/ou `'DRIVE'` conforme a distância do trecho, mantendo total compatibilidade nos campos de topo (`pontos`, `distanciaMetros`, `duracaoSegundos`, `fallback`) e adicionando `modosDisponiveis`, `trechos` e `rotasPorModo`.
  - `estimativaRotaFallback` aplica a mesma regra por trecho (5 km/h para `WALK`, 30 km/h para `DRIVE`).
- `src/modules/roteiro/interface/http/dto/roteiro.dto.ts` e `roteiro.controller.ts`: campo opcional `travelMode?: 'WALK' | 'DRIVE'` em `POST /trips/:id/itinerary/route`.
- `src/modules/roteiro/domain/rota-google.spec.ts`: testes cobrindo `< 1 km`, `1 km`, `1–5 km`, `5 km` e `> 5 km`, além de fallback e `modoPreferido`.

## Alterações — App (`mayahtrip-app`)
- `lib/data/services/mapas_service.dart`:
  - `ModoRotaMapa`, `distanciaHaversineMetros`, `modosRotaParaDistanciaMetros`, `modosRotaParaPontos`.
  - `uriDaRotaNoGoogle` e `abrirRotaNoMapa` passam a aplicar `travelmode=walking` ou `travelmode=driving` conforme a regra.
  - `abrirRotaNoMapaComEscolha(context, pontos)`: abre direto quando há 1 modo (`< 1 km` a pé, `> 5 km` carro) ou abre seletor modal com «A pé» e «De carro» quando ambos se aplicam (`1–5 km` ou dia misto).
- `lib/ui/features/roteiro_mapa/views/roteiro_mapa_view.dart` e `lib/ui/features/roteiro_lista/views/roteiro_lista_view.dart`: usam `abrirRotaNoMapaComEscolha`.
- `lib/l10n/app_{pt_BR,pt,en,es}.arb` + `flutter gen-l10n`: strings `roteiroMapaEscolherModoTitulo`, `roteiroMapaModoAPe`, `roteiroMapaModoCarro`.
- `test/data/services/kan_285_modos_rota_test.dart`, `outros_services_test.dart` e `roteiro_mapa_view_test.dart`.

