# 216 — KAN-327: Hit-test poligonal do mapa «Onde já estive», tolerância de toque e plural de 0 países

- **Jira:** KAN-327 (épico KAN-305, retorno `qa-reprovado`)
- **Repo:** `mayahtrip-app` (branch aberta a partir de `origin/stage` por tocar arquivos `lib/l10n/` já atualizados em `stage`)

## Problema (QA 13/12 — comentário 10972)
1. **AC-O1 (toque no mapa em Web/iOS/Android):**
   - `Listener` externo ao `InteractiveViewer` + `Path.contains(svg)` (dependente do backend gráfico) falhava em toques na metade leste (Austrália abrindo Líbia, China abrindo Tunísia) e não abria nenhum sheet para países pequenos/arquipélagos (Portugal com ~2,8 px de largura e Japão com ilhas de ~2 px em tela 390 px).
   - `_aplicarZoom` aplicava translação pelo ponto de cena em vez do centro do viewport.
2. **Rodapé «Já visitei 1 país» com 0 países visitados:**
   - Em português (CLDR `pt`/`pt_BR`), `0` cai na categoria plural `one`; sem ramo `=0`, `ondeJaEstiveNPaises(0)` devolvia `"1 país"` em vez de `"0 países"`.

## Solução
- `caminho_svg_simples.dart`: adiciona `parsePoligonosSvgSimples`, `pontoDentroDosPoligonos` (ray-casting puro em Dart, idêntico em iOS/Android/Web) e `distanciaAtePoligonos` (distância mínima até as arestas).
- `mapa_mundo_widget.dart`:
  - Move a detecção de toque para `GestureDetector(onTapUp)` **dentro** do `InteractiveViewer` (o Flutter já aplica a transformação inversa exata sobre o `CustomPaint` e cancela em pan/pinch).
  - Faz hit-test poligonal puro por contenção (menor área) com fallback de tolerância de `14 px` na tela (`14 / (escalaCaixa * escalaAtual)` em SVG) para países pequenos e ilhas (Portugal, Japão, etc.).
  - Corrige `_aplicarZoom` para ancorar no centro do viewport com clamp de limites.
- `lib/l10n/app_*.arb` + `flutter gen-l10n`: adiciona `=0{0 países}` / `=0{0 countries}` em `ondeJaEstiveNPaises`.

## Validação
- 34/34 testes em `test/ui/features/onde_ja_estive/` passando (incluindo `BRA`, `USA`, `AUS`, `CHN`, `JPN`, `PRT`, toque próximo a Portugal e `ondeJaEstiveNPaises(0) == '0 países'`).

