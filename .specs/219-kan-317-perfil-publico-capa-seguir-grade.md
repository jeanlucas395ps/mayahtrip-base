# 219 — KAN-317: Perfil público — capa sem 500, sincronização de follow e teste de toque na grade

- **Jira:** KAN-317 (épico KAN-303, retorno `qa-reprovado`)
- **Repos:** `mayahtrip-backend`, `mayahtrip-app` (branches abertas de `origin/stage`)

## Problema (QA 13/12 — comentário 10969)
1. **`GET /profiles/:username/cover → 500` em conta sem capa / objeto ausente no bucket:** `PerfilUseCase.lerCapa` (e `lerAvatar`) não capturava exceções de leitura do storage (ex.: `NoSuchKey`) nem tratava `coverStorageKey` vazio, retornando HTTP 500 em vez de 404.
2. **`AC-O3` (botão «Seguindo» e sessão no Perfil Público):**
   - Ao abrir `PerfilPublicoView` via `SeguidoresView` (`perfil_view.dart`), `sessao` e `idContaAtual` não eram passados, impedindo o carregamento da API.
   - `PerfilPublicoView._aplicarRelacao` só marcava `widget.usuario`, sem normalizar `dados.usuario` (sem `@`); e `PerfilPublicoApi` não lia `capaPadraoId` para usar o asset local do bundle.
3. **Teste pré-existente `KAN-317: toque na grade abre o post` falhando:** `PostsDoPerfilView` renderiza a legenda dentro de `_TextoExpandivel` (`RichText`), exigindo `find.textContaining(..., findRichText: true)`.

## Solução
- **Backend (`mayahtrip-backend`):** `PerfilUseCase.lerCapa` e `lerAvatar` validam chave não vazia e convertem erro de leitura do storage em `PerfilAusenteError` (HTTP 404), nunca 500.
- **App (`mayahtrip-app`):**
  - `PerfilPublicoApi` lê `capaPadraoId`; `PerfilPublicoView` usa `assetDaCapaPadrao(remoto.capaPadraoId)` quando presente e normaliza `_aplicarRelacao` para `widget.usuario` e `dados.usuario`.
  - `PerfilView._abrirSeguidores` passa `sessao` e `idContaAtual` para `PerfilPublicoView`.
  - `perfil_publico_view_test.dart`: corrige o teste «KAN-317: toque na grade abre o post» e adiciona teste cobrindo AC-O3 (perfil seguido na API exibindo «Seguindo» e contador `1` sem disparar `/cover`).

## Validação
- Backend: 384/384 testes em `src/modules/identidade/` passando.
- App: 22/22 testes em `test/ui/features/perfil_publico/` e `perfil_view_test.dart` passando.

