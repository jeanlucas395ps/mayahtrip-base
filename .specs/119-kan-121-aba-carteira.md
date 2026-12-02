# [QA][app-v2] Renomear a aba «Viagens» da barra inferior para «Carteira» (KAN-121)

- Slug: `kan-121-aba-carteira`
- Status: `rascunho`
- Data: 2026-12-02
- Última atualização: 2026-12-02
- Responsável: Developer MayahTrip
- Repositório: `mayahtrip-app`
- Docs relacionados: `.docs/PRD.md` (§Identidade / barra inferior), `.docs/BUSINESS/BUSINESS.md` (§Barra inferior), `.docs/BUSINESS/15-carteira-de-viagens.md`, `.docs/DESIGN_SYSTEM.md`, `.docs/QA.md`
- Specs relacionadas: `carteira` (`017-carteira.md`), `layout-carteira` (`079-layout-carteira.md`); irmãs desta fila: `kan-128-cartoes-resultado-busca`, `kan-120-circle-flags-destinos`, `kan-122-contador-adultos-criancas`, `kan-123-email-invalido-convidar`
- ADRs relacionados: nenhum
- Issue: [KAN-121](https://mayahtripdev.atlassian.net/browse/KAN-121) · épico [KAN-7](https://mayahtripdev.atlassian.net/browse/KAN-7)

## 1. Contexto

**Problema:** a barra inferior mostra Início · Explorar · + · **Viagens** · Perfil, enquanto PRD §Identidade, `BUSINESS.md` §Barra inferior e DESIGN definem Início · Explorar · + · **Carteira** · Perfil. O título do ecrã já é «Carteira de viagens».

**Impacto:** inconsistência de nomenclatura (documentação, Maya e notificações referem «Carteira»).

**Hipótese (não bloqueante):** chave ARB da aba com valor «Viagens».

Evidências QA: `31-guest-viagens.png`, `02-guest-after-click.png`.

## 2. Necessidade de negócio

Alinhar o rótulo da navegação raiz ao nome do produto («Carteira»), evitando divergência entre barra, ecrã e docs.

## 3. Objetivo e resultado observável

O 4º item da barra inferior lê-se «Carteira» em pt-BR (equivalentes en/es no `gen_l10n`). O título do ecrã («Carteira de viagens») **não** muda nesta fatia.

## 4. Usuários e permissões

| Persona/papel | O que pode fazer | Restrições |
| ------------- | ---------------- | ---------- |
| Convidado / autenticado | Ler o rótulo «Carteira» na barra | Mesmas regras das telas raiz |
| QA | Print da barra em staging | 390×844 e 1366×768 |

## 5. Escopo

### 5.1 Dentro do escopo

- Rótulo da **4ª aba** da barra inferior em **pt-BR**, **en** e **es** (valores no ARB / `gen_l10n`).
- Garantir que o valor pt-BR é «Carteira» (não «Viagens»).

### 5.2 Fora de escopo

- Mudar o **nome/título do ecrã** («Carteira de viagens» permanece).
- Ícone, ordem ou comportamento de navegação da barra.
- Specs irmãs: `kan-128-cartoes-resultado-busca`, `kan-120-circle-flags-destinos`, `kan-122-contador-adultos-criancas`, `kan-123-email-invalido-convidar`.

## 6. Comportamento esperado

1. Em qualquer tela raiz, a barra inferior exibe: Início · Explorar · + · **Carteira** · Perfil.
2. Em en e es, o 4º item usa a string localizada equivalente (não «Viagens» / tradução de «Trips» se a chave ainda apontar para o valor antigo).
3. Tocar na aba continua a abrir a Carteira; título interno do ecrã inalterado.

## 7. Critérios de aceite

### Obrigatórios (AC-O)

- [ ] **AC-O1** — Dado qualquer tela raiz, quando se lê a barra inferior, então o 4º item é «Carteira»; verificado por print; ambiente: staging `web.mayahtrip.com`, viewport 390×844, pt-BR.

### Desejáveis (AC-D)

- não se aplica — a issue não define AC-D.

### Como validar (issue)

- Percorrer AC-O; AC-D N/A.
- Aprovação só se AC-O passarem.
- Ambientes: `web.mayahtrip.com` (390×844 e 1366×768) e, quando houver build de loja, iOS/Android.

## 8. Premissas e decisões

| ID  | Tipo     | Descrição | Dono | Validação |
| --- | -------- | --------- | ---- | --------- |
| D-1 | decisão | Rótulo da aba = «Carteira» (pt-BR), alinhado a BUSINESS/PRD; não «Viagens». | produto | AC-O1 |
| D-2 | decisão | Título do ecrã não muda nesta issue. | produto | issue |
| D-3 | decisão | Strings só via `gen_l10n` (pt-BR, en, es). | design system | ARB |

## 9. Impactos

| Área                   | Impacto |
| ---------------------- | ------- |
| Arquitetura/contratos  | nenhum |
| Dados                  | nenhum |
| UI/UX e acessibilidade | Rótulo/semantics da 4ª aba |
| Segurança              | nenhum |
| Observabilidade        | nenhum |

## 10. Plano de testes

- Widget/unitário: snapshot/semantics da barra com locale pt-BR → «Carteira»; smoke en/es.
- Integração: não se aplica.
- Manual 390×844: Início como convidado → ler 4º item (AC-O1); desktop 1366×768.
- Casos de borda: locale en/es; leitor de tela anuncia o novo rótulo.

## 11. Riscos e rollback

| Risco | Probabilidade | Impacto | Mitigação |
| ----- | ------------- | ------- | --------- |
| Outra chave ARB ainda mostrar «Viagens» noutro sítio da barra | baixa | baixo | grep ARB / dump semantics |
| Copy en/es ambígua («Wallet» vs «Trips») | média | baixo | ver perguntas; alinhar a glossário |

- Rollback: restaurar valores ARB anteriores.
- Critério para abortar: navegação da aba quebrada (fora do esperado desta fatia).

## 12. Perguntas em aberto

| Pergunta | Bloqueante? | Dono | Prazo |
| -------- | ----------- | ---- | ----- |
| Equivalentes en/es oficiais para a aba (ex.: “Wallet” / “Cartera” vs. outra forma do glossário)? | não | copy / produto | na implementação ARB |
| Há strings de onboarding/Maya que ainda digam «aba Viagens» e devam alinhar na mesma PR de app? | não | QA | se aparecer no mesmo ciclo |

## 13. Resultado

Na barra inferior, o 4º item é «Carteira» em pt-BR (com equivalentes en/es), alinhado a BUSINESS/PRD, sem alterar o título do ecrã.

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
