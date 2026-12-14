# 201 — Silenciar não esconde o perfil (KAN-328)

Status: implementada · Origem: KAN-328 (QA 10968, AC-O4)

## Problema
Depois de C silenciar A, GET /v1/people/:idA/posts devolvia 0 posts: o filtro de silêncio, feito para o feed, também valia na grade do perfil.

## Comportamento
- Silenciar esconde os posts do autor no feed e nas listas.
- O perfil do silenciado continua acessível: GET /people/:id/posts devolve os posts dele (se público ou seguido).
- Bloqueio e privacidade continuam valendo no perfil.

## Testes
- comunidade-pg.repositorio.silencio.spec.ts
