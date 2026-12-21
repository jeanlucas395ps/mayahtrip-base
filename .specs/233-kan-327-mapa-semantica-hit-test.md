# Spec: KAN-327 — Mapa «Onde já estive» sem SemanticsAction.tap interceptando toque no Web

- **Tarefa Jira:** KAN-327 (2ª reprovação QA, comentário `11245`, épico `KAN-305`)
- **Repositório afetado:** `mayahtrip-app` (PR #175, commit `4607a57` na `stage`)
- **Base da branch:** `origin/stage` (depende da implementação anterior da KAN-327 já na `stage`)

## Problema observado (AC-O1 FAIL)
No mapa «Onde já estive» em HML local Web (`390×844`, zoom inicial `1×`, retângulo `x=20..370, y=195..370`), tocar em 4 países distintos — Brasil `(146, 300)`, EUA `(108, 245)`, Portugal `(188, 242)` e Japão `(316, 246)`, fechando o sheet entre cada toque — abria **«Gana / África»** em todos os 4 casos.

## Causa raiz
Em `lib/ui/features/onde_ja_estive/views/mapa_mundo_widget.dart`, o `GestureDetector(onTapUp: ...)` dentro do `InteractiveViewer` usava `excludeFromSemantics: false` (padrão do Flutter).

Quando a árvore semântica do Flutter Web está ativa (acessibilidade, leitor de tela ou automação Web), o engine renderiza um elemento DOM `<flt-semantics>` com `SemanticsAction.tap` cobrindo todo o retângulo do mapa (`350×175`). Qualquer clique sobre o mapa dispara `SemanticsAction.tap` → `_DefaultSemanticsGestureDelegate._getTapHandler` → `TapUpDetails` sintético com `localPosition = renderObject.size.center` (`(175, 87.5)` → SVG `(500, 250)`), que cai exatamente dentro do polígono de **Gana (`GHA`)**.

## Solução aplicada
1. **`MapaMundoWidget` (`mapa_mundo_widget.dart`):**
   - Adicionado `excludeFromSemantics: true` no `GestureDetector` interno ao `InteractiveViewer`, impedindo o registro de `SemanticsAction.tap` sobre o canvas do mapa (os botões `Aproximar`, `Afastar` e `Centralizar` permanecem acessíveis fora do `InteractiveViewer`, e o botão `+` «Marcar país» no topo mantém o fluxo acessível completo por lista/busca).
   - Extraído `_reconstruirGeometrias()` com chamada em `didUpdateWidget` caso `widget.paises` mude.
   - Atualizado `_MapaPintor.shouldRepaint` para considerar também `escala` e `paises`.
2. **Testes TDD (`mapa_mundo_widget_test.dart` e `onde_ja_estive_view_test.dart`):**
   - Verifica com `tester.ensureSemantics()` que o `GestureDetector` do mapa não expõe `SemanticsAction.tap`, enquanto os botões `Aproximar`, `Afastar` e `Centralizar` mantêm `SemanticsAction.tap`.
   - Valida AC-O1 em viewport `390×844` (zoom `1×` e zoom `2.25×` + pan) tocando em Brasil (`BRA`), Estados Unidos (`USA`), Portugal (`PRT`) e Japão (`JPN`), fechando o sheet entre toques, garantindo que cada toque abre o país correspondente e nunca Gana (`GHA`).

## Critérios de aceitação cobertos
- **AC-O1:** tocar em Brasil, EUA, Portugal e Japão no mapa (zoom `1×` em `390×844` e com zoom/pan) abre o sheet do país tocado em cada caso.
- **AC-O2, AC-O3, AC-O5:** preservados sem regressão (37/37 testes verdes em `test/ui/features/onde_ja_estive/`).
