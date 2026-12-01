# API pública sem documentação aberta e sem CORS estrela

- Slug: `cors-producao`
- Status: `em execução`
- Data: 2026-12-01
- Última atualização: 2026-12-01
- Responsável: agente
- Repositório: `mayahtrip-backend`
- Docs relacionados: `mayahtrip-base/.docs/ARCHITECTURE.md`, ADR 0003, Jira KAN-90
- Specs relacionadas: `049-swagger-api`
- ADRs relacionados: `mayahtrip-base/adrs/0003-grill-prod-ready-decisoes.md`

## 1. Contexto

O deploy que publica `api-v2.mayahtrip.com` forçava `NODE_ENV=test` e `CORS_ALLOWED_ORIGINS=*`. Com `test`, `/docs`, `/docs-json` e `/readme` ficam públicos. Com `*`, o CORS reflete qualquer origem e ainda manda `Access-Control-Allow-Credentials: true`.

## 2. Necessidade de negócio

O domínio público da API tem de se comportar como produção: contrato fechado e só os sites da MayahTrip a falar com ela a partir do browser.

## 3. Objetivo e resultado observável

Depois do deploy, `NODE_ENV` é `production`, a documentação não monta, e uma origem fora da lista não recebe `Access-Control-Allow-Origin`.

## 4. Usuários e permissões

| Persona/papel | O que pode fazer | Restrições |
| ------------- | ---------------- | ---------- |
| Browser em web, painel admin ou site de planos | Chama a API | Origem na allowlist |
| Outra origem | Não recebe cabeçalho de CORS | Sem credencial refletida |

## 5. Escopo

### 5.1 Dentro do escopo

- Deploy deixa de forçar `test` e `*`.
- Allowlist: `https://web.mayahtrip.com`, `https://admin-painel.mayahtrip.com`, `https://painel.mayahtrip.com`.
- Boot em `production` recusa `*`.

### 5.2 Fora de escopo

- `/metrics` (KAN-66).
- HSTS (KAN-74).
- Separar VPS de HML e de produção.

## 6. Comportamento esperado

Em `production`, `documentacaoPublica` continua falsa, logo `/docs`, `/docs-json` e `/readme` não são montados. `origensCors` devolve a lista explícita. `*` ou `true` lança erro e o processo não sobe. Em development e test, `*` continua a libertar qualquer origem, para o telemóvel e o ambiente local.

## 7. Critérios de aceite

- [ ] **AC-1** — Dado `NODE_ENV=production` e `CORS_ALLOWED_ORIGINS=*`, quando se calcula a origem, então o boot lança erro; verificado por Vitest.
- [ ] **AC-2** — Dado `NODE_ENV=production` e a allowlist dos três hosts, quando se calcula a origem, então a lista tem esses hosts e nada mais; verificado por Vitest.
- [ ] **AC-3** — Dado o script de deploy, quando se procura `NODE_ENV=test` ou `CORS_ALLOWED_ORIGINS=*`, então não há essas atribuições; verificado por leitura do script.
- [ ] **AC-4** — Dado o deploy concluído em `api-v2.mayahtrip.com`, quando um cliente anónimo pede `/docs`, `/docs-json` e `/readme`, então nenhum devolve o contrato; verificado por curl depois do pipeline.

## 8. Premissas e decisões

| ID  | Tipo     | Descrição | Dono | Validação |
| --- | -------- | --------- | ---- | --------- |
| D-1 | decisão  | A allowlist é só os três hosts públicos da V2. App nativo não manda Origin. | engenharia | script de deploy |
| P-1 | premissa | O código já esconde a documentação fora de development e test. | engenharia | `documentacao.spec.ts` |

## 9. Impactos

| Área                   | Impacto |
| ---------------------- | ------- |
| Arquitetura/contratos  | Browser fora da lista deixa de ler respostas com credenciais. |
| Dados                  | Nenhum. |
| UI/UX e acessibilidade | Não se aplica. |
| Segurança              | Fecha o contrato público e o CORS reflexivo. |
| Observabilidade        | Não se aplica. |

## 10. Plano de testes

- Widget/unitário: `preparar-aplicacao.spec.ts` e `documentacao.spec.ts`
- Integração: não se aplica
- Manual no frame 390×844: não se aplica
- Casos de borda: `TRUE` em production também recusa

## 11. Riscos e rollback

| Risco | Probabilidade | Impacto | Mitigação |
| ----- | ------------- | ------- | --------- |
| Um front local contra a API pública perde o CORS | média | só esse browser | usar a API local |

- Rollback: reverter o commit e voltar a fazer deploy.
- Critério para abortar: se o boot em production recusar a allowlist dos três hosts.

## 12. Perguntas em aberto

| Pergunta | Bloqueante? | Dono | Prazo |
| -------- | ----------- | ---- | ----- |
| Incluir mais alguma origem pública? | não | dono do produto | quando souber |

## 13. Resultado

A API pública sobe em production, sem documentação aberta e sem CORS estrela.

## 14. Definition of Ready

- [x] Problema, usuário e valor claros
- [x] Escopo e fora de escopo explícitos
- [x] Critérios de aceite mensuráveis (`AC-*`)
- [x] Premissas com dono e validação
- [x] Impactos mapeados
- [x] Plano de testes definido
- [x] Riscos e rollback definidos
- [x] Sem pergunta bloqueante em aberto
- [ ] Spec revisada com `refine-spec`
- [ ] Aprovada pelo responsável
