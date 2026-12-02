# [QA][app] Botão fixo «Criar viagem» não sobrepõe chips do passo 4 (KAN-142)

- Slug: `kan-142-criar-viagem-overlay-chips`
- Status: `rascunho`
- Data: 2026-12-02
- Última atualização: 2026-12-02
- Responsável: Developer MayahTrip
- Repositório: `mayahtrip-app`
- Docs relacionados: `.docs/QA.md`, `.docs/DESIGN_SYSTEM.md`, `.docs/BUSINESS/14-nova-viagem.md`, `.docs/DESIGN.md`
- Specs relacionadas: `nova-viagem` (`016-nova-viagem.md`), `layout-nova-viagem` (`078-layout-nova-viagem.md`); irmãs desta fila: `kan-133-deploy-atomico`, `kan-116-rotulos-botoes-icone`
- ADRs relacionados: nenhum
- Issue: [KAN-142](https://mayahtripdev.atlassian.net/browse/KAN-142) · épico [KAN-7](https://mayahtripdev.atlassian.net/browse/KAN-7)

## 1. Contexto

**Problema:** no viewport 390×844, no passo 4 do fluxo de criação de viagem, o botão fixo «Criar viagem» cobre o chip «Gastronomia». Um toque no chip dispara a criação da viagem em vez de selecionar o interesse.

**Fato:** achado na validação da KAN-124 (comentário 10142), build `v=20261201210128` em `web.mayahtrip.com`.

**Quem sente:** quem cria viagem no telemóvel (frame 390×844 / 360×740) e tenta marcar interesses no passo 4 («O que não pode faltar?»).

Referências de comportamento e layout: `016-nova-viagem.md` (passo 4: chips Gastronomia, História e cultura, Vida noturna, Compras, Natureza, Arte; rodapé com botão lima «Criar viagem»), `078-layout-nova-viagem.md`.

## 2. Necessidade de negócio

Corrigir o conflito de hit-target entre o CTA fixo e a lista de chips para o utilizador conseguir selecionar interesses sem criar a viagem por engano. Sem o ajuste, o passo 4 fica inutilizável no frame móvel alvo do QA.

## 3. Objetivo e resultado observável

Em 390×844 e 360×740, nenhum chip do passo 4 fica coberto pelo botão fixo; tocar em «Gastronomia» (e nos demais chips) só alterna a seleção; o botão «Criar viagem» continua visível e funcional.

## 4. Usuários e permissões

| Persona/papel | O que pode fazer | Restrições |
| ------------- | ---------------- | ---------- |
| Conta autenticada / fluxo que já pode criar viagem | Completar o passo 4, selecionar chips de interesse e tocar «Criar viagem» | Permissões iguais a `nova-viagem` / `modo-convidado`; esta fatia não libera permissão |
| Convidado | Só o que `nova-viagem` e `modo-convidado` já permitem | Sem mudança de muro |

## 5. Escopo

### 5.1 Dentro do escopo

- Passo 4 do assistente de nova viagem (`mayahtrip-app`): área de chips «O que não pode faltar?» (incl. «Gastronomia» e restantes) vs. botão fixo «Criar viagem».
- Em viewports **390×844** e **360×740**: nenhum chip fica coberto pelo botão fixo — a lista ganha padding inferior igual à altura do botão **ou** rola acima dele (qualquer das duas soluções que cumpra os AC-O).
- Toque no chip só alterna seleção; não dispara criação.
- Botão «Criar viagem» permanece visível e funcional.

### 5.2 Fora de escopo

- Mudar o fluxo, textos de regra, opções do passo 4 ou a geração da viagem (`016-nova-viagem.md`).
- Redesign completo do layout além do necessário para remover a sobreposição (`078-layout-nova-viagem.md` permanece a referência visual, salvo o respiro sob o CTA).
- Specs irmãs: `kan-133-deploy-atomico`, `kan-116-rotulos-botoes-icone`.
- Outros passos do wizard e outras telas.

## 6. Comportamento esperado

1. Utilizador abre nova viagem e avança até o passo 4 («Como quer começar?») com «Roteiro sugerido» (ou estado em que os chips de interesse estão visíveis).
2. A lista/área dos chips é rolável ou tem padding inferior suficiente para que o último chip (incl. «Gastronomia» na ordem atual) fique acima da área tocável do botão fixo «Criar viagem».
3. Toque em «Gastronomia» (e em cada chip) apenas alterna a seleção do interesse.
4. Toque em «Criar viagem» (na área do botão) inicia a criação como hoje.

Estados de erro/vazio/permissão do wizard não mudam nesta fatia.

## 7. Critérios de aceite

### Obrigatórios (AC-O)

- [ ] **AC-O1** — Dado o passo 4 aberto em 390×844 e em 360×740, quando a lista de chips de interesse é vista (com scroll se necessário), então nenhum chip fica coberto pelo botão fixo «Criar viagem» (padding inferior ≥ altura do botão ou conteúdo rola acima dele); verificado por inspeção visual / print em `web.mayahtrip.com` nos dois viewports.

- [ ] **AC-O2** — Dado o passo 4 em 390×844, quando o utilizador toca em «Gastronomia», então apenas a seleção do chip alterna e a criação da viagem **não** é disparada; verificado por toque manual (e, se útil, dump de estado) no fluxo até ao passo 4.

- [ ] **AC-O3** — Dado o passo 4 válido, quando o utilizador toca no botão «Criar viagem», então o botão está visível e a criação segue o comportamento já especificado em `nova-viagem`; verificado por toque manual até à tela de geração / resultado.

### Desejáveis (AC-D)

- não se aplica — a issue não define AC-D.

## 8. Premissas e decisões

| ID  | Tipo     | Descrição | Dono | Validação |
| --- | -------- | --------- | ---- | --------- |
| P-1 | premissa | O botão «Criar viagem» permanece fixo no rodapé (como em `016-nova-viagem.md`); a correção é no conteúdo/lista, não remover o fixo. | produto | inspeção |
| D-1 | decisão | Cumprir AC-O1 com padding inferior igual à altura do botão **ou** scroll acima dele — ambas aceites pela issue. | Developer | AC-O1 |
| D-2 | decisão | Viewports de verificação: 390×844 e 360×740 (issue); desktop 1366×768 não é requisito desta issue. | QA | issue KAN-142 |

## 9. Impactos

| Área                   | Impacto |
| ---------------------- | ------- |
| Arquitetura/contratos  | nenhum |
| Dados                  | nenhum |
| UI/UX e acessibilidade | Hit-targets do passo 4; possível padding/scroll extra sob chips |
| Segurança              | nenhum |
| Observabilidade        | nenhum |

## 10. Plano de testes

- Widget/unitário: teste de layout/hit-test do passo 4 se o repo já tiver harness do wizard; caso contrário, manual.
- Integração: não se aplica.
- Manual no frame 390×844 (e 360×740): abrir nova viagem → passo 4 → tocar cada chip (incl. o último) → confirmar seleção; depois tocar «Criar viagem».
- Casos de borda: conteúdo longo do passo 4 (comunidade / mais de 14 dias) se os chips ainda forem alcançáveis sob o CTA.

## 11. Riscos e rollback

| Risco | Probabilidade | Impacto | Mitigação |
| ----- | ------------- | ------- | --------- |
| Padding excessivo altera o enquadramento vs. print do layout | média | baixo | manter CTA visível; comparar com `078` sem regressão grave |
| Fix só em 390 e falha em 360 | média | médio | AC-O1 cobre os dois viewports |

- Rollback: reverter o ajuste de padding/scroll no widget do passo 4.
- Critério para abortar: «Criar viagem» deixa de ser visível ou tocável (viola AC-O3).

## 12. Perguntas em aberto

| Pergunta | Bloqueante? | Dono | Prazo |
| -------- | ----------- | ---- | ----- |
| Preferir padding fixo igual à altura do botão ou apenas `SafeArea`/scroll com `padding` dinâmico medido do CTA? | não | Developer / design | na implementação |
| O chip «Gastronomia» é sempre o último na ordem visual, ou a ordem pode mudar com locale/seleção? | não | produto | se a ordem mudar, revalidar AC-O1 no último chip |
| O link «Fale com a Maya» sob o CTA também invade chips e precisa do mesmo respiro? | não | QA | só se reproduzir no mesmo build |

## 13. Resultado

No passo 4, em 390×844 e 360×740, todos os chips de interesse são tocáveis sem disparar «Criar viagem», e o botão fixo continua visível e funcional.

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
