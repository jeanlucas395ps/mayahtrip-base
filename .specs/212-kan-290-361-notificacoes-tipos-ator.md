# Spec 212 — KAN-290 / KAN-361: Tipos de notificação com ator (comentário, curtida, aceite) e fechamento dos testes da KAN-361

## Contexto
- **KAN-290 (comentário Jira 11164):** convite (`trip.invite`) e gasto (`expense.shared`) passaram, mas `comment.created` (e `post.liked`, `trip.invite.accepted`) apareciam no app como «Bem-vindo ao MayahTrip!» com avatar da Maya. O `default` de `_deApi` em `notificacoes_repository.dart` caía em `NotificacaoBoasVindas`, e o payload de `comment.created` só enviava `postId`, sem `username` nem `avatarUrl`.
- **KAN-361:** o PR #150 já havia sido mergeado na `stage`, faltando corrigir os testes de widget (`notificacoes_view_test.dart` e `kan_290_361_notificacoes_view_test.dart`) e fechar a movimentação no Jira.

## Alterações — Backend (`mayahtrip-backend`)
- `src/modules/comunidade/application/comunidade.use-case.ts`: envia `actorUserId` e `nome` no payload de `post.liked`, `comment.created` e `comment.reply`.
- `src/modules/notificacao/application/notificacao.use-case.ts`:
  - `publicarConviteAceito` inclui `actorUserId`, `nome` e `viagem` no payload de `trip.invite.accepted`.
  - `enriquecerPayloadComAtor` (em `publicar`) e `enriquecerListaComAtores` (em `listar`, retrocompatível com registros já salvos com `inviteeUserId`/`actorUserId`) resolvem `username` em `identity.user_profiles` e preenchem `username` e `avatarUrl` (`/v1/profiles/<username>/avatar`).
- Testes em `notificacao.use-case.spec.ts` e `comunidade.use-case.spec.ts` (8 arquivos, 98/98 passando).

## Alterações — App (`mayahtrip-app`)
- `lib/data/models/notificacao.dart`: novo tipo `NotificacaoAtividade`.
- `lib/data/repositories/notificacoes_repository.dart`: `_deApi` mapeia `comment.created`, `comment.reply`, `post.mention`, `post.liked`, `trip.invite.accepted`, `trip.invite.declined` e `default` para `NotificacaoAtividade` (somente `welcome` gera `NotificacaoBoasVindas`).
- `lib/ui/features/notificacoes/views/notificacoes_view.dart`: novo widget `_CartaoAtividade` exibindo título/mensagem reais e `_AvatarUsuario` (foto do autor via `/profiles/<username>/avatar`).
- `lib/l10n/app_{pt_BR,pt,en,es}.arb` + `flutter gen-l10n`: títulos fallback localizados nos 3 idiomas.
- Testes em `kan_290_361_notificacoes_view_test.dart` e `notificacoes_view_test.dart` (39/39 passando).

