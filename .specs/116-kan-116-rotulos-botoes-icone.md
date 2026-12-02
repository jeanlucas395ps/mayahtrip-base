# [QA][app-v2] Rotular botões só de ícone para leitores de tela (KAN-116)

- Slug: `kan-116-rotulos-botoes-icone`
- Status: `rascunho`
- Data: 2026-12-02
- Última atualização: 2026-12-02
- Responsável: Developer MayahTrip
- Repositório: `mayahtrip-app`
- Docs relacionados: `.docs/QA.md` (§3 Checklist App — textos em pt-BR, en e es; toque com área no padrão), `.docs/DESIGN_SYSTEM.md` (texto via `gen_l10n`)
- Specs relacionadas: `inicio` (`007-inicio.md`), `layout-inicio` (`069-layout-inicio.md`), `nova-viagem` (`016-nova-viagem.md`), `layout-nova-viagem` (`078-layout-nova-viagem.md`), `modo-convidado` (`041-modo-convidado.md`); irmãs desta fila: `kan-133-deploy-atomico`, `kan-142-criar-viagem-overlay-chips`
- ADRs relacionados: nenhum
- Issue: [KAN-116](https://mayahtripdev.atlassian.net/browse/KAN-116) · épico [KAN-7](https://mayahtripdev.atlassian.net/browse/KAN-7)

## 1. Contexto

**Problema:** com a árvore de semantics do Flutter ativada, vários botões têm `role=button` mas label vazio. Utilizadores de leitor de tela (TalkBack/VoiceOver) não identificam as ações. Risco também para lojas (App Store/Play) e para a regra de textos localizados do `QA.md` §3.

**Fato — botões mapeados sem label:**

| Ecrã | Controlo (posição aproximada no dump QA) |
| ---- | ---------------------------------------- |
| Início (convidado) | Avatar 44 px (x=20,y=56); sino (x=326,y=56); botão central «+» (x=168,y=776, 54 px) |
| Nova viagem (todos os passos) | Fechar/voltar (x=20,y=8) |
| Nova viagem passo 2 | Setas de mês do calendário (x=32 e x=320, y=244); − e + do contador «Quantos dias?» (x=38 e x=308, y=300) |
| Nova viagem passo 3 | − e + de Adultos/Crianças; botão «+» de adicionar e-mail (x=322,y=669) |

Botões com texto de ação (ex.: «Continuar», «Voltar» no login) já têm label e **não** são o foco desta fatia.

**Hipótese (não bloqueante):** `IconButton`/`GestureDetector` sem `tooltip` / `Semantics(label:)` e sem string no `gen_l10n` (ARB).

## 2. Necessidade de negócio

Tornar navegáveis por leitor de tela o Início (convidado) e o assistente de nova viagem (passos 1–3), cumprindo a regra de i18n do design system e reduzindo risco de rejeição nas lojas por acessibilidade.

## 3. Objetivo e resultado observável

Todo botão só de ícone dos ecrãs Início e assistente de nova viagem (passos 1–3, no mapeamento da issue) expõe nome acessível localizado em **pt-BR**, **en** e **es** (ex.: «Fechar», «Voltar», «Notificações», «Perfil», «Nova viagem / ações rápidas», «Mês anterior», «Próximo mês», «Diminuir dias», «Aumentar dias», «Adicionar e-mail»).

## 4. Usuários e permissões

| Persona/papel | O que pode fazer | Restrições |
| ------------- | ---------------- | ---------- |
| Convidado com leitor de tela | Identificar e ativar avatar, sino, «+», fechar/voltar e controlos do wizard | Mesmas restrições de `modo-convidado`; labels não liberam ações |
| Conta autenticada | Idem nos mesmos controlos quando visíveis | Sem mudança de permissão |
| QA / Playwright com semantics | Dump da árvore e validar labels | Ambiente staging |

## 5. Escopo

### 5.1 Dentro do escopo

- Rotular **todos** os botões só de ícone dos ecrãs **Início** e **assistente de nova viagem** listados no mapeamento da issue (Início + passos 1–3 do wizard; fechar/voltar em todos os passos do assistente).
- Criar as strings no `gen_l10n` em **pt-BR**, **en** e **es** (sem string fixa no widget — `DESIGN_SYSTEM.md`).
- Exemplos de nomes (orientativos da issue; redação final via ARB):
  - Fechar / Voltar
  - Notificações
  - Perfil
  - Nova viagem / ações rápidas (botão «+» central)
  - Mês anterior / Próximo mês
  - Diminuir dias / Aumentar dias
  - Diminuir/aumentar Adultos e Crianças (passo 3)
  - Adicionar e-mail

### 5.2 Fora de escopo

- Auditoria completa de acessibilidade de **todos** os ecrãs (task de acompanhamento se sobrar).
- Alterar visual, posição ou comportamento dos botões além do nome acessível (`tooltip` / `Semantics.label`).
- Specs irmãs: `kan-133-deploy-atomico`, `kan-142-criar-viagem-overlay-chips`.
- Passo 4 do wizard e outros ecrãs não listados na issue (salvo o fechar/voltar já coberto “em todos os passos” do assistente no mapeamento).

## 6. Comportamento esperado

1. Em cada `IconButton` / controlo só de ícone do escopo, expor `tooltip` e/ou `Semantics(label:)` com string vinda do `gen_l10n`.
2. Com semantics ativado (ou leitor de tela), a árvore mostra `role=button` com **label não vazio** nos controlos mapeados.
3. Ao mudar o idioma da interface para `en` ou `es`, os mesmos controlos expõem o label nesse idioma.
4. Comportamento de toque (navegação, incremento, abrir folhas) permanece o das specs `inicio` / `nova-viagem`.

## 7. Critérios de aceite

### Obrigatórios (AC-O)

- [ ] **AC-O1** — Dado semantics ativado no Início como convidado, quando se listam os botões da tela, então nenhum botão tem label vazio; avatar, sino e «+» têm nomes localizados; verificado por dump da árvore de semantics (script/Playwright) + print; ambiente: staging `web.mayahtrip.com`, viewport 390×844, pt-BR.

- [ ] **AC-O2** — Dado semantics ativado no assistente de nova viagem (passos 1 a 3), quando se listam os botões, então fechar/voltar, setas do calendário, − e + dos contadores e adicionar e-mail têm label não vazio; verificado por dump da árvore de semantics por passo; ambiente: staging `web.mayahtrip.com`, viewport 390×844, pt-BR.

- [ ] **AC-O3** — Dado o idioma da interface trocado para `en` e `es`, quando se listam os mesmos botões, então os labels estão no idioma escolhido; verificado por dump em `en` e em `es`; ambiente: staging `web.mayahtrip.com`, viewport 390×844.

### Desejáveis (AC-D)

- [ ] **AC-D1** — Dado o repositório do app, quando corre a suíte de testes, então existe teste de widget que falha quando um `IconButton` (do escopo) não tem nome acessível; verificado pela saída do teste.

## 8. Premissas e decisões

| ID  | Tipo     | Descrição | Dono | Validação |
| --- | -------- | --------- | ---- | --------- |
| P-1 | premissa | Idiomas oficiais da UI: pt-BR, en, es (`DESIGN_SYSTEM.md` / `AGENTS.md`). | produto | ARB |
| D-1 | decisão | Labels vêm de `gen_l10n`; não hardcode no widget. | Developer | revisão de código |
| D-2 | decisão | Escopo limitado a Início + assistente nova viagem (mapeamento KAN-116); auditoria global fica fora. | produto | issue |
| D-3 | decisão | Exemplos de texto da issue são orientativos; a cópia final pode ajustar tom desde que o significado e a localização nos 3 idiomas existam. | produto | revisão de copy |

## 9. Impactos

| Área                   | Impacto |
| ---------------------- | ------- |
| Arquitetura/contratos  | nenhum |
| Dados                  | nenhum |
| UI/UX e acessibilidade | Semantics/tooltips; ARB pt-BR/en/es |
| Segurança              | nenhum |
| Observabilidade        | nenhum |

## 10. Plano de testes

- Widget/unitário: teste que percorre a árvore de semantics e falha se botão do escopo tiver label vazio (AC-D1).
- Integração: não se aplica.
- Manual no frame 390×844: Início convidado + wizard passos 1–3 com semantics / leitor; repetir em en e es (AC-O3). Desktop 1366×768: regressão útil conforme «Como validar» da issue.
- Casos de borda: fechar no passo 1 vs. voltar nos passos 2–3 (labels distintos se a issue/UX o exigirem).

## 11. Riscos e rollback

| Risco | Probabilidade | Impacto | Mitigação |
| ----- | ------------- | ------- | --------- |
| Label genérico demais («Botão») passar no dump sem ser útil | média | médio | Usar os significados da issue; revisão de copy |
| Controlo custom (`GestureDetector`) escapar ao teste de `IconButton` | média | médio | Cobrir Semantics na árvore, não só o tipo IconButton |
| Strings em falta num locale | baixa | alto | Gate i18n / teste AC-O3 |

- Rollback: remover tooltips/labels e chaves ARB desta fatia.
- Critério para abortar: regressão visual grave ou ação de toque alterada.

## 12. Perguntas em aberto

| Pergunta | Bloqueante? | Dono | Prazo |
| -------- | ----------- | ---- | ----- |
| Texto exacto do «+» central: «Nova viagem», «Ações rápidas» ou a formulação composta da issue? | não | produto / copy | na implementação |
| Fechar (passo 1) e Voltar (passos 2+) são duas chaves ARB ou uma só com valor contextual? | não | Developer | na implementação |
| Contadores Adultos/Crianças: labels distintos («Diminuir adultos», …) ou genéricos («Diminuir» / «Aumentar») com contexto do grupo? | não | a11y / produto | na implementação |
| O AC-D1 cobre só os ecrãs desta issue ou qualquer `IconButton` do app? (issue sugere suíte que falha sem nome; escopo da issue é Início + wizard) | não | Developer | na implementação do teste |
| Incluir passo 4 (chips / «Criar viagem») se surgirem botões só de ícone aí, ou fica para task de acompanhamento? | não | QA | se o dump do passo 4 mostrar label vazio |

## 13. Resultado

No Início (convidado) e no assistente de nova viagem (passos 1–3), nenhum botão só de ícone fica com label vazio na árvore de semantics em pt-BR, en e es.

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
