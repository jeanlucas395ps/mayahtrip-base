# 203 — Perfil, Explorar, Mapa e Em alta no idioma da UI (KAN-173, reaplicação)

Status: implementada · Origem: KAN-173 (QA 11121)

## Problema
Parte da correção de 05/12 (app #35 83f5f97, #55 66331cb, #65 0d19275, #73 469b571) foi sobrescrita na stage pelo ebb22ce. Em en/es sobravam textos em português no Perfil, no Mapa e no Explorar, e a Home pedia o feed Em alta sem idioma.

## Comportamento
- Perfil: «@usuario · Viajante curioso» pelo ARB (Curious traveler / Viajero curioso); contador «posts» em es = «publicaciones».
- Mapa: «N paradas · 0,0 km» no idioma (KAN-167) e chip «Maps» pelo ARB (Mapas em es).
- Explorar: abas Seguindo/Para você/Próximas viagens/Salvos, estado vazio (título, texto, ação) e faixa de salvos vazia pelo ARB.
- Home: GET /v1/feed?aba=em-alta leva idioma do locale.

## Testes
- test/ui/features/explorar/kan_173_explorar_perfil_mapa_i18n_test.dart (widget, en e es)
- test/ui/features/inicio/kan_159_em_alta_feed_test.dart «KAN-173 retrabalho: … leva o idioma da UI»
- test/ui/features/inicio/kan_173_residuos_i18n_test.dart

## Fora de escopo
- #65 e #73 não foram reaplicados por inteiro: os arquivos foram refatorados na main; só os resíduos apontados pelo QA.
