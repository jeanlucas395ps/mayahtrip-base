# Spec 239 — KAN-315 (Rodada 4): Edição de comentário sem erro de unmount e diálogo de confirmação ao apagar

- **Tarefa Jira:** KAN-315 (épico KAN-303, 4ª rodada após comentário QA 11269)
- **Repositório afetado:** `mayahtrip-app` (branch `fix/kan-315-edicao-e-confirmacao-excluir`, base `origin/stage`)
- **PR do app:** https://github.com/jeanlucas395ps/mayahtrip-app/pull/181 (commit squash na `stage`: `c31918c`)

## Contexto e Causa Raiz

1. **AC-O2 (tela vermelha ao salvar edição):**
   - `_editar` em `lib/ui/features/comentarios_curtidas/views/comentarios_curtidas_sheet.dart` instanciava um `TextEditingController` local e chamava `campo.dispose()` imediatamente após `await showDialog<bool>(...)`.
   - O `Future` de `showDialog` resolve assim que `Navigator.pop` é chamado, enquanto a `DialogRoute` ainda executa a animação de saída com o `TextField` montado.
   - O uso do controlador já descartado durante a transição/desmontagem lançava `A TextEditingController was used after being disposed`, interrompendo o `unmount()` do `EditableText` antes da remoção dos dependentes de `InheritedElement`, o que disparava `Assertion failed: widgets/framework.dart:6286:12 _dependents.isEmpty is not true`.

2. **AC-O3 (exclusão imediata sem confirmação):**
   - `_excluir` em `comentarios_curtidas_sheet.dart` chamava `_viewModel.excluir(alvo, pai: pai)` (disparando `DELETE /v1/comments/:id`) diretamente ao tocar no ícone de lixeira, sem exibir diálogo de confirmação.

## Solução Implementada

1. **AC-O2:**
   - Criado o `StatefulWidget` privado `_DialogEditarComentario` em `comentarios_curtidas_sheet.dart`.
   - O `TextEditingController` é criado em `initState()` e descartado somente em `dispose()` do próprio estado do diálogo, garantindo que só ocorra após a `DialogRoute` concluir a desmontagem.
   - O diálogo retorna `String?` (`_campo.text.trim()` ao salvar ou `null` ao cancelar).

2. **AC-O3:**
   - `_excluir` passou a exibir um `AlertDialog` de confirmação (`Apagar comentário?` / `Tem certeza de que deseja apagar este comentário?`) com botões `Cancelar` e `Apagar`.
   - Somente quando o usuário confirma (`confirmado == true && mounted`) o `_viewModel.excluir` (e `DELETE /v1/comments/:id`) é acionado, cobrindo tanto comentários quanto respostas próprias.

## Testes

- `test/ui/features/comentarios_curtidas/kan_315_edicao_e_confirmacao_excluir_test.dart` (4 testes de widget cobrindo AC-O2 edição válida sem exceção, AC-O2 edição vazia bloqueada, AC-O3 cancelar/confirmar exclusão de comentário próprio e AC-O3 confirmação em resposta própria).
- `test/ui/features/comentarios_curtidas/comentarios_curtidas_sheet_test.dart` (`AC-4` atualizado para confirmar no diálogo antes de validar remoção e `Desfazer`).
- `flutter analyze` sem alertas nos arquivos alterados.
