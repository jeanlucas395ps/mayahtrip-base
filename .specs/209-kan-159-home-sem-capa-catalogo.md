# Spec 209 — KAN-159: Home «Em alta na semana» sem requisição de capa do catálogo

## Contexto
No reteste da reaplicação (comentário Jira 11156), ao abrir a Home com posts sem mídia em «Em alta na semana», o app disparava `GET /v1/catalog/places/{id}/cover` (200 e 404).

## Causa raiz
1. `InicioView` monta `ExplorarView(ativa: false)` dentro de `IndexedStack` no arranque da Home. `ExplorarView.initState` disparava `_carregarFeed(repo)` mesmo com `ativa == false`, baixando os mesmos posts sem mídia (com `capaDoGoogle: true`) e montando `CarrosselMidiaPost` com `Image.network('.../catalog/places/:id/cover')` enquanto escondido atrás da Home.
2. Em `LugaresRepositoryApi.sincronizarEmAltaDoFeed`, `ItemEmAlta` ainda recebia `capaDoGoogle: true` quando o post não tinha mídia, levando `inicio_content.dart` a entrar no ramo `CarrosselMidiaPost`.

## Alterações
- `lib/ui/features/explorar/views/explorar_view.dart`: adiar `_carregarFeed(repo)` até `widget.ativa == true` (no `initState` ou no `didUpdateWidget`) e só iniciar `_progresso` / `_agendarViewDoActivo` quando `widget.ativa`.
- `lib/data/repositories/lugares_repository_api.dart`: definir `capaDoGoogle: false` em `ItemEmAlta`.
- `lib/ui/features/inicio/views/inicio_content.dart`: usar `CarrosselMidiaPost` apenas quando `widget.item.midias.isNotEmpty`; sem mídia, exibir `FundoEsqueleto()`.
- `test/ui/features/inicio/kan_159_em_alta_feed_test.dart`: testes de widget garantindo que nenhum `Image.network` de `/catalog/places/.../cover` é montado na Home (nem em «Em alta», nem no `ExplorarView` escondido com `ativa: false`).

## Critérios de aceite
- AC-O3: ao abrir a Home com posts sem mídia em «Em alta na semana», a Home não dispara nenhum `GET /v1/catalog/places/:id/cover` e exibe placeholder nos cartões sem mídia.

