# [QA][app-v2] Mostrar a notificação de boas-vindas ao convidado (KAN-131)

- Slug: `kan-131-notificacao-boas-vindas-convidado`
- Status: `rascunho`
- Data: 2026-12-02
- Última atualização: 2026-12-02
- Responsável: Developer MayahTrip
- Repositório: `mayahtrip-app`
- Docs relacionados: `.docs/BUSINESS/04-modo-convidado.md` (tabela Notificações: «Só a de boas-vindas»), `.docs/BUSINESS/06-notificacoes.md` (tipo Boas-vindas; contador; marcar lidas), `.docs/BUSINESS/14-nova-viagem.md` (acesso via notificação de boas-vindas), `.docs/BUSINESS/BUSINESS.md` (§4.1), `.docs/QA.md`
- Specs relacionadas: `modo-convidado` (`041-modo-convidado.md`), `notificacoes` / `layout-notificacoes`; irmãs desta fila: `kan-143-verificar-idioma-lang-navegador`, `kan-125-folha-crie-sua-conta`
- ADRs relacionados: nenhum
- Issue: [KAN-131](https://mayahtripdev.atlassian.net/browse/KAN-131) · épico [KAN-7](https://mayahtripdev.atlassian.net/browse/KAN-7)
- Dependência: nenhuma

## 1. Contexto

**Problema:** como convidado, o sino abre «Notificações» com «Nenhuma notificação por enquanto». O BUSINESS/04 prevê «Só a de boas-vindas» para o convidado; BUSINESS/14 cita a notificação de boas-vindas como acesso ao assistente de nova viagem; BUSINESS/06 define o conteúdo e o toque → assistente.

**Impacto:** perde-se um ponto de entrada para «Nova viagem» e a mensagem de acolhimento.

**Fatos observados (staging, convidado, pt-BR, viewport 390×844):**

1. Início → sino → estado vazio («Nenhuma notificação por enquanto»).
2. Sem erro de consola relevante (só debug do loader Flutter).

**Hipótese (não bloqueante):** a notificação é gerada pela API para contas; o convidado não tem lista local.

Evidência QA: `02-guest-after-click.png`. Build: `flutter_bootstrap.js?v=20261201182651-…`.

## 2. Necessidade de negócio

Cumprir BUSINESS/04 para o convidado: mostrar a notificação de boas-vindas (e o contador) para acolher e abrir o caminho para nova viagem, sem depender de push nem de conta.

## 3. Objetivo e resultado observável

Como convidado, antes de abrir o sino o contador mostra **1**; ao abrir, existe a notificação de boas-vindas (conteúdo de `06`) com atalho/toque para o assistente de nova viagem.

## 4. Usuários e permissões

| Persona/papel | O que pode fazer | Restrições |
| ------------- | ---------------- | ---------- |
| Convidado | Ver 1 notificação de boas-vindas; contador 1 enquanto não lida; toque abre assistente (sujeito ao muro de conta nas acções finais, conforme `04`) | Sem outras notificações de conta (convite, gasto, etc.); sem push neste escopo |
| Conta autenticada | Fora desta fatia | Lista real via API / regras de `06` |
| QA | Validar AC-O com print | 390×844 e 1366×768; pt-BR |

## 5. Escopo

### 5.1 Dentro do escopo

- **Somente app** (`mayahtrip-app`): notificação **local** de boas-vindas quando não há sessão (convidado).
- Conteúdo alinhado a BUSINESS/06 tipo «Boas-vindas»:
  - Ícone: símbolo da marca 24 px em bloco `#15122E`.
  - Título: «Bem-vindo ao MayahTrip!»
  - Subtítulo: «Crie sua primeira viagem em 4 toques ou explore o que a comunidade anda postando.»
  - Toque → assistente de nova viagem (`14`).
- Contador do sino: **1** enquanto a boas-vindas estiver não lida (BUSINESS/04: sem contador além dela; BUSINESS/06: ao abrir a tela, passam a lidas após 400 ms e o contador zera).
- Strings via `gen_l10n` (`pt-BR`, `en`, `es`).

### 5.2 Fora de escopo

- **Notificações push** (explícito na issue).
- Outros tipos de notificação (roteiro, convite, gasto, social).
- Preferências por tipo de notificação.
- Geração server-side / Kafka / FCM para o convidado.
- Specs irmãs: `kan-143-verificar-idioma-lang-navegador`, `kan-125-folha-crie-sua-conta`.

> Nota: BUSINESS.md §4.1 diz que toda notificação vai app + push. Para o **convidado**, a issue e BUSINESS/04 priorizam a presença **in-app** local; push fica fora. A tensão com §4.1 fica registada em perguntas (não bloqueante).

## 6. Comportamento esperado

1. Utilizador escolhe «Explorar como convidado» e chega ao Início.
2. Com a boas-vindas ainda não lida, o **contador do sino mostra 1**.
3. Toque no sino → ecrã «Notificações» com **uma** entrada: boas-vindas (layout de cartão conforme `06` / layout-notificações existente, sem inventar tipo novo).
4. Após abrir a lista, as notificações passam a lidas conforme `06` (~400 ms) e o contador zera.
5. Toque na notificação de boas-vindas → abre o assistente de nova viagem (`14`). Se o convidado tentar concluir «Criar viagem», aplica-se o muro de `04` (folha de conta) — já especificado noutros tickets; não redefinir aqui.
6. Não há estado vazio «Nenhuma notificação por enquanto» enquanto a boas-vindas existir e ainda não tiver sido removida/consumida pelo fluxo de lidas (após lida, o cartão pode permanecer na lista como lido — alinhado a `06`; não exigir exclusão).

## 7. Critérios de aceite

### Obrigatórios (AC-O)

- [ ] **AC-O1** — Dado convidado, quando abre o sino, então existe a notificação de boas-vindas e o contador do sino mostra **1** antes de abrir; verificado por print; ambiente: staging `web.mayahtrip.com`, viewport 390×844, pt-BR.

### Desejáveis (AC-D)

- não se aplica — a issue não define AC-D.

### Como validar (issue)

- Percorrer AC-O1 (PASS/FAIL + evidência); AC-D N/A.
- Aprovação só se AC-O1 passar.
- Ambientes: `web.mayahtrip.com` (390×844 e desktop 1366×768) e, quando houver build de loja, iOS/Android.

## 8. Premissas e decisões

| ID  | Tipo     | Descrição | Dono | Validação |
| --- | -------- | --------- | ---- | --------- |
| P-1 | premissa | Convidado = sem sessão autenticada; a lista in-app pode ser alimentada localmente sem API de notificações. | app | inspeção fluxo guest |
| P-2 | premissa | Textos e layout do tipo boas-vindas já estão (ou devem espelhar) `06-notificacoes.md`. | produto | BUSINESS/06 |
| D-1 | decisão | Solução sugerida pela issue: **gerar localmente** a boas-vindas quando não há sessão. | issue KAN-131 | AC-O1 |
| D-2 | decisão | Push fora de escopo neste ticket, apesar de BUSINESS §4.1 genérico. | issue | §5.2 |
| D-3 | decisão | Contador 1 antes de abrir faz parte do AC-O1; após abrir, comportamento de «lidas» segue `06`. | produto / `06` | print antes/depois |

## 9. Impactos

| Área                   | Impacto |
| ---------------------- | ------- |
| Arquitetura/contratos  | possível fonte local de notificações para guest no app; sem novo endpoint obrigatório |
| Dados                  | sem persistência de servidor para guest; estado local (lido/não lido) no cliente |
| UI/UX e acessibilidade | sino com contador; lista deixa de estar vazia para convidado |
| Segurança              | nenhum (sem PII nova) |
| Observabilidade        | nenhum exigido |

## 10. Plano de testes

- Widget/unitário: guest → lista contém exactamente a boas-vindas; badge/contador = 1; após marcar lidas, contador 0.
- Integração: não se aplica (sem API obrigatória neste escopo).
- Manual 390×844: Explorar como convidado → print do sino com «1» → abrir → print da boas-vindas; toque → assistente. Desktop 1366×768: regressão.
- Casos de borda: segundo open do sino na mesma sessão; limpar storage e voltar como convidado; utilizador autenticado não deve perder a lista real por causa desta mudança.

## 11. Riscos e rollback

| Risco | Probabilidade | Impacto | Mitigação |
| ----- | ------------- | ------- | --------- |
| Contador não actualizar antes do primeiro frame | média | médio | seed local no boot do Início guest |
| Misturar lista local guest com cache de conta após login | média | alto | limpar/substituir fonte ao criar sessão |
| Interpretação de «atalho Nova viagem» vs só toque no cartão (`06`) | baixa | baixo | seguir `06` (toque → assistente); ver pergunta |

- Rollback: remover a seed local de boas-vindas para guest.
- Critério para abortar: regressão que esconde notificações reais de conta autenticada.

## 12. Perguntas em aberto

| Pergunta | Bloqueante? | Dono | Prazo |
| -------- | ----------- | ---- | ----- |
| A issue fala em atalho «Nova viagem»; `06` define só toque no cartão → assistente. Há botão/CTA visível além do toque no cartão? | não | produto / QA | refine-spec |
| Após marcar como lida, a boas-vindas permanece na lista (como em `06`) ou o convidado volta ao vazio? | não | produto | se o print de regressão exigir |
| BUSINESS §4.1 (app + push) vs guest só in-app: documentar excepção formal no BUSINESS noutro PR? | não | produto | fora deste ticket |
| O contador «1» deve reaparecer em nova sessão de convidado (storage limpo) mesmo após ter sido lida antes? | não | produto | alinhar a P-1 |

## 13. Resultado

Como convidado, o sino mostra contador 1 e a lista contém a notificação de boas-vindas com acesso ao assistente de nova viagem — sem push.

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
