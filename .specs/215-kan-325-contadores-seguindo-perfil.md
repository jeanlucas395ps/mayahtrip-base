# 215 — KAN-325: Atualização imediata de contadores e Jornada no Perfil

- **Jira:** KAN-325 (épico KAN-305, retorno `qa-reprovado`)
- **Repo:** `mayahtrip-app` (branch aberta a partir de `origin/stage` por dependência direta em `perfil_repository_api.dart` e `perfil_view.dart` mergeados pela KAN-280 em PR #156)
- **Backend verificado:** `perfil-typeorm.repositorio.ts` (`jornada`) consulta `community.user_follows` (`followed_user_id` / `follower_user_id`) e `travel.trips` diretamente sem cache, e `comunidade-pg.repositorio.ts` (`seguir`) grava na mesma tabela.

## Problema
- Ao seguir ou deixar de seguir alguém, criar/apagar uma viagem ou publicar um post, `PerfilViewModel` apenas chamava `notifyListeners()` sem atualizar nem re-sincronizar `PerfilRepositoryApi`, mantendo os contadores `seguindo`, `viagens` e `posts` no valor anterior.
- Ao seguir e trocar imediatamente para a aba Perfil, `GET /v1/me/profile` podia correr antes do `POST /people/:id/follow` concluir e ler `0`.
- Ao voltar de `SeguidoresView` para `PerfilView`, `didUpdateWidget` não disparava porque `widget.ativa` permanecia `true`, deixando os contadores desatualizados.

## Solução
- `PerfilRepositoryApi`: adiciona `ajustarSeguindo(int delta)` e `atualizarViagensLocal(int total)` para refletir mudanças imediatamente na UI antes da reconciliação com a API.
- `ExplorarRepositoryApi`: expõe `seguirEmVoo` (`Future<void>?`) com a requisição `POST/DELETE /people/:id/follow` em andamento.
- `PerfilViewModel`: ao detectar mudança em `explorarRepository.seguindoCount`, ajusta `_perfilApi` imediatamente, aguarda `seguirEmVoo` (eliminando a corrida com `GET /me/profile`) e dispara `sincronizar(forcar: true)`; ao mudar `viagensRepository.todas().length` ou `publicacoesRepository.naoArquivadas().length`, atualiza localmente e dispara `sincronizar(forcar: true)`.
- `PerfilView`: dispara `perfil.sincronizar(forcar: true)` ao retornar de `SeguidoresView`.

## Validação
- 11/11 testes passando (`kan_325_contadores_perfil_test.dart`, `perfil_view_test.dart`, `kan_280_foto_capa_perfil_test.dart`).

