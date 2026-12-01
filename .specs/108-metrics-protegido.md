# Métricas fora do acesso anónimo

- Slug: `metrics-protegido`
- Status: `em execução`
- Data: 2026-12-01
- Última atualização: 2026-12-01
- Responsável: agente
- Repositório: `mayahtrip-backend`
- Docs relacionados: `mayahtrip-base/.docs/OBSERVABILITY.md`, Jira KAN-66
- Specs relacionadas: nenhuma
- ADRs relacionados: `mayahtrip-base/adrs/0002-prod-ready-decisoes-engenharia.md`

## 1. Contexto

`GET /metrics` na API pública devolve o texto Prometheus sem autenticação. Isso mostra rotas, erros e latência a qualquer cliente.

## 2. Necessidade de negócio

O scrape do Prometheus na própria máquina tem de continuar. A internet não deve ler esse mapa.

## 3. Objetivo e resultado observável

Um cliente que não está em loopback e não manda o Bearer recebe 404, sem corpo Prometheus. `127.0.0.1` recebe 200.

## 4. Usuários e permissões

| Persona/papel | O que pode fazer | Restrições |
| ------------- | ---------------- | ---------- |
| Prometheus local | Lê `/metrics` | Só em loopback |
| Cliente na internet | Não lê o texto | 404 sem Bearer válido |

## 5. Escopo

### 5.1 Dentro do escopo

- Fechar `/metrics` fora do loopback.
- Bearer `METRICS_TOKEN` para um scrape remoto.
- `trust proxy` só em loopback, para o IP atrás do Apache ser o do cliente.
- `/metrics` não consome o limite global de taxa.

### 5.2 Fora de escopo

- Limites de login (KAN-94).
- Fechar a porta 3000 no firewall (KAN-91).
- Métricas de processo Node (KAN-71).

## 6. Comportamento esperado

Em production, sem token e sem IP de loopback, a resposta é 404. Com `Authorization: Bearer` igual a `METRICS_TOKEN`, 200 e o texto Prometheus. Em development e test, sem token, continua aberto para o teste local. O pedido que entra pelo Apache não é tratado como loopback.

## 7. Critérios de aceite

- [ ] **AC-1** — Dado production e um IP público sem Bearer, quando se avalia o acesso, então fica fechado; verificado por Vitest.
- [ ] **AC-2** — Dado o IP `127.0.0.1`, quando se avalia o acesso em production, então fica aberto; verificado por Vitest.
- [ ] **AC-3** — Dado o Bearer certo, quando o IP é público, então fica aberto; verificado por Vitest.
- [ ] **AC-4** — Dado o deploy, quando o servidor pede `http://127.0.0.1/metrics` e a URL pública, então o local é 200 e o público não é 200; verificado pelo log do deploy.

## 8. Premissas e decisões

| ID  | Tipo     | Descrição | Dono | Validação |
| --- | -------- | --------- | ---- | --------- |
| D-1 | decisão  | Loopback passa sem token. O proxy confiável é só loopback. | engenharia | `main.ts` |
| P-1 | premissa | O Prometheus da VPS fala com a API em 127.0.0.1. | engenharia | log `local_metrics` |

## 9. Impactos

| Área                   | Impacto |
| ---------------------- | ------- |
| Arquitetura/contratos  | `/metrics` deixa de ser público. |
| Dados                  | Nenhum. |
| UI/UX e acessibilidade | Não se aplica. |
| Segurança              | O mapa de rotas sai da internet. |
| Observabilidade        | O scrape local mantém-se. |

## 10. Plano de testes

- Widget/unitário: `metrics-acesso.spec.ts` e `logging.spec.ts`
- Integração: não se aplica
- Manual no frame 390×844: não se aplica
- Casos de borda: Bearer com tamanho diferente não abre

## 11. Riscos e rollback

| Risco | Probabilidade | Impacto | Mitigação |
| ----- | ------------- | ------- | --------- |
| O Prometheus raspa a URL pública e não o loopback | média | o painel de métricas fica vazio | apontar o scrape para 127.0.0.1 ou usar `METRICS_TOKEN` |

- Rollback: reverter o commit.
- Critério para abortar: se o log `local_metrics` não for 200.

## 12. Perguntas em aberto

| Pergunta | Bloqueante? | Dono | Prazo |
| -------- | ----------- | ---- | ----- |
| O Prometheus raspa localhost ou a URL pública? | não | engenharia | no log do deploy |

## 13. Resultado

A internet deixa de ler `/metrics` e o scrape em loopback continua.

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
