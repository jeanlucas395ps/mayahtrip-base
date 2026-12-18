# 213 — KAN-280: Estabilidade de cache e exibição de avatar e capa do perfil

- **Jira:** KAN-280 (épico KAN-151)
- **Repos:** `mayahtrip-app`, `mayahtrip-backend`

## Problema
- A foto de perfil aparecia como ícone genérico (SVG) na Home e no Perfil após login/renovação de token, porque `FotoUsuario` só lia `sessao.accessToken()` no `initState()` e não relia o token ao atualizar ou falhar.
- A capa e o avatar ficavam lentos e piscavam a cada abertura de tela porque `PerfilRepositoryApi._aplicarPerfil()` gerava um novo `?t=<timestamp>` a cada `sincronizar()`, invalidando o cache HTTP/Flutter, e `PerfilView` não recarregava o token da capa ao ativar a aba no `IndexedStack`.
- Os endpoints de imagem de avatar e capa na API v2 não enviavam `Cache-Control`.

## Solução
1. **`mayahtrip-app`**
   - `PerfilRepositoryApi`: mantém `_versaoAvatar` e `_versaoCapa` estáveis na sessão entre chamadas de `sincronizar()`, alterando o timestamp apenas após upload (`enviarAvatar`, `enviarCapa`, `escolherCapaPadrao`) ou limpeza de sessão; limpa `_fotoAsset` quando `temAvatar == false`.
   - `FotoUsuario`: re-lê `sessao.accessToken()` em `didUpdateWidget` quando `fotoAsset`/`sessao` mudam ou o token está vazio; adiciona `loadingBuilder` com placeholder e retry único com token renovado no `errorBuilder`.
   - `PerfilView`: chama `_carregarTokenCapa()` quando a aba Perfil passa a ativa no `IndexedStack`.
2. **`mayahtrip-backend`**
   - `PerfilController` / `PerfisPublicosController`: adiciona `Cache-Control: private, max-age=300` em `/me/profile/avatar`, `/me/profile/cover`, `/profiles/:username/avatar` e `/profiles/:username/cover`, e `Cache-Control: public, max-age=3600` em `/profiles/covers/defaults/:id`.

## Validação
- `perfil.controller.spec.ts`: 32/32 testes passando (incluindo verificação de `Cache-Control`).
- `kan_280_foto_capa_perfil_test.dart`, `perfil_view_test.dart`, `inicio_perfil_wiring_test.dart`: 10/10 testes passando.

