# 227 — KAN-406: Permitir apagar post do próprio autor no feed

- **Task Jira:** KAN-406 (épico KAN-404; relacionadas: KAN-324, KAN-315)
- **Repos:** `mayahtrip-backend` (`api-v2`), `mayahtrip-app` (`app-v2`)
- **Data:** 21/12/2026

## Problema
O endpoint `DELETE /v1/posts/:id` já existia na `api-v2`, mas não limpava `community.post_likes` nem `community.saved_posts` na transação de exclusão, e no app Flutter o usuário não tinha menu de ações nem opção «Apagar post» no feed (`ExplorarView`) nem na tela de detalhe/posts do perfil (`PostsDoPerfilView`).

## Mudanças implementadas

### `mayahtrip-backend`
- `ComunidadePgRepositorio.apagar`: dentro da transação de soft-delete (`community.posts`, `community.place_reviews`, `community.comments`), adiciona limpeza de `community.post_likes` e `community.saved_posts` (`DELETE WHERE post_id = $1`), garantindo ausência de órfãos.
- Testes em `kan-406-apagar-post.spec.ts`: cobertura de 401 (sem autenticação), 403 Forbidden (não-autor / anti-IDOR), 404 Not Found (post inexistente ou já apagado), 204 No Content (autor) e verificação das queries da transação.

### `mayahtrip-app`
- `ExplorarRepository` / `ExplorarRepositoryApi`: adiciona `removerPost(postId)` e `apagarPostNaApi(postId)` (chama `DELETE /v1/posts/:id` e só remove do estado local em caso de sucesso; se falhar, mantém o post intacto).
- `PublicacoesRepository`: adiciona `removerPorApiId(apiId)` para atualizar imediatamente a aba de Publicações e o contador do Perfil quando um post é apagado no feed.
- `ExplorarViewModel`: adiciona `apagarPost(post)` protegido por `_umaVez` (evita duplo clique) e ajusta `_indiceAtivo` ao remover post.
- `ExplorarView`: exibe botão de opções (`...`) exclusivamente para o próprio autor (`post.autorId == idContaAtual`), oculta «Seguir» no próprio post, abre bottom sheet com «Apagar post» destrutivo (`#D2462A`), pede confirmação («Apagar post?» com «Cancelar» e «Apagar»), remove imediatamente do feed e do perfil (`onPostApagado` conectado em `InicioView`), exibe toast «Post apagado» ou mensagem de erro clara em caso de falha.
- `PostsDoPerfilView` + `PerfilPublicoView`: quando for o próprio autor, menu `...` exibe «Apagar post» (em vez de «Denunciar»), confirma, apaga na API, remove da lista local e do feed, atualiza a grade do perfil e faz `pop` automático quando não restam posts na tela.
- Testes em `test/ui/features/explorar/kan_406_apagar_post_feed_test.dart`: cobre AC-O1, AC-O2, AC-O3, AC-O4, AC-D1 e sincronização do `PublicacoesRepository`.
