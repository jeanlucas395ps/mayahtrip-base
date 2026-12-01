# Chave Firebase fora do exemplo de ambiente

- Slug: `fcm-placeholder`
- Status: `em execução`
- Data: 2026-12-01
- Última atualização: 2026-12-01
- Responsável: agente
- Repositório: `mayahtrip-backend`
- Docs relacionados: `mayahtrip-base/.docs/ARCHITECTURE.md`, Jira KAN-84
- Specs relacionadas: nenhuma
- ADRs relacionados: nenhum

## 1. Contexto

O `.env.example` público do backend trazia um bloco PEM em `FCM_PRIVATE_KEY`, junto do e-mail da conta de serviço e da chave VAPID. O ficheiro é versionado de propósito. Fato: a linha continha `BEGIN PRIVATE KEY`. Premissa: a revogação dessa chave na consola IAM da Google fica com quem tem acesso ao projeto; este ambiente não tem `gcloud`.

## 2. Necessidade de negócio

Uma credencial de push no repositório público permite enviar notificações em nome da MayahTrip. O exemplo de ambiente tem de voltar a ser só um modelo.

## 3. Objetivo e resultado observável

Quem clona o repositório vê placeholders em `FCM_*`. O teste da API falha se um PEM voltar ao exemplo. O scan de segredos do conteúdo atual também falha nesse caso.

## 4. Usuários e permissões

| Persona/papel | O que pode fazer | Restrições |
| ------------- | ---------------- | ---------- |
| Operador | Guarda a chave real só no secret do ambiente | Não cola a chave no exemplo |
| Visitante do repositório | Lê o exemplo | Não obtém PEM |

## 5. Escopo

### 5.1 Dentro do escopo

- Trocar `FCM_PROJECT_ID`, `FCM_CLIENT_EMAIL`, `FCM_PRIVATE_KEY` e `FCM_WEB_PUSH_VAPID_KEY` do `.env.example` por placeholders.
- Teste que recusa PEM no exemplo.
- Job de CI com gitleaks sobre a árvore atual (`--no-git`), não sobre o histórico.

### 5.2 Fora de escopo

- Reescrever o histórico git (o pedido marca isso como desejável, e force push está proibido).
- Apagar a chave na consola Google. Sem acesso GCP nesta máquina. Pergunta não bloqueante para o dono do projeto.
- Senha do Redis no script de deploy (KAN-93).

## 6. Comportamento esperado

O exemplo não contém `BEGIN PRIVATE KEY` nem `BEGIN RSA PRIVATE KEY`. `FCM_PRIVATE_KEY` fica com o texto de placeholder. O processo de deploy continua a ler `FCM_PRIVATE_KEY` do secret, não do exemplo.

## 7. Critérios de aceite

- [ ] **AC-1** — Dado o `.env.example` em HEAD, quando se procura `BEGIN PRIVATE KEY`, então não há ocorrência; verificado por teste Vitest e por `grep`.
- [ ] **AC-2** — Dado o workflow de segredos, quando o CI corre gitleaks com `--no-git` e `--redact`, então o comando termina 0 na árvore sem PEM; verificado pelo job.
- [ ] **AC-3** — Dado o histórico antigo, quando se revê o escopo, então o histórico não é reescrito; verificado pela ausência de force push.

## 8. Premissas e decisões

| ID  | Tipo     | Descrição | Dono | Validação |
| --- | -------- | --------- | ---- | --------- |
| P-1 | premissa | A chave de produção já está no secret `FCM_PRIVATE_KEY` do environment `hml`. O exemplo não é a fonte do deploy. | engenharia | workflow `deploy-hml.yml` |
| D-1 | decisão  | Gitleaks olha a árvore atual. O histórico permanece até uma decisão explícita de reescrita. | engenharia | este ficheiro |
| P-2 | premissa | Apagar a chave na Google Cloud continua por fazer até haver acesso à consola. | dono do produto | lista de chaves da conta de serviço |

## 9. Impactos

| Área                   | Impacto |
| ---------------------- | ------- |
| Arquitetura/contratos  | Nenhum contrato HTTP. |
| Dados                  | Nenhum. |
| UI/UX e acessibilidade | Não se aplica. |
| Segurança              | O exemplo deixa de publicar a chave. A chave antiga no histórico e na consola Google continua até revogação. |
| Observabilidade        | Não se aplica. |

## 10. Plano de testes

- Widget/unitário: `env-example.spec.ts`
- Integração: não se aplica
- Manual no frame 390×844: não se aplica
- Casos de borda: linha PEM com aspas e `\n` escapado

## 11. Riscos e rollback

| Risco | Probabilidade | Impacto | Mitigação |
| ----- | ------------- | ------- | --------- |
| Alguém copia o exemplo vazio e o push local fica sem FCM | baixa | push não sai | o secret do ambiente não muda |

- Rollback: reverter o commit. Não repor o PEM.
- Critério para abortar: se o teste exigir imprimir a chave.

## 12. Perguntas em aberto

| Pergunta | Bloqueante? | Dono | Prazo |
| -------- | ----------- | ---- | ----- |
| A chave exposta já foi apagada na consola IAM? | não | dono do produto | quando houver acesso GCP |

## 13. Resultado

O exemplo público não contém chave privada Firebase, e o CI recusa se ela voltar.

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
