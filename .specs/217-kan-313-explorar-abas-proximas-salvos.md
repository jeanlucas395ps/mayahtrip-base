# 217 — KAN-313: Abas «Próximas viagens» e «Salvos» do Explorar sem vazamento de posts e sempre consultando a API

- **Jira:** KAN-313 (épico KAN-303, retorno `qa-reprovado`)
- **Repo:** `mayahtrip-app` (branch aberta a partir de `origin/stage`)
- **Backend verificado:** `comunidade-pg.repositorio.ts` (`feed`) já filtra estritamente `aba=proximas-viagens` pelas viagens ativas/futuras do usuário (`trip_participants.user_id = $1`) e `aba=salvos` por `community.saved_posts`.

## Problema (QA 13/12 — comentário 10964)
1. **AC-O2 (Próximas viagens mostrava post de Seguindo mesmo sem viagens):** `ExplorarRepositoryApi._executarCarregar` não limpava `_postsApi` nem atualizava `_abaAtual` ao trocar de aba, deixando o post da aba anterior visível e vulnerável a respostas atrasadas.
2. **AC-O3 (tocar em Salvos não disparava requisição):** `ExplorarView._aoMudarEstado` bloqueava `_carregarFeed(repo)` com `&& !repo.carregando`; ao trocar para `Salvos` enquanto outra aba estava carregando, nenhuma requisição `GET /feed?aba=salvos` era disparada.

## Solução
- `ExplorarRepositoryApi`: adiciona controle de geração (`_geracaoCarregar`); ao trocar de aba (`page <= 1 && aba != _abaAtual`), atualiza `_abaAtual` e limpa `_postsApi` imediatamente; descarta qualquer resposta atrasada cuja geração já ficou obsoleta.
- `ExplorarView`: remove o bloqueio `!repo.carregando` na troca de aba em `_aoMudarEstado()`, garantindo que tocar em `Próximas viagens` ou `Salvos` sempre dispare `GET /v1/feed?aba=...`.

## Validação
- 53/53 testes em `test/ui/features/explorar/` e `explorar_repository_api_test.dart` passando (incluindo novo `kan_313_abas_api_test.dart`).

