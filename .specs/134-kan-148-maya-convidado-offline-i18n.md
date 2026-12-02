# [QA][app-v2] Maya do convidado: cabeçalho Offline falso e chips/campo em pt (KAN-148)

- Slug: `kan-148-maya-convidado-offline-i18n`
- Status: `rascunho`
- Data: 2026-12-02
- Última atualização: 2026-12-02
- Responsável: Developer MayahTrip
- Repositório: `mayahtrip-app`
- Docs relacionados: `.docs/BUSINESS/04-modo-convidado.md`, `.docs/BUSINESS/27-maya.md`, `.docs/QA.md`, `.docs/DESIGN.md`, `.docs/DESIGN_SYSTEM.md`
- Specs relacionadas: base `kan-127-maya-convidado` (`126-kan-127-maya-convidado.md`); irmã desta fila: `kan-147-views-em-alta-semanal`
- ADRs relacionados: nenhum
- Issue: [KAN-148](https://mayahtripdev.atlassian.net/browse/KAN-148) · épico [KAN-7](https://mayahtripdev.atlassian.net/browse/KAN-7)
- Dependência: comportamento guest da KAN-127 (`126-kan-127-maya-convidado.md`); esta fatia corrige regressões de cabeçalho e i18n achadas no QA

## 1. Contexto

**Problema:** na validação da KAN-127 (comentário QA 10187, app `711e286`), o convidado vê o cabeçalho «Offline · sem conexão com a Maya» **mesmo com rede**. Além disso, com o app em **en** ou **es**, chips de sugestão e placeholder do campo da Maya continuam em **pt**.

**Impacto:** o convidado pensa que a Maya está offline quando o único bloqueio é a falta de conta; em en/es a UI mistura idiomas.

**Fatos:**

1. KAN-127 já define: com sessão guest e rede, resposta **local** a pedir login — não o erro genérico nem estado offline falso.
2. BUSINESS/27: cabeçalho mostra ponto verde «Online»; offline só quando não há rede; chips/placeholder seguem o idioma da UI via ARB.
3. Achado QA: cabeçalho offline com rede; strings de chips/campo não passam pelo gen_l10n nos locales en/es.

## 2. Necessidade de negócio

Fechar os bugs de QA da Maya guest para o lote 4 do KAN-7: o cabeçalho deve reflectir a **conectividade real**, e as strings da Maya devem seguir o idioma activo.

## 3. Objetivo e resultado observável

Como convidado **com rede**, o cabeçalho **não** mostra «Offline · sem conexão com a Maya» (só a resposta local de login ao enviar); **sem rede**, o offline continua. Chips e placeholder estão traduzidos em `pt`, `pt_BR`, `en` e `es` via ARB. Testes de widget cobrem os dois casos.

## 4. Usuários e permissões

| Persona/papel | O que pode fazer | Restrições |
| ------------- | ---------------- | ---------- |
| Convidado com rede | Ver cabeçalho online / sem copy offline; enviar chip/texto → resposta local de login (KAN-127) | Sem chamada à IA |
| Convidado offline | Ver estado offline no cabeçalho; erro de rede distinto (KAN-127 AC-O2) | — |
| Conta autenticada | Fora do núcleo (regressão: Maya autenticada não quebra) | — |
| QA | Widget + print | 390×844; locales pt / pt_BR / en / es |

## 5. Escopo

### 5.1 Dentro do escopo

- **Somente app** (`mayahtrip-app`):
  1. Cabeçalho da Maya reflecte o **estado real de conexão**: com rede, o convidado **não** vê «Offline · sem conexão com a Maya»; sem rede, o estado offline **continua**.
  2. Chips de sugestão e placeholder do campo da Maya traduzidos em **`pt`**, **`pt_BR`**, **`en`** e **`es`** via **ARB** / `gen_l10n`.
  3. Testes de **widget** cobrindo (1) e (2).

### 5.2 Fora de escopo

- Redefinir a mensagem local de login ou o botão → login (já KAN-127 / `kan-127-maya-convidado`).
- Qualidade da IA / cotas Free-PRO.
- Spec irmã: `kan-147-views-em-alta-semanal`.
- Traduzir todas as outras strings da Maya além de chips + placeholder (salvo se partilharem a mesma chave hardcoded).

## 6. Comportamento esperado

1. Convidado abre a Maya **com conectividade**:
   - cabeçalho **não** exibe «Offline · sem conexão com a Maya» (nem equivalente localizado de offline);
   - estado visual alinhado a «Online» / conectado (BUSINESS/27);
   - ao enviar chip/texto: continua a resposta **local** a pedir login (KAN-127) — isto **não** é tratado como offline.
2. Convidado abre a Maya **sem rede**:
   - cabeçalho mostra o estado **offline** («Offline · sem conexão com a Maya» ou string ARB equivalente);
   - envio segue a mensagem de rede da KAN-127 (distinta, com «Tentar de novo» quando aplicável).
3. Com locale `en` ou `es` (e `pt` / `pt_BR`):
   - textos dos **chips** de sugestão e o **placeholder** do campo vêm do ARB no idioma activo — **não** ficam grudados em português se a UI estiver em en/es.
4. Conta autenticada: sem regressão do cabeçalho online/offline.

## 7. Critérios de aceite

### Obrigatórios (AC-O)

- [ ] **AC-O1** — Dado convidado **com rede** e a Maya aberta, quando o cabeçalho é renderizado, então **não** aparece «Offline · sem conexão com a Maya» (o convidado só recebe a resposta genérica local de login ao enviar); verificado por teste de widget + print; ambiente: staging `web.mayahtrip.com`, viewport 390×844.

- [ ] **AC-O2** — Dado convidado **sem rede** e a Maya aberta, quando o cabeçalho é renderizado, então o estado **offline** continua visível; verificado por teste de widget (simulação offline) + print; ambiente: staging / widget.

- [ ] **AC-O3** — Dado o app nos locales `pt`, `pt_BR`, `en` e `es`, quando a Maya do convidado mostra chips e o campo de texto, então chips de sugestão e placeholder estão **traduzidos** via ARB no idioma activo (não permanecem em pt quando a UI é en/es); verificado por teste de widget por locale; ambiente: widget / staging.

### Desejáveis (AC-D)

- não se aplica — a issue não define AC-D.

### Como validar (issue)

- Percorrer cada AC-O (PASS/FAIL + evidência); AC-D N/A.
- Aprovação só se todos os AC-O passarem.
- Ambientes: `web.mayahtrip.com` (390×844 e 1366×768) e builds de loja quando existirem.

## 8. Premissas e decisões

| ID  | Tipo     | Descrição | Dono | Validação |
| --- | -------- | --------- | ---- | --------- |
| D-1 | decisão | Cabeçalho reflecte conectividade real; guest com rede ≠ offline (mesmo sem usar IA). | issue KAN-148 / QA | AC-O1 / AC-O2 |
| D-2 | decisão | Chips e placeholder da Maya via ARB em `pt`, `pt_BR`, `en`, `es`. | issue KAN-148 | AC-O3 |
| P-1 | premissa | A KAN-127 permanece a fonte do texto local de login e do botão → login; esta fatia não os reescreve. | app | regressão KAN-127 |
| P-2 | premissa | `AGENTS.md` lista `pt-BR` / `en` / `es` como idiomas de produto; a issue pede também `pt` — incluir ficheiro ARB `pt` se o projecto já o tiver ou alinhar `pt`→`pt_BR` na implementação sem inventar locale novo fora do gen_l10n. | app / i18n | AC-O3 + pergunta |

## 9. Impactos

| Área                   | Impacto |
| ---------------------- | ------- |
| Arquitetura/contratos  | nenhum na API; só detecção de rede no cliente |
| Dados                  | nenhum |
| UI/UX e acessibilidade | cabeçalho Online/Offline correcto; strings ARB |
| Segurança              | nenhum |
| Observabilidade        | opcional: log de estado de rede na Maya (não exigido) |

## 10. Plano de testes

- Widget: guest + `connectivity = online` → cabeçalho sem copy offline; guest + offline → copy offline presente.
- Widget i18n: pump da Maya com `en` e `es` → assert chips/placeholder ≠ strings pt hardcoded; `pt` / `pt_BR` cobertos.
- Manual 390×844: guest com rede → print cabeçalho; DevTools offline → print; trocar idioma en/es → print chips/campo.
- Casos de borda: transição online→offline com a folha aberta; utilizador autenticado online.

## 11. Riscos e rollback

| Risco | Probabilidade | Impacto | Mitigação |
| ----- | ------------- | ------- | --------- |
| Tratar «sem sessão» como offline | alta (bug actual) | alto | separar flags `isGuest` vs `isOffline` |
| ARB incompleto em `pt` vs `pt_BR` | média | baixo | P-2; fallback documentado |
| Regressão da resposta local KAN-127 | baixa | alto | manter testes da 126 |

- Rollback: reverter o ramo de cabeçalho/i18n da Maya guest.
- Critério para abortar: Maya autenticada deixa de mostrar offline real.

## 12. Perguntas em aberto

| Pergunta | Bloqueante? | Dono | Prazo |
| -------- | ----------- | ---- | ----- |
| Locale `pt` é ficheiro ARB aparte ou alias de `pt_BR` no app actual? | não | app / i18n | implementação |
| Copy exacta en/es de «Offline · sem conexão com a Maya» já existe no ARB ou cria-se nesta task? | não | copy / app | ARB no PR |

## 13. Resultado

Como convidado, o cabeçalho da Maya reflecte a rede real (sem «Offline» com conexão) e chips/placeholder seguem o idioma da UI via ARB.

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
