# 221 — KAN-361 (rodada 2): marcar notificação como lida no onTap do cartão

## Contexto
Na validação QA rodada 2 (comentário 11183), AC-O2 falhou: tocar em itens de `Convite aceito` ou curtida não disparava `POST /v1/notifications/:id/read` e `unreadCount` não diminuía.

## Causa raiz
`_itemDeslizavel` em `notificacoes_view.dart` usava um `Listener(onPointerDown/onPointerUp)` com variável local `Offset? inicio` dentro de `build()`, que se perdia em rebuilds e não cobria interações capturadas diretamente pelo `InkWell` interno de cada cartão.

## Correção
- Substituir o `Listener` frágil por callback `aoMarcarLida` propagado para `_ItemNotificacao` e invocado diretamente no `onTap` / `onPressed` de todos os cartões (`_CartaoAtividade`, `_CartaoGasto`, `_CartaoRoteiro`, `_CartaoConvite`, `_CartaoBoasVindas`).
- Cobrir com teste de widget em `test/ui/features/notificacoes/kan_290_361_notificacoes_view_test.dart` (toque em `trip.invite.accepted` e `post.liked` chamando `POST /:id/read` e reduzindo `naoLidas`).
