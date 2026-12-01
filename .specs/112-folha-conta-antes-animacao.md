<!--
Template de spec do MayahTrip.

Copie para `mayahtrip-base/.specs/NNN-<slug>.md` (ou use `create-spec`).
As seções obrigatórias não devem ser removidas. Se alguma não se aplicar,
escreva "não se aplica" e o motivo. Critérios de aceite sem verificação
objetiva não são critérios: são desejos.
-->

# Nova viagem (convidado): abrir a folha "Crie sua conta" antes da animação

- Slug: `folha-conta-antes-animacao`
- Status: rascunho
- Data: 2026-12-01
- Última atualização: 2026-12-01
- Responsável: Developer (Mayahtrip)
- Repositório: `mayahtrip-app`
- Docs relacionados: `.docs/BUSINESS/04-modo-convidado.md`, `.docs/BUSINESS/14-nova-viagem.md`
- Specs relacionadas: `.specs/016-nova-viagem.md`, `.specs/078-layout-nova-viagem.md`, `.specs/041-modo-convidado.md`, `.specs/068-layout-modo-convidado.md`, `.specs/109-busca-cidade-passo1.md`
- ADRs relacionados: nenhum

## 1. Contexto

No assistente de nova viagem (passo 4), quando um convidado toca em "Criar viagem", o app hoje exibe a tela cheia de geração "MONTANDO SUA VIAGEM" por ~6 s e só então mostra a folha "Crie sua conta para criar sua viagem". Não há chamadas à API nesse intervalo; a animação é puramente visual. Isso contraria o BUSINESS/04 ("Ações que pedem conta") que manda abrir a folha imediatamente quando a ação exige identificação.

Quem sente: usuários explorando como convidado. Custo: frustração ao ver um "Pronto!" falso, tempo desperdiçado antes do convite e queda na conversão.

## 2. Necessidade de negócio

Alinhar o comportamento ao BUSINESS/04 para reduzir fricção no momento crítico de conversão: o convite para criar conta deve aparecer imediatamente ao tentar "Criar viagem" como convidado, sem mostrar a animação de geração antes da identificação.

## 3. Objetivo e resultado observável

Ao tocar em "Criar viagem" no passo 4 sendo convidado, abrir imediatamente (em < 1 s) a folha "Crie sua conta para criar sua viagem" sobre o passo 4, sem exibir a tela "Montando sua viagem". Para usuários autenticados, nada muda: a animação e a geração seguem como hoje.

## 4. Usuários e permissões

| Persona/papel | O que pode fazer                         | Restrições                                |
| ------------- | ---------------------------------------- | ----------------------------------------- |
| Convidado     | Explorar; iniciar fluxo de "Criar viagem" | Não pode criar viagem sem criar conta     |
| Autenticado   | Criar viagem                              | Sem restrições adicionais nesta feature   |

## 5. Escopo

### 5.1 Dentro do escopo

- Checar sessão no onPressed de "Criar viagem" (passo 4).
- Se convidado, abrir a folha "Crie sua conta para criar sua viagem" imediatamente (em < 1 s) sobre o passo 4.
- Não exibir a tela "Montando sua viagem" para convidados antes da criação de conta.
- Após a criação da conta pela folha, executar automaticamente a ação pendente "Criar viagem" conforme BUSINESS/04 regra 1 (delay de ~350 ms), passando então ao fluxo normal (inclui a animação de geração, quando aplicável).

### 5.2 Fora de escopo

- Conteúdo visual e textos da folha (tratado em `.specs/041-modo-convidado.md` e `.specs/068-layout-modo-convidado.md`).
- Alterações na lógica da geração/roteiro além da ordem de disparo para convidados.
- Métricas/telemetria adicionais (poderão ser definidos em outra spec).
- Alterações em outros pontos que também disparam a folha de conta (seguir, salvar, etc.).

## 6. Comportamento esperado

Fluxo para convidado no passo 4:
1. Tap em "Criar viagem".
2. App detecta sessão convidado imediatamente.
3. Abre a folha "Crie sua conta para criar sua viagem" sobre a UI do passo 4 em menos de 1 segundo.
4. Enquanto a folha estiver aberta, a animação "Montando sua viagem" não é exibida.
5. Usuário cria conta pela folha. Ao sucesso:
   - Mostrar o aviso "Conta criada. Bem-vindo, {nome}!" e, após ~350 ms, executar a ação pendente "Criar viagem", como define BUSINESS/04 Regra 1.
   - A partir daí, o comportamento volta a ser o mesmo do usuário autenticado (inclui a tela de "Montando sua viagem" e a sequência de checks descrita em BUSINESS/14), respeitando regras como a de >14 dias, opções do passo 4, etc.

Fluxo para autenticado no passo 4:
1. Tap em "Criar viagem".
2. Segue exatamente como hoje: exibe a tela "Montando sua viagem" e depois o resultado.

## 7. Critérios de aceite

- [ ] AC-1 — Dado convidado no passo 4, quando toca em "Criar viagem", então a folha "Crie sua conta para criar sua viagem" abre em < 1 s e a tela "Montando sua viagem" não aparece; verificado por print + gravação curta no ambiente `staging` (`web.mayahtrip.com`), viewport 390×844, `pt-BR`.
- [ ] AC-2 — Dado usuário autenticado, quando toca em "Criar viagem", então a animação e a geração continuam como antes (sem regressão); verificado por print no ambiente `staging` (conta de teste).

## 8. Premissas e decisões

| ID  | Tipo     | Descrição                                                                                              | Dono             | Validação                                  |
| --- | -------- | ------------------------------------------------------------------------------------------------------ | ---------------- | ------------------------------------------- |
| P-1 | premissa | A animação atual é puramente visual e não depende de chamadas de API antes da criação da conta        | Developer        | Ver evidências da issue (sem requests)      |
| D-1 | decisão  | A ação pendente "Criar viagem" é executada automaticamente após criar conta (delay ~350 ms)           | Produto (BUS/04) | Implementação segue BUSINESS/04, regra 1    |
| P-2 | premissa | Após a criação da conta, o fluxo deve seguir o mesmo do autenticado, incluindo animação de geração    | Produto          | Confirmado por BUSINESS/14 e regra D-1      |

## 9. Impactos

| Área                   | Impacto                                                                 |
| ---------------------- | ----------------------------------------------------------------------- |
| Arquitetura/contratos  | Nenhum novo contrato; checagem de sessão antes de iniciar a geração    |
| Dados                  | Nenhum (sem persistência para convidado antes da conta)                |
| UI/UX e acessibilidade | Mudança na ordem: folha antes da animação para convidado               |
| Segurança              | Sem impacto                                                             |
| Observabilidade        | Opcional: evento de "guest_create_trip_blocked" (fora de escopo aqui)  |

## 10. Plano de testes

- Widget/unitário: ViewModel/Controller do passo 4 dispara folha quando sessão=convidado; não inicia geração.
- Integração: fluxo de nova viagem até o passo 4, sessão convidado → tap "Criar viagem" abre folha < 1 s.
- Manual no frame 390×844:
  1. Acessar `https://web.mayahtrip.com`, tocar "Explorar como convidado".
  2. Abrir "NOVA VIAGEM" e preencher: Roma; 10–14 dez; avançar até o passo 4; tocar "Criar viagem".
  3. Observar por 8 s: a folha deve abrir imediatamente; a tela "Montando sua viagem" não deve aparecer antes.
- Casos de borda:
  - Sessão muda de convidado para autenticado enquanto a folha está abrindo: priorizar a folha e seguir fluxo autenticado após criação.
  - Viagens >14 dias: regra continua válida após autenticar (opções 1 e 2 desativadas), sem alteração nesta spec.

## 11. Riscos e rollback

| Risco                                                                              | Probabilidade | Impacto | Mitigação                                  |
| ---------------------------------------------------------------------------------- | ------------- | ------- | ------------------------------------------- |
| Regressão para usuários autenticados (animação deixa de aparecer indevidamente)    | baixa         | médio   | Teste AC-2; feature flag/guard por sessão   |
| Experiência inconsistente se a folha demorar a abrir (>1 s)                        | média         | baixo   | Otimizar checagem de sessão e navegação     |

- Rollback: reverter a condição de checagem antecipada e voltar ao fluxo atual.
- Critério para abortar: falha em AC-2 (regressão para autenticados) em staging.

## 12. Perguntas em aberto

| Pergunta                                                                                   | Bloqueante? | Dono   | Prazo |
| ------------------------------------------------------------------------------------------ | ----------- | ------ | ----- |
| Qual email/conta de teste usar para evidenciar AC-2 em `staging`?                          | não         | QA     |       |

## 13. Resultado

Definição de pronto: convidados passam a ver a folha de criação de conta imediatamente ao tocar "Criar viagem" (sem animação antes), e usuários autenticados mantêm o comportamento atual da geração.

## 14. Definition of Ready

- [ ] Problema, usuário e valor claros
- [ ] Escopo e fora de escopo explícitos
- [ ] Critérios de aceite mensuráveis (`AC-*`)
- [ ] Premissas com dono e validação
- [ ] Impactos mapeados
- [ ] Plano de testes definido
- [ ] Riscos e rollback definidos
- [ ] Sem pergunta bloqueante em aberto
- [ ] Spec revisada com `refine-spec`
- [ ] Aprovada pelo responsável

