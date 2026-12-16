# KAN-72: Endpoint público de health (liveness/readiness) na api-v2

**Status:** implementada (stage) · **Task:** KAN-72 · **Repo:** mayahtrip-backend · **Última atualização:** 05/12/2026

## Contexto
A api-v2 não tinha sonda pública: /health, /healthz e /api davam 404. O diagnóstico rico existe em `GET /v1/admin/platform/health`, protegido por AdminGuard, e não serve para probe anónimo. Escopo só V2 (DECISOES-JEAN, «Legado fora do escopo»).

## Regras
- `HealthController` em `src/common/health/`, `VERSION_NEUTRAL` (como /metrics), `@SkipThrottle()`, registrado no `AppModule` via `HealthModule`.
- `GET /health` (liveness): 200 `{"status":"ok"}` e `Cache-Control: no-store`. Não toca em dependências.
- `GET /health/ready` (readiness): `SELECT 1` no Postgres com limite de 1500 ms.
  - Banco ok: 200 `{"status":"ready"}`.
  - Erro ou timeout: 503 `{"status":"unavailable"}`.
  - Sempre `no-store`.
- As respostas não trazem versão, host, IP nem detalhe de dependência.
- Redis e Kafka ficam fora da readiness por enquanto: o Kafka é opcional por ambiente e daria falso 503. O detalhe deles continua no health de admin.
- O endpoint de admin não muda (AC-D1).

## Critérios de aceite
- AC-O1: GET /health → 200 JSON mínimo, no-store.
- AC-O2: banco fora → /health/ready 503 e /health 200.
- AC-O3: fora do rate limit (10 chamadas seguidas sem 429).

## Testes
`src/common/health/health.controller.spec.ts` (5, via montarApp/supertest).

## Deploy
Se o proxy da api-v2 só encaminhar `/v1`, é preciso liberar `/health` e `/health/ready`.
