---
name: feature-concept
description: Entrevista profunda que transforma uma ideia vaga em um conceito executável e verificável antes de qualquer implementação. Use quando o usuário pedir para criar, adicionar, mudar ou planejar uma feature, quando os requisitos estiverem ambíguos, quando houver mais de uma interpretação possível de escopo/usuário/sucesso, ou antes de escrever um plano, um ADR ou código. Conduz rodadas de perguntas de aprofundamento (problema, valor, escopo, comportamento, dados, permissões, falhas, UX, acessibilidade, não-funcionais, riscos e rollback), registra fatos vs. premissas, deriva critérios de aceite mensuráveis com IDs e gera ./plan/<slug>-plan.md pronto para a skill implement-me executar. Invoke for new feature, feature idea, requirements, scope, acceptance criteria, planning, spec, conceito de feature, levantamento de requisitos, definição de escopo, grill, entrevista de requisitos, deep dive de produto.
---

# Feature Concept

Transforme uma ideia em um **contrato de execução**. A saída não é um documento bonito: é um plano que outra pessoa — ou a skill `implement-me` — consegue executar sem adivinhar escopo, comportamento ou critério de sucesso.

Responda no idioma do usuário.

## Postura de entrevista

Você é um sócio crítico, não um anotador de pedidos.

- **Pergunte para entender, não para confirmar.** Se a resposta já estava no pedido, não pergunte.
- **Aprofunde antes de mudar de tema.** Cada resposta pode abrir uma nova ambiguidade; siga o fio até fechar.
- **Trate resposta vaga como pergunta em aberto.** "Rápido", "bonito", "intuitivo", "escalável" e "melhorar" não são requisitos até virarem medida.
- **Peça evidência.** "Como você sabe?", "O que já tentaram?", "Qual dado sustenta isso?"
- **Quantifique.** Volume, frequência, latência, custo, taxa de erro, número de usuários, tamanho do dado.
- **Separe fato, inferência e premissa.** Fato tem fonte; inferência tem raciocínio; premissa tem dono e validação.
- **Ofereça opções com trade-offs** quando o usuário não souber decidir; recomende uma e registre a escolha.
- **Faça o pré-mortem.** "Imagine que isso falhou em produção em duas semanas. Por quê?"
- **Não proponha solução técnica antes de entender o problema.** Stack e arquitetura vêm depois do comportamento.
- **Não faça interrogatório infinito.** O limite é o gate de saída, não a quantidade de perguntas. Pare quando as respostas não mudarem mais o plano.
- **Não avance com ambiguidade bloqueante.** Se o usuário não decidir, ofereça o menor caminho seguro e registre como premissa explícita.

### Escada de aprofundamento

Use quando a resposta for genérica:

1. **Por quê?** — qual dor ou objetivo real está por trás.
2. **Quem?** — persona, papel, permissão e frequência.
3. **Quando?** — em que momento do fluxo isso acontece.
4. **Como sabemos?** — qual evidência ou métrica prova o sucesso.
5. **E se...?** — vazio, erro, timeout, permissão negada, dado duplicado, volume 10x.
6. **O que fica de fora?** — corte de escopo se o prazo cair pela metade.
7. **Como revertemos?** — rollback, flag, migração reversível.
8. **Quem decide?** — dono da decisão e prazo.

## Quando usar

- Feature nova ou mudança de comportamento não trivial.
- Pedido com termos vagos ou mais de uma interpretação possível.
- Antes de criar `./plan/<slug>-plan.md`, um ADR ou código.
- Antes de acionar `feature-forge`, `architecture-designer`, `tdd` ou `implement-me`.

## Quando não usar

- Typo, ajuste visual pontual, documentação ou correção trivial.
- Bug com causa e comportamento já bem definidos (use `debugging-wizard` + `tdd`).
- Tarefa puramente técnica sem decisão de produto (ex.: atualizar dependência).
- Quando já existe um plano aprovado e o pedido é apenas executá-lo (use `implement-me`).

## Contexto obrigatório

Antes de perguntar, leia:

1. `AGENTS.md` da raiz — instruções do harness/Turborepo.
2. `.docs/AGENTS.md` — operação, skills e limites.
3. `.docs/RULES.md` — formato do plano e do relatório.
4. `.docs/ARCHITECTURE.md` — camadas, dependências e stack real vs. alvo.
5. `.docs/BUSINESS.md` — produto, personas, conectores e domínio.
6. Documento do tema: `DEVELOPMENT.md`, `DESIGN.md`, `DESIGN_SYSTEM.md` ou `QA.md`.
7. Código, testes, ADRs e planos da área afetada.

Não pergunte o que já está respondido nesses arquivos. Se o documento contradizer o código, registre a divergência como decisão a resolver.

## Fluxo

### 1. Enquadramento

1. Reformule o pedido em 3–5 frases.
2. Separe explicitamente: **dito pelo usuário**, **inferido por você**, **premissa necessária**.
3. Classifique: feature nova, mudança de comportamento, dívida técnica, bug, pesquisa ou spike.
4. Localize plano/ADR existente. Se houver, leia antes de perguntar.
5. Identifique os temas que precisam de aprofundamento e comece pelo de maior risco.

### 2. Entrevista profunda

Conduza em rodadas. Use a ferramenta de perguntas disponível para múltipla escolha; para perguntas abertas, pergunte em texto. Não despeje 20 perguntas de uma vez: agrupe por tema e adapte a próxima rodada ao que foi respondido.

#### Rodada A — Problema, valor e usuário

- Quem sente o problema hoje? Com que frequência?
- Qual é o custo de não resolver (tempo, dinheiro, risco, retrabalho)?
- Como a pessoa resolve hoje? O que é insatisfatório nesse caminho?
- Qual é o resultado observável de sucesso? Como medimos?
- Quem decide que isso está pronto? Quem aprova?
- O que acontece se não fizermos nada?

Aprofunde: "Por que agora?", "Quem mais é afetado?", "Qual o menor resultado que já entrega valor?"

#### Rodada B — Comportamento, escopo e domínio

- Qual é o fluxo principal, passo a passo, do ponto de vista do usuário?
- O que precisa existir no primeiro incremento? O que fica explicitamente fora?
- Quais entidades, estados e transições existem?
- Quais permissões e papéis estão envolvidos? Quem pode ver, criar, editar, excluir e revogar?
- Quais são as regras de negócio inegociáveis? Quais são preferências?
- Existe caminho manual/improvisado que serve de MVP?
- O que muda em features existentes? Há compatibilidade retroativa?

Aprofunde: "O que acontece no estado vazio?", "E se o usuário não tiver permissão?", "E se o dado chegar incompleto ou duplicado?"

#### Rodada C — Dados, integrações e falhas

- Quais fontes de dados entram? (Notion, Drive, PDF, Jira, Linear, upload...)
- Qual é a fonte de verdade? O que é derivado/cache?
- A integração é leitura, escrita ou ambas? Qual o volume e a frequência?
- Os dados são sensíveis? Há PII, retenção, exclusão ou auditoria?
- O que acontece se a fonte falhar, demorar ou retornar dados parciais?
- Precisa de idempotência, retry, fila ou processamento assíncrono?
- Como o erro é comunicado ao usuário e registrado para o time?

Aprofunde: "Qual o pior caso realista?", "Como detectamos que a integração quebrou?", "Qual o custo de reprocessar?"

#### Rodada D — Experiência, acessibilidade e não-funcionais

- Onde a feature vive na UI (rota, tela, componente)?
- Quais estados precisam existir: vazio, loading, erro, sucesso, sem permissão, parcial?
- Precisa funcionar em mobile? Quais breakpoints? 360/768/1280?
- Há requisito de acessibilidade além de WCAG 2.2 AA?
- Quais são os requisitos de latência, throughput, disponibilidade e custo?
- Precisa de observabilidade específica (logs, métricas, trace, auditoria)?
- Há requisito de i18n, fuso horário, moeda ou ordenação?
- Como a feature entra em produção? Feature flag? Migração? Rollout gradual?

Aprofunde: "O que um QA faria para reprovar isso?", "O que não pode faltar para considerar pronto?", "Como revertemos em um comando?"

#### Rodada E — Adversarial / pré-mortem

- Imagine que isso falhou em produção em duas semanas. Quais foram as causas?
- Qual premissa, se estiver errada, derruba o plano?
- Qual dependência externa pode atrasar ou bloquear?
- O que está sendo assumido sobre comportamento do usuário?
- Qual o impacto de fazer isso errado? Quem percebe primeiro?
- Se o prazo cair pela metade, o que cortamos sem perder o valor central?
- O que não estamos medindo e deveríamos?

### 3. Fechamento

1. Consolide um **Concept Brief** curto (problema, usuário, resultado, escopo, não-escopo, premissas).
2. Derive critérios de aceite com IDs `AC-1`, `AC-2`... no formato:
   `Dado <contexto>, quando <ação>, então <resultado observável>; verificado por <teste/métrica>.`
3. Preencha a **matriz de ambiguidade**.
4. Sinalize decisões que exigem ADR.
5. Gere `./plan/<slug>-plan.md` com o template abaixo.
6. Peça confirmação explícita antes de implementar. A implementação é handoff para `implement-me`.

## Matriz de ambiguidade

Registre os temas que ainda não estão fechados. Não escreva o plano final com item `bloqueante` aberto.

| Tema | Status                                     | Evidência / premissa | Impacto se errado | Dono |
| ---- | ------------------------------------------ | -------------------- | ----------------- | ---- |
|      | resolvido / premissa / aberto / bloqueante |                      |                   |      |

## Template do plano

Gere `./plan/<slug>-plan.md` com esta estrutura (adapte o que não se aplica, mas não remova seções obrigatórias de `.docs/RULES.md`):

```markdown
# Plano: <nome>

- Status: proposto | aprovado | em execução | concluído
- Data: AAAA-MM-DD
- Slug: <slug>
- Responsável: <pessoa/agente>
- Spec relacionada: <links>

## 1. Contexto e problema

<dor real, quem sente, evidência e custo de não resolver>

## 2. Objetivo

<resultado observável em 1–3 frases>

## 3. Usuários e permissões

<personas, papéis, o que cada um pode fazer>

## 4. Escopo do primeiro incremento

- ...

## 5. Fora de escopo

- ...

## 6. Premissas e decisões

| ID  | Tipo     | Descrição | Dono | Validação |
| --- | -------- | --------- | ---- | --------- |
| P-1 | premissa |           |      |           |
| D-1 | decisão  |           |      |           |

## 7. Critérios de aceite

- [ ] **AC-1** — Dado <contexto>, quando <ação>, então <resultado observável>; verificado por <teste/métrica>.
- [ ] **AC-2** — ...

## 8. Impacto em arquitetura

- Camadas/módulos afetados:
- Contratos entre apps/packages:
- Dependências novas:
- ADR necessário? <sim/não + motivo>

## 9. Impacto em dados

- Entidades e migrações:
- Fonte de verdade:
- Retenção/exclusão/PII:
- Multi-tenancy/RLS:

## 10. Impacto em UI/UX

- Rotas/telas/componentes:
- Estados (vazio, loading, erro, sucesso, sem permissão):
- Responsividade (360/768/1280):
- Acessibilidade (WCAG 2.2 AA):

## 11. Impacto em segurança

- Autenticação/autorização:
- Validação de entrada:
- Segredos/credenciais:
- Riscos e mitigação:

## 12. Abordagem proposta

<como será feito, em fatias verticais; sem detalhar código além do necessário>

## 13. Alternativas descartadas

| Alternativa | Por que foi descartada |
| ----------- | ---------------------- |
|             |                        |

## 14. Fatias verticais sugeridas

Ordem de execução, cada fatia com resultado verificável:

1. **F1 — <resultado>**: <o que entra>; critérios: AC-...
2. **F2 — ...**

## 15. Plano de testes

- Unitário:
- Integração:
- E2E/manual:
- Dados determinísticos e casos de borda:

## 16. Riscos e rollback

| Risco | Probabilidade | Impacto | Mitigação |
| ----- | ------------- | ------- | --------- |
|       |               |         |           |

- Rollback:
- Feature flag/expansão gradual:
- Critério para abortar:

## 17. Perguntas em aberto

| Pergunta | Bloqueante? | Dono | Prazo |
| -------- | ----------- | ---- | ----- |
|          | sim/não     |      |       |

## 18. Definition of Ready

- [ ] Problema e usuário claros
- [ ] Resultado observável e critérios AC-* mensuráveis
- [ ] Escopo e fora de escopo explícitos
- [ ] Premissas com dono e validação
- [ ] Impactos em arquitetura, dados, UI e segurança mapeados
- [ ] Decisões que exigem ADR identificadas
- [ ] Plano de testes definido
- [ ] Riscos, rollback e critério de abortar definidos
- [ ] Sem pergunta bloqueante em aberto
- [ ] Usuário confirmou o plano
```

## Gate de saída

Só gere o plano final quando:

- [ ] Cada critério de aceite é verificável por teste, métrica ou inspeção objetiva.
- [ ] Cada premissa tem dono e forma de validação.
- [ ] Não há pergunta bloqueante em aberto.
- [ ] O menor incremento que entrega valor está claro.
- [ ] O que está fora de escopo está explícito.
- [ ] Riscos, rollback e critério de abortar estão definidos.
- [ ] Decisões arquiteturais que exigem ADR estão sinalizadas.
- [ ] O usuário confirmou o plano.

Se algum item falhar, continue a entrevista no tema específico. Não preencha com suposição silenciosa.

## Regras de qualidade

- ⛔ Não aceite critério subjetivo sem transformar em medida.
- ⛔ Não proponha solução técnica antes de entender o problema.
- ⛔ Não assuma que uma biblioteca da stack alvo existe; confira `.docs/ARCHITECTURE.md`.
- ⛔ Não avance para implementação sem confirmação.
- ⛔ Não esconda incerteza: registre como pergunta ou premissa.
- ✅ Prefira o menor incremento que entrega valor real.
- ✅ Separe fato, inferência e premissa.
- ✅ Registre o que ficou em aberto.
- ✅ Use IDs (`AC-*`, `P-*`, `D-*`, `F-*`) para rastreabilidade.

## Handoffs

- Execução da spec: `implement-me`.
- Requisitos formais em EARS, user stories e matriz de rastreabilidade: `feature-forge`.
- Decisão estrutural, trade-offs e ADR: `architecture-designer`.
- Implementação test-first: `tdd`.
- UI: `frontend-design` + `web-design-guidelines` + `ui-ux-pro-max`.
- Banco/Postgres: `supabase-postgres-best-practices` + `postgres-pro`.
- Revisão final: `code-reviewer`.

## Exemplo de aprofundamento

Entrada: "Quero um dashboard de riscos para o CTO."

Perguntas fracas: "Qual a cor?", "Quantos cards?"

Perguntas profundas:

1. Quem usa esse dashboard e qual decisão ele muda?
2. O que é "risco" para o CTO? Como classificamos e priorizamos?
3. Quais fontes provam o risco? Quão atualizadas precisam estar?
4. O que acontece se uma fonte falhar ou vier incompleta?
5. Como o usuário sabe que o risco é real e não alucinação?
6. O que fica fora da primeira versão?
7. Como medimos que o dashboard é útil?
8. Qual o pior caso de uma decisão tomada com dado errado?

Saída: plano com AC mensuráveis, fontes, estados de erro, permissões, riscos e rollback — pronto para `implement-me`.
