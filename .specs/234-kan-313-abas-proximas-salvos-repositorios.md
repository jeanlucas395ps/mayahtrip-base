# 234 — KAN-313: Preservar repositórios em InicioView e ressincronizar ExplorarViewModel nas abas Próximas viagens e Salvos

- **Card Jira:** KAN-313 (2ª reprovação QA — comentário 11253)
- **Branch base:** `stage` (dependência de PRs recentes em `stage`)
- **PR App:** https://github.com/jeanlucas395ps/mayahtrip-app/pull/176

## Causa raiz
1. `InicioView` instanciava seus repositórios default (`ExplorarRepositoryApi`, `ViagensRepositoryApi`, etc.) no construtor do `StatefulWidget`, e `SignInView` chamava `construirInicioView(...)` dentro do `PageRouteBuilder.pageBuilder`. Em qualquer rebuild da rota ou do pai, uma nova instância de `ExplorarRepositoryApi` era criada e passada a `ExplorarView`.
2. `ExplorarView.didUpdateWidget` não atualizava `_viewModel` quando `widget.repository` mudava. Ao trocar para «Próximas viagens» ou «Salvos», `_aoMudarEstado()` consultava `GET /v1/feed?aba=proximas-viagens` e `GET /v1/feed?aba=salvos` na instância nova de `widget.repository`, enquanto `_viewModel.postsVisiveis` continuava lendo os posts da instância antiga (mantendo o post de «Para você» na tela).

## Solução
- `mayahtrip-app/lib/ui/features/inicio/views/inicio_view.dart`: move a criação dos repositórios default para `_InicioViewState.initState`, preservando as instâncias ao longo da vida do estado.
- `mayahtrip-app/lib/ui/features/sign_in/views/sign_in_view.dart`: instancia `construirInicioView(...)` fora do `PageRouteBuilder.pageBuilder`.
- `mayahtrip-app/lib/ui/features/explorar/views/explorar_view.dart`: em `didUpdateWidget`, ressincroniza `ExplorarViewModel` preservando a aba ativa caso `widget.repository` mude.
- `mayahtrip-app/test/ui/features/explorar/kan_313_abas_api_test.dart`: teste TDD cobrindo rebuild com nova instância de `ExplorarRepositoryApi` em «Próximas viagens» (empty state) e «Salvos» (apenas posts salvos).

## Critérios cobertos
- **AC-O2:** «Próximas viagens» com `200 []` exibe empty state próprio («Criar viagem») sem vazar posts de outras abas.
- **AC-O3:** «Salvos» com `200 [Post A]` exibe apenas os posts salvos retornados pela API.
