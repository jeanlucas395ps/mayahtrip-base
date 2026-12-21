# Spec 236 — KAN-315: Autoria de comentário pós-reload sem abrir Perfil antes

- **Jira:** KAN-315 (2ª reprovação QA, comentário 11255, épico KAN-303)
- **Repo afetado:** `mayahtrip-app`
- **PR:** https://github.com/jeanlucas395ps/mayahtrip-app/pull/178 (squash commit `0b1b890` na `stage`)

## Problema
Logado como `qa2`, após reload indo direto para Explorar → Comentários sem abrir a aba Perfil antes, comentários e respostas próprios apareciam sem `(você)`, sem botão `Editar` e exibiam apenas o menu `⋮` com `Denunciar`.

## Causa raiz
1. `ComentariosRepositoryApi._ehMeu` dependia exclusivamente de `usuarioAtual` e `idContaAtual` fornecidos por `PerfilRepositoryApi`, que permanecem vazios até `/v1/me/profile` e `/v1/me/preferences` terminarem; além disso, `PerfilRepositoryApi._executarSincronizar()` só chamava `notifyListeners()` após `lerPreferencias()`.
2. `_LinhaComentario` em `comentarios_curtidas_sheet.dart` usava `comentario.ehVoce` (congelado no mapeamento inicial) em vez de `viewModel.repository.ehMeu(c)`.

## Solução
1. Adicionado `subjectDoJwt(String jwt)` em `lib/data/api/jwt_expiracao.dart` para extrair `sub` (`userId`) do JWT de acesso.
2. `ComentariosRepositoryApi` hidrata `_userIdSessao` via `sessao.accessToken()` no construtor e antes de mapear comentários/curtidas, comparando `authorId == _userIdSessao` em `_ehMeu`.
3. `PerfilRepositoryApi._executarSincronizar()` chama `notifyListeners()` imediatamente após `_aplicarPerfil(perfil)`, antes de `lerPreferencias()`.
4. `_LinhaComentario` recebe `ehVoce: viewModel.repository.ehMeu(c)` (e `r` para respostas), aplicando-o ao rótulo `(você)`, letra do avatar e toque no autor.

## Testes
- `test/ui/features/comentarios_curtidas/kan_315_autoria_comentario_pos_reload_test.dart` (3 novos testes cobrindo `subjectDoJwt`, notificação antecipada de `PerfilRepositoryApi` e AC-O1 pós-reload com `PerfilRepository` vazio).
- 34/34 testes passando na suíte de comentários e perfil; `flutter analyze` sem novos avisos.
