# 218 — KAN-314: Estado `following` do autor no feed Explorar

- **Jira:** KAN-314 (épico KAN-303, retorno `qa-reprovado`)
- **Repos:** `mayahtrip-backend`, `mayahtrip-app`

## Problema (QA 13/12 — comentário 10965)
- **AC-O3 FAIL:** quando a conta B (que já segue A na API) entra em nova sessão e abre Explorar (`Seguindo`, `Para você`, `Próximas viagens`), os posts de A continuavam exibindo o botão «Seguir», porque `GET /v1/feed` devolvia apenas `liked` e `saved` (sem `following`) e `ExplorarRepositoryApi` iniciava com `_seguindo = {}` sem hidratar a relação de follow do servidor.

## Solução
1. **`mayahtrip-backend`**
   - `PublicacaoLida` (`comunidade.port.ts`): adiciona `following?: boolean`.
   - `comunidade-pg.repositorio.ts`: `listar()` inclui `EXISTS (SELECT 1 FROM community.user_follows segue WHERE segue.follower_user_id = $1 AND segue.followed_user_id = p.user_id) AS following` (cobrindo `para-voce`, `seguindo`, `proximas-viagens`, `salvos`, `meusPosts` e `mencoes`); `listarPublico()` retorna `false AS following`; `montarPublicacoes()` mapeia `following: Boolean(linha.following)`.
2. **`mayahtrip-app`**
   - `PublicacaoApi` (`comunidade_api.dart`): adiciona campo `following` lido de `json['following']` (ou `json['authorFollowing']`).
   - `ExplorarRepositoryApi._executarCarregar`: hidrata `seguir(p.username)` quando `p.following == true`, ocultando o botão «Seguir» nos posts de autores já seguidos em todas as abas.

## Validação
- Backend: 135/135 testes em `src/modules/comunidade/` passando.
- App: 9/9 testes passando (`kan_314_estado_seguir_feed_test.dart`, `kan_313_abas_api_test.dart`, `explorar_repository_api_test.dart`).

