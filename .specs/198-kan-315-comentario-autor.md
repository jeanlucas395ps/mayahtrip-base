# 198 — Só o autor edita o próprio comentário (KAN-315)

Status: implementada · Origem: KAN-315 (QA 10960/10967)

## Problema
- API: PATCH /v1/comments/:id de um terceiro devolvia 200 [] (o TypeORM devolve UPDATE ... RETURNING como [linhas, total], que nunca vem vazio).
- App: o próprio comentário mostrava «Responder/Denunciar» sem «Editar/Apagar», porque o «é meu?» era decidido só na carga da lista, às vezes antes do perfil da sessão.

## Comportamento
- PATCH só para o autor. Terceiro e dono do post recebem 403; comentário inexistente, 404.
- DELETE continua: autor ou dono do post (AC-D1).
- Na folha, comentário da sessão (username ou authorId) mostra Editar e Apagar e não mostra Denunciar; os de outros mostram Denunciar.

## Critérios
- AC-O1, AC-O4 da KAN-315.

## Testes
- api: comunidade-pg.repositorio.comentario-editar.spec.ts
- app: repositories_api_test.dart «KAN-315: perfil carregado depois da lista…»

## Fora de escopo
- Edição pelo dono do post (só apagar).
