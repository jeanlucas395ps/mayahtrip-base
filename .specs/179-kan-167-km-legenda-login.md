# KAN-167: km com vírgula no Mapa e legendas do carrossel de login no idioma

**Status:** implementada (stage) · **Task:** KAN-167 · **Repo:** mayahtrip-app · **Última atualização:** 05/12/2026 (retrabalho l10n)

## Contexto
- A etiqueta do Mapa do Roteiro mostrava «0.0 km» em pt-BR.
- As legendas do carrossel de boas-vindas misturavam idiomas: «Paris · Eiffel Tower», «London · Big Ben» etc. ao lado de «Rio de Janeiro · Cristo Redentor».

## Regras
- `formatarKm(km, locale)` → `NumberFormat('#0.0', locale)` + « km» (pt-BR «0,0 km», en «0.0 km»).
- `SlideLogin` ganha `legendaEn`/`legendaEs` e `legendaPara(Locale)`, que cai no português quando falta tradução.
  - pt: Roma · Coliseu, Paris · Torre Eiffel, Rio de Janeiro · Cristo Redentor, Londres · Big Ben, Nova York · Estátua da Liberdade, Sydney · Ópera de Sydney.
  - en e es traduzidos.
- O `SignInView` passa a calcular as legendas pelo locale atual em cada build.
- Não mexe em `lib/l10n`, que está sob lock do Dev1 (KAN-166). As legendas ficam na lista do carrossel, como já previa o comentário do arquivo.

## Critérios de aceite
- AC-O1: Mapa em pt-BR → «0,0 km».
- AC-O2: boas-vindas em pt-BR → todas as legendas em português.

## Testes
`test/ui/features/sign_in/kan_167_km_legendas_test.dart` (km, legendas e plural de paradas).

## Retrabalho 05/12
O lock do Dev1 em `lib/l10n` foi liberado. A etiqueta do Mapa usa a chave `roteiroMapaContagemParadas` (ICU plural) nos 4 ARB (pt, pt-BR, en, es):
- pt/pt-BR/es: «0 paradas», «1 parada», «N paradas»
- en: «0 stops», «1 stop», «N stops»

A linha fica «{contagem} · {km}» (ex.: «1 parada · 0,0 km» em pt-BR, «2 stops · 0.0 km» em en).

As legendas do carrossel de login permanecem em `login_carousel.dart` (`legenda` / `legendaEn` / `legendaEs` + `legendaPara`). Mover para os ARB são 18 strings e não deixa o código mais simples; o comportamento já está coberto pelos testes.
