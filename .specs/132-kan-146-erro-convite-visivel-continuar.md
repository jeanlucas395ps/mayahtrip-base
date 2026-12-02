# [QA][app-v2] Erro de e-mail do convite visível acima de «Continuar» (KAN-146)

- Slug: `kan-146-erro-convite-visivel-continuar`
- Status: `rascunho`
- Data: 2026-12-02
- Última atualização: 2026-12-02
- Responsável: Developer MayahTrip
- Repositório: `mayahtrip-app`
- Docs relacionados: `.docs/QA.md`, `.docs/DESIGN_SYSTEM.md`, `.docs/BUSINESS/14-nova-viagem.md` (Passo 3 — convite por e-mail; rodapé com «Continuar»), `.docs/DESIGN.md`
- Specs relacionadas: `kan-123-email-invalido-convidar` (`121-kan-123-email-invalido-convidar.md`), `kan-142-criar-viagem-overlay-chips` (`115-kan-142-criar-viagem-overlay-chips.md`), `nova-viagem` (`016-nova-viagem.md`), `layout-nova-viagem` (`078-layout-nova-viagem.md`); irmãs desta fila: `kan-144-remover-cidade-nome-acessivel`, `kan-145-strings-hardcoded-gen-l10n`
- ADRs relacionados: nenhum
- Issue: [KAN-146](https://mayahtripdev.atlassian.net/browse/KAN-146) · épico [KAN-7](https://mayahtripdev.atlassian.net/browse/KAN-7)

## 1. Contexto

**Problema:** em 390×844, no passo 3 do assistente Nova viagem, a mensagem de erro do convite por e-mail fica atrás do botão fixo «Continuar» até a tela rolar. Achado na validação da KAN-123 (comentário 10170).

**Fato:** a KAN-123 especifica o **conteúdo** e a exibição do erro (inválido / duplicado / limite); esta fatia cobre a **visibilidade espacial** face ao CTA fixo do rodapé. O padrão de correção aceite na KAN-142 (passo 4 vs «Criar viagem») é padding inferior ou scroll automático.

**Quem sente:** quem adiciona e-mail inválido/duplicado no telemóvel e não vê o feedback sem rolar manualmente.

## 2. Necessidade de negócio

O feedback de erro do convite só é útil se estiver legível sem gesto extra. Sem o ajuste, o caminho de erro da KAN-123 falha na prática no frame móvel alvo do QA.

## 3. Objetivo e resultado observável

Em 390×844, quando a mensagem de erro do convite aparece no passo 3, ela fica **visível acima** do botão fixo «Continuar» — por scroll automático e/ou padding inferior — no mesmo espírito da KAN-142.

## 4. Usuários e permissões

| Persona/papel | O que pode fazer | Restrições |
| ------------- | ---------------- | ---------- |
| Convidado / autenticado no passo 3 | Ver o erro de convite sem o CTA o tapar | Campo opcional; regras de `kan-123-email-invalido-convidar` |
| QA | Reproduzir erro + confirmar visibilidade | staging `web.mayahtrip.com`, 390×844 |

## 5. Escopo

### 5.1 Dentro do escopo

- Passo 3 do assistente Nova viagem (`mayahtrip-app`): área da mensagem de erro do campo «E-mail de quem vai junto» / «Convidar alguém agora» vs. botão fixo **«Continuar»**.
- Viewport **390×844**: a mensagem de erro fica visível acima do botão — **scroll automático** ao mostrar o erro **ou** **padding inferior** suficiente (qualquer das duas, como na KAN-142 / issue).
- Não alterar textos de erro, validação nem estilo de borda já cobertos por `kan-123-email-invalido-convidar`.

### 5.2 Fora de escopo

- Redefinir mensagens, validadores ou casos inválido/duplicado/limite (`kan-123-email-invalido-convidar`).
- Passo 4 / overlay de chips (`kan-142-criar-viagem-overlay-chips`) — só referência de padrão.
- Specs irmãs: `kan-144-remover-cidade-nome-acessivel`, `kan-145-strings-hardcoded-gen-l10n`.
- Redesign do layout do passo 3 além do respiro/scroll sob o CTA.
- Exigir viewport 360×740 nesta issue (não citado no Esperado) — ver perguntas.

## 6. Comportamento esperado

1. Utilizador no passo 3 dispara um erro de convite (ex.: e-mail inválido + «+»), conforme `kan-123-email-invalido-convidar`.
2. A mensagem de erro torna-se visível **acima** da área do botão fixo «Continuar», sem depender de o utilizador rolar manualmente primeiro.
3. Cumprimento via **scroll automático** para a mensagem e/ou **padding inferior** na área scrollável igual (ou ≥) à altura do rodapé/CTA — ambas aceites pela issue («como na KAN-142»).
4. O botão «Continuar» permanece visível e tocável; o estado activo/desactivo do passo não muda nesta fatia.
5. Estados de sucesso (chip criado) e demais regras do passo 3 não mudam.

## 7. Critérios de aceite

### Obrigatórios (AC-O)

Derivados só do «Esperado» da issue KAN-146.

- [ ] **AC-O1** — Dado o passo 3 do assistente Nova viagem em viewport 390×844, quando a mensagem de erro do convite por e-mail é mostrada (ex.: após «+» com e-mail inválido), então a mensagem fica visível acima do botão fixo «Continuar» (não fica escondida sob o CTA), mediante scroll automático e/ou padding inferior; verificado por inspeção visual / print sem scroll manual prévio do utilizador; ambiente: staging `web.mayahtrip.com`, viewport 390×844.

### Desejáveis (AC-D)

- não se aplica — a issue não define AC-D.

## 8. Premissas e decisões

| ID  | Tipo     | Descrição | Dono | Validação |
| --- | -------- | --------- | ---- | --------- |
| P-1 | premissa | O botão «Continuar» permanece fixo no rodapé (`BUSINESS/14`); a correção é no conteúdo/scroll, não remover o fixo. | produto | inspeção |
| P-2 | premissa | A mensagem de erro já existe quando `kan-123-email-invalido-convidar` estiver entregue; esta fatia assume que o erro **aparece** e corrige só a visibilidade. | produto | dependência KAN-123 |
| D-1 | decisão | Cumprir AC-O1 com scroll automático **ou** padding inferior (ou ambos) — alinhado à KAN-142 / texto da issue. | Developer | AC-O1 |
| D-2 | decisão | Viewport obrigatório desta issue: 390×844. | issue | AC-O1 |

## 9. Impactos

| Área                   | Impacto |
| ---------------------- | ------- |
| Arquitetura/contratos  | nenhum |
| Dados                  | nenhum |
| UI/UX e acessibilidade | Padding/scroll no passo 3; hit-target do CTA preservado |
| Segurança              | nenhum |
| Observabilidade        | nenhum |

## 10. Plano de testes

- Widget/unitário: se houver harness do wizard, assert de que o erro não intersecta a hitbox do «Continuar» após mostrar erro.
- Integração: não se aplica.
- Manual 390×844 em `web.mayahtrip.com`: passo 3 → «abc» + «+» → confirmar mensagem visível acima de «Continuar» sem scroll manual; repetir com duplicado se útil.
- Casos de borda: teclado virtual aberto (se aplicável no web); vários chips de e-mail já na lista + erro.

## 11. Riscos e rollback

| Risco | Probabilidade | Impacto | Mitigação |
| ----- | ------------- | ------- | --------- |
| Padding excessivo empurra conteúdo demais | média | baixo | medir pela altura do rodapé; comparar com layout-nova-viagem |
| Fix assume KAN-123 ainda sem mensagem | média | médio | implementar após ou com a mensagem de erro já presente |
| Scroll automático conflita com foco do campo | baixa | médio | preferir padding se o scroll for agressivo |

- Rollback: reverter ajuste de padding/scroll do passo 3.
- Critério para abortar: «Continuar» deixa de ser visível/tocável ou a mensagem de erro deixa de aparecer (regressão KAN-123).

## 12. Perguntas em aberto

| Pergunta | Bloqueante? | Dono | Prazo |
| -------- | ----------- | ---- | ----- |
| Preferir só padding (como opção da KAN-142), só `Scrollable.ensureVisible`, ou ambos? | não | Developer / design | na implementação |
| Incluir 360×740 nesta validação (KAN-142 tinha; esta issue só cita 390×844)? | não | QA | se reproduzir no mesmo build |
| A dependência de implementação da KAN-123 é estrita (merge antes) ou pode ir no mesmo PR do app? | não | Developer | planeamento no mayahtrip-app |

## 13. Resultado

Em 390×844, a mensagem de erro do convite no passo 3 fica visível acima do «Continuar» fixo, por scroll automático ou padding inferior, no padrão da KAN-142.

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
