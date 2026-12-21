# Spec 232 — KAN-411: Correção do avatar do perfil e cache local persistente

- **Tarefa Jira:** KAN-411 (*Corrigir avatar do perfil que continua exibindo vetor após trocar a foto e implementar cache local*)
- **Contexto relacionado:** KAN-280 (Done), KAN-326 (Done), KAN-284 (Done)
- **Repositórios:** `mayahtrip-backend`, `mayahtrip-app`

## Causas raiz identificadas
1. **Sheet Editar Perfil não reconstruía após troca de foto:** `EditarPerfilViewModel` não escutava `PerfilRepository` e `escolherFoto()` não chamava `notifyListeners()`; ao subir uma nova foto, o avatar no sheet continuava mostrando o vetor antigo.
2. **Bytes locais descartados após upload e dependência de `Image.network` autenticado:** `PerfilRepositoryApi.enviarAvatar` descartava o `Uint8List` selecionado na galeria e trocava a URL para um novo `Image.network` com header `Authorization`. Qualquer atraso de token, falha/CORS ou loading (onde `FotoUsuario.loadingBuilder` retornava `_svg()`) fazia a UI cair para `assets/avatars/avatar.svg`.
3. **Ausência de versão estável de avatar na API e de cache persistente local:** `GET /v1/me/profile` retornava apenas `temAvatar: boolean` e `POST /v1/me/profile/avatar` não retornava versão; o app gerava `?t=DateTime.now()` a cada reinicialização, invalidando o cache e impossibilitando exibição offline.
4. **Widgets de avatar duplicados e dessincronização no Feed:** `PerfilView` (`_FotoPerfil`, `_PreviewFotoPerfilDialog`) e `EditarPerfilSheet` (`_AvatarEdicao`) duplicavam `Image.network` em vez de usar `FotoUsuario`, e os posts do próprio autor no `ExplorarView` não refletiam imediatamente a foto recém-atualizada.

## Solução implementada

### Backend (`mayahtrip-backend`)
- `perfil.use-case.ts`: adiciona `avatarVersao: string | null` (UUID extraído de `avatarStorageKey`) em `PerfilVisivel` e faz `definirAvatar` retornar `{ avatarVersao }`.
- `perfil.controller.ts`: `POST /v1/me/profile/avatar` passa a retornar `{ mensagem, avatarVersao }`; `GET /v1/me/profile` expõe `avatarVersao`.
- `sharp-preparador-de-avatar.ts`: aceita também `image/heic` / `image/heif` convertendo para JPEG 256×256 otimizado.

### App (`mayahtrip-app`)
- **Cache local persistente (`lib/data/services/avatar_cache_service.dart`)**: grava bytes + `contaId` + `versao` em memória e em disco no mobile (`getApplicationSupportDirectory()` via import condicional `avatar_cache_storage_io.dart`), com fallback universal em `SharedPreferences` para Web/testes (`avatar_cache_storage_stub.dart`).
- **`PerfilApiCliente` (`lib/data/api/perfil_api.dart`)**: lê `avatarVersao` no `GET /me/profile` e no `POST /me/profile/avatar`; adiciona `baixarAvatarBytes()` autenticado (com refresh 401).
- **`PerfilRepositoryApi` (`lib/data/repositories/perfil_repository_api.dart`)**:
  - Hidrata o cache local no início de `sincronizar()` (exibição instantânea mesmo offline/modo avião).
  - Usa `?t=<avatarVersao>` estável entre reinicializações (compatível com KAN-280).
  - Em `enviarAvatar`: exibe **preview local imediato** (`fotoBytes = bytes`, `enviandoFoto = true`), persiste a nova versão em disco e evicta a URL antiga do `ImageCache`; em caso de erro HTTP/rede, **restaura o avatar anterior** (nunca corrompe para vetor).
  - Em `esquecerConta`: limpa memória e disco.
- **`FotoUsuario` (`lib/ui/core/widgets/foto_usuario.dart`)**: prioriza `fotoBytes` (`Image.memory` com `gaplessPlayback: true` e overlay de loading quando `carregando`), exibe placeholder neutro durante loading de rede (nunca pisca vetor) e exibe `assets/avatars/avatar.svg` apenas sem foto ou em erro definitivo.
- **Sincronização global nas telas**: `EditarPerfilViewModel`/`EditarPerfilSheet`, `PerfilView` (`_FotoPerfil` e `_PreviewFotoPerfilDialog`), `InicioContent` (Home) e `ExplorarView` (`_AvatarAutor` em posts do próprio autor).

## Testes
- Backend: `npx vitest run src/modules/identidade/` (395/395 passando, incluindo teste de `avatarVersao` único por upload).
- App: `flutter test` em `kan_411_avatar_perfil_cache_local_test.dart`, `kan_280_foto_capa_perfil_test.dart`, `kan_406_apagar_post_feed_test.dart`, `perfil/`, `editar_perfil/` e `inicio/` (84/84 passando).
