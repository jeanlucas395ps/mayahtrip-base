# [QA][app-v2] Mostrar erro ao adicionar e-mail inválido em «Convidar alguém agora» (KAN-123)

- Slug: `kan-123-email-invalido-convidar`
- Status: `rascunho`
- Data: 2026-12-02
- Última atualização: 2026-12-02 (decisões Jean: textos duplicado e limite)
- Responsável: Developer MayahTrip
- Repositório: `mayahtrip-app`
- Docs relacionados: `.docs/BUSINESS/14-nova-viagem.md` (Passo 3, campo opcional), `.docs/BUSINESS/03-recuperar-senha.md` / `02-cadastro-e-verificacao.md` (mensagem «Digite um e-mail válido.»), `.docs/DESIGN_SYSTEM.md` (erro `#D2462A`), `.docs/QA.md`
- Specs relacionadas: `nova-viagem` (`016-nova-viagem.md`), `layout-nova-viagem` (`078-layout-nova-viagem.md`); irmãs desta fila: `kan-128-cartoes-resultado-busca`, `kan-120-circle-flags-destinos`, `kan-121-aba-carteira`, `kan-122-contador-adultos-criancas`
- ADRs relacionados: nenhum
- Issue: [KAN-123](https://mayahtripdev.atlassian.net/browse/KAN-123) · épico [KAN-7](https://mayahtripdev.atlassian.net/browse/KAN-7)

## 1. Contexto

**Problema:** no passo 3, digitar texto inválido («abc») em «E-mail de quem vai junto» e tocar em «+» não faz nada: o texto permanece, nenhum erro aparece e nenhum chip é criado. Com e-mail válido (`qa.teste@example.com`) o chip com «Excluir» é criado corretamente.

**Impacto:** o utilizador não entende por que o convite não entrou.

**Hipótese (não bloqueante):** o handler do «+» faz `return` silencioso quando a validação falha.

Evidências QA: `23-step3-email-invalid.png` (sem feedback), `24-step3-email-valid.png` (chip ok).

## 2. Necessidade de negócio

Dar feedback imediato e localizado nos erros de convite por e-mail no passo 3 (inválido, duplicado, limite), no mesmo padrão dos outros formulários do app.

## 3. Objetivo e resultado observável

Ao tocar «+» com e-mail inválido, aparece «Digite um e-mail válido.» (pt-BR) com borda de erro `#D2462A` e nenhum chip é criado. E-mail duplicado e excesso do limite de 10 também mostram feedback (não falha silenciosa).

## 4. Usuários e permissões

| Persona/papel | O que pode fazer | Restrições |
| ------------- | ---------------- | ---------- |
| Convidado / autenticado no passo 3 | Tentar adicionar e-mails ao convite opcional | Campo opcional; limites do produto |
| QA | Reproduzir inválido e duplicado | staging 390×844 |

## 5. Escopo

### 5.1 Dentro do escopo

- Mensagem de erro para **e-mail inválido**.
- Feedback para **e-mail duplicado**.
- Feedback ao **passar do limite de 10** convites.
- Validação com o **mesmo validador de e-mail** do app; estilo alinhado a «Esqueci a senha» / cadastro (`Digite um e-mail válido.`, `#D2462A`).
- Nenhum chip criado nos casos de erro acima.

### 5.2 Fora de escopo

- **Papel aplicado ao convite** (A DEFINIR em `BUSINESS/14-nova-viagem.md`) — não inventar papel nesta fatia.
- Envio real do convite / integração de backend além do que o passo 3 já faz hoje.
- Specs irmãs: `kan-128-cartoes-resultado-busca`, `kan-120-circle-flags-destinos`, `kan-121-aba-carteira`, `kan-122-contador-adultos-criancas`.

## 6. Comportamento esperado

1. Utilizador no passo 3 preenche «E-mail de quem vai junto» e toca «+».
2. **Inválido** (ex.: «abc»): mensagem localizada «Digite um e-mail válido.»; campo com borda de erro `#D2462A`; **nenhum** chip criado; texto pode permanecer para correção.
3. **Válido** (ex.: `qa.teste@example.com`): chip criado com ação «Excluir» (comportamento actual de sucesso).
4. **Duplicado** (mesmo e-mail válido de novo): mensagem **«Esse e-mail já foi adicionado.»** (pt-BR, decisão Jean); nenhum segundo chip.
5. **Limite 10:** ao tentar o 11º, mensagem **«Limite de 10 convites.»** (pt-BR, decisão Jean); nenhum chip extra.
6. Strings via `gen_l10n` (pt-BR, en, es).

## 7. Critérios de aceite

### Obrigatórios (AC-O)

- [ ] **AC-O1** — Dado o campo preenchido com «abc», quando toca em «+», então aparece «Digite um e-mail válido.» e nenhum chip é criado; verificado por print; ambiente: staging `web.mayahtrip.com`, viewport 390×844, pt-BR.

- [ ] **AC-O2** — Dado e-mail válido repetido, quando toca em «+» de novo, então aparece «Esse e-mail já foi adicionado.» e nenhum segundo chip é criado; verificado por print; ambiente: staging `web.mayahtrip.com`, viewport 390×844, pt-BR.

### Desejáveis (AC-D)

- não se aplica — a issue não define AC-D.

### Como validar (issue)

- Percorrer AC-O; AC-D N/A.
- Aprovação só se AC-O passarem.
- Ambientes: `web.mayahtrip.com` (390×844 e 1366×768) e, quando houver build de loja, iOS/Android.

**Nota:** o limite de 10 está no **escopo** da issue mas **não** tem AC-O próprio; texto pt-BR fechado («Limite de 10 convites.») — cobrir no plano de testes.

## 8. Premissas e decisões

| ID  | Tipo     | Descrição | Dono | Validação |
| --- | -------- | --------- | ---- | --------- |
| P-1 | premissa | Mensagem e estilo de e-mail inválido já existem noutros fluxos («Digite um e-mail válido.», 12 px/700 `#D2462A`). | produto | BUSINESS/02, /03 |
| P-2 | premissa | Limite «até 10» do bloco «Convidar alguém agora» é regra de produto da UI (issue); papel do convite continua A DEFINIR. | produto | issue + BUSINESS/14 |
| D-1 | decisão | Falha silenciosa é proibida: inválido, duplicado e limite mostram feedback. | produto | AC-O + escopo |
| D-2 | decisão | Papel do convite fora de escopo (A DEFINIR). | produto | BUSINESS/14 |
| D-3 | decisão | Texto pt-BR de duplicado: **«Esse e-mail já foi adicionado.»** | Jean (produto), 02/12/2026 | AC-O2 / ARB |
| D-4 | decisão | Texto pt-BR ao exceder 10: **«Limite de 10 convites.»** | Jean (produto), 02/12/2026 | plano de testes / ARB |

## 9. Impactos

| Área                   | Impacto |
| ---------------------- | ------- |
| Arquitetura/contratos  | nenhum novo endpoint |
| Dados                  | nenhum |
| UI/UX e acessibilidade | Erro inline / borda; possíveis novas chaves ARB (duplicado, limite) |
| Segurança              | nenhum (validação client-side de formato; sem credenciais) |
| Observabilidade        | nenhum |

## 10. Plano de testes

- Widget/unitário: «abc» + «+» → mensagem + 0 chips; e-mail válido → 1 chip; repetir → feedback duplicado; 11º → feedback limite.
- Integração: não se aplica.
- Manual 390×844: AC-O1 e AC-O2; smoke do limite 10; desktop 1366×768.
- Casos de borda: espaços; maiúsculas no duplicado (normalização?); campo vazio + «+» (sem chip; ver pergunta).

## 11. Riscos e rollback

| Risco | Probabilidade | Impacto | Mitigação |
| ----- | ------------- | ------- | --------- |
| Validador diferente do login gera mensagens inconsistentes | média | médio | reutilizar o mesmo helper/validator |
| Texto de duplicado/limite inventado fora do glossário | média | baixo | perguntas abertas; copy revisa ARB |

- Rollback: reverter o handler do «+» / estados de erro do campo.
- Critério para abortar: e-mails válidos deixam de criar chip (regressão do caminho feliz).

## 12. Perguntas em aberto

| Pergunta | Bloqueante? | Dono | Prazo |
| -------- | ----------- | ---- | ----- |
| Equivalentes en/es de «Esse e-mail já foi adicionado.» e «Limite de 10 convites.» (pt-BR já fechado por Jean)? | não | copy / produto | na implementação ARB |
| Campo vazio + «+»: silêncio, ou mensagem «Digite um e-mail válido.»? | não | produto | na implementação |
| Comparação de duplicado é case-insensitive / trim? | não | Developer | alinhar ao validador existente |
| Papel do convite (A DEFINIR) — permanece fora até BUSINESS/14 fechar? | não | produto | não bloqueia esta fatia |

## 13. Resultado

No passo 3, e-mail inválido, duplicado e acima de 10 deixam de falhar em silêncio: há feedback localizado (inválido com o texto e estilo padrão do app) e nenhum chip indevido.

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
