# 199 — GET /me/mentions sem 500 (KAN-324)

Status: implementada · Origem: KAN-324 (QA 10961, AC-O4)

## Problema
GET /v1/me/mentions devolvia 500 (TypeError «object is not iterable»). O repositório da comunidade tinha dois métodos chamados mencoes. O privado, que valida os mentionIds de um post novo, sobrescrevia o público, que lista as menções.

## Comportamento
- GET /v1/me/mentions lista os posts em que o leitor foi marcado, respeitando bloqueio e perfil privado (como já especificado na KAN-324).
- A validação de mentionIds ao publicar continua igual (agora em validarMencoes).

## Testes
- comunidade-pg.repositorio.mencoes.spec.ts

## Fora de escopo
- Abas Publicações e Mídia (já passaram na API).
