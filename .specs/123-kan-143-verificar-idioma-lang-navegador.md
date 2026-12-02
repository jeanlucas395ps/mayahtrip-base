# [QA][app] Verificar: troca de idioma (?lang e idioma do navegador) no build web (KAN-143)

- Slug: `kan-143-verificar-idioma-lang-navegador`
- Status: `rascunho`
- Data: 2026-12-02
- Última atualização: 2026-12-02
- Responsável: Developer MayahTrip
- Repositório: `mayahtrip-app`
- Docs relacionados: `.docs/BUSINESS/BUSINESS.md` (§4.2), `.docs/BUSINESS/35-idioma-e-moeda.md`, `.docs/BUSINESS/01-login.md`, `.docs/QA.md`, `.docs/AGENTS.md` (três idiomas: pt-BR, en, es)
- Specs relacionadas: `idioma-moeda` / `layout-idioma-moeda` (`102-layout-idioma-moeda.md`); irmãs desta fila: `kan-125-folha-crie-sua-conta`, `kan-131-notificacao-boas-vindas-convidado`
- ADRs relacionados: nenhum
- Issue: [KAN-143](https://mayahtripdev.atlassian.net/browse/KAN-143) · épico [KAN-7](https://mayahtripdev.atlassian.net/browse/KAN-7)
- Tipo: **VERIFICAÇÃO** — a correção de código só entra se a verificação confirmar o bug

## 1. Contexto

**Problema:** na validação da KAN-126 (comentário 10141), no build web `v=20261201210128`, nem `?lang=en` / `?lang=es` nem o idioma do navegador alteraram o idioma; o app ficou em `pt-BR`. Na validação da KAN-117, num build anterior, `?lang=en` / `?lang=es` trocavam o idioma na tela de login. Pode ser regressão dos merges recentes (KAN-126 / KAN-124) ou diferença de tela. **Não está confirmado como bug.**

**Fatos:**

1. Build suspeito: `20261201210128` (web).
2. Observação QA: `?lang` e idioma do navegador não mudaram a UI; ficou `pt-BR`.
3. Observação anterior (KAN-117): `?lang=en`/`es` funcionava na tela de login.

**Hipótese (não bloqueante):** regressão de i18n no boot web (resolução de locale a partir da query / `PlatformDispatcher`) ou o teste da KAN-126 ter sido noutra superfície (ex.: boas-vindas / Início) onde o locale não era aplicado.

**Quem sente:** QA e quem valida builds web com query ou browser em en/es; risco de falso positivo de regressão e de UI presa em pt-BR para visitantes internacionais.

## 2. Necessidade de negócio

Antes de gastar ciclo de correção, **confirmar** se a seleção de idioma por `?lang` e por idioma do navegador ainda funciona no build web atual e **documentar** o comportamento esperado. Só então, se for regressão, restaurar en/es na login e na boas-vindas (e o browser na primeira visita).

## 3. Objetivo e resultado observável

1. Procedimento de verificação reproduzível (query `?lang` + idioma do navegador) documentado e executado no build web de staging.
2. Resultado da verificação registado na issue/spec (PASS = comportamento esperado; FAIL = bug confirmado).
3. **Se e só se** o bug for confirmado: correção no `mayahtrip-app` que faça passar os AC-O2 e AC-O3 abaixo. Se a verificação não confirmar o bug, **não há implementação** nesta fatia.

## 4. Usuários e permissões

| Persona/papel | O que pode fazer | Restrições |
| ------------- | ---------------- | ---------- |
| Visitante sem sessão (login / abertura) | Ver UI no idioma resolvido por `?lang` ou navegador | Só `pt-BR`, `en`, `es` |
| Convidado / conta | Fora do foco desta verificação, salvo regressão na mesma resolução de locale | Preferência de perfil, se existir, prevalece sobre localização (`35`) — ver perguntas |
| QA / Playwright | Reproduzir passos e anexar evidência | Viewport e locale controlados no browser |

## 5. Escopo

### 5.1 Dentro do escopo

- **Verificação** no build web (staging `web.mayahtrip.com` ou o build apontado pela issue) da resolução de idioma:
  - parâmetro de URL `?lang=en` e `?lang=es` (e controlo `?lang=pt-BR` / sem param, se útil);
  - idioma do navegador `en` / `es` **sem** `?lang`, em **primeira visita** (sem preferência persistida de idioma).
- Superfícies citadas pelos AC-O: **tela de login** e **tela de boas-vindas** (abertura / pós-abertura sem sessão, conforme o fluxo actual).
- Documentar na task o comportamento esperado confirmado (AC-O1).
- **Somente se o bug for confirmado:** correção no app para restaurar AC-O2 e AC-O3.

### 5.2 Fora de escopo

- Implementação **preventiva** sem confirmação do bug.
- Alterar as regras de idioma/moeda do perfil (`35-idioma-e-moeda`) além do necessário para a regressão web.
- Novos locales (só `pt-BR`, `en`, `es`).
- Specs irmãs: `kan-125-folha-crie-sua-conta`, `kan-131-notificacao-boas-vindas-convidado`.
- Push, API i18n de catálogo, ou conteúdo de cópia além de provar que o locale activo mudou.

## 6. Comportamento esperado

### 6.1 Comportamento esperado a confirmar e documentar (AC-O1)

Com base na validação anterior (KAN-117) e nos AC-O da issue — a documentar formalmente após a verificação:

1. **`?lang`:** com `?lang=en` ou `?lang=es` na URL do build web, a UI da login (e, se aplicável, a de boas-vindas) aparece nesse idioma, não em `pt-BR`.
2. **Idioma do navegador:** na **primeira visita**, sem `?lang`, se o browser estiver em `en` ou `es`, a UI respeita esse idioma.
3. Idiomas suportados: apenas `pt-BR`, `en`, `es` (`.docs/AGENTS.md` / `BUSINESS` §4.2).

> Nota: `BUSINESS/35` fala em idioma por **localização** / “Minha localização” e fallback `pt-BR` sem permissão de localização; o papel exacto do **idioma do navegador** no web vs geolocalização não está fechado nos docs — ver perguntas em aberto. A verificação deve registar o que o build **faz** hoje e o que a issue exige (AC-O3).

### 6.2 Procedimento de reprodução (verificação)

**Ambiente:** build web de staging (URL base `https://web.mayahtrip.com` ou a do build sob teste); viewport 390×844; sem sessão; limpar storage/cookies do origin entre cenários de “primeira visita”.

**A — Query `?lang`**

1. Abrir URL limpa (sem `?lang`) → anotar idioma observado (baseline, tipicamente pt-BR).
2. Abrir a mesma base com `?lang=en` → anotar se login (textos: Continuar com Google / Entrar com e-mail / Explorar como convidado, etc.) está em inglês.
3. Repetir com `?lang=es`.
4. Se o fluxo mostrar tela de boas-vindas/abertura com copy localizada, repetir A2–A3 nessa superfície.

**B — Idioma do navegador (sem `?lang`)**

1. Limpar storage do origin (simular primeira visita).
2. Configurar o browser (ou Playwright `locale`) para `en` → abrir a URL **sem** `?lang` → anotar idioma da login/boas-vindas.
3. Repetir com `es`.
4. Controlo opcional: browser `pt-BR` → deve permanecer pt-BR.

**Critério de confirmação do bug**

- Bug **confirmado** se, no build actual, A2/A3 ou B2/B3 falharem (UI permanece pt-BR ou não reflecte en/es) nas superfícies AC-O2/AC-O3.
- Bug **não confirmado** se A e B passarem; documentar evidência e **encerrar sem correção de código**.

### 6.3 Correção esperada (só se bug confirmado)

Restaurar a resolução de locale no boot web de forma que:

- `?lang=en` / `?lang=es` apliquem en/es na login e na boas-vindas;
- na primeira visita sem `?lang`, o idioma do navegador en/es seja respeitado.

Não inventar precedências além do que a verificação e os docs fecharem; lacunas ficam em perguntas.

## 7. Critérios de aceite

### Obrigatórios (AC-O) — da issue

- [ ] **AC-O1** — Dado o build web sob teste, quando se executa o procedimento da §6.2, então o comportamento esperado da seleção de idioma (`?lang` e/ou idioma do navegador) está **confirmado e documentado** nesta task/spec (PASS/FAIL + evidência); verificado por relatório na issue + prints; ambiente: staging web.

- [ ] **AC-O2** — Dado bug confirmado (senão: N/A — sem implementação), quando se abre a login e a boas-vindas com `?lang=en` e com `?lang=es`, então a UI dessas telas exibe en e es respetivamente (não fica presa em pt-BR); verificado por print; ambiente: staging web, viewport 390×844.

- [ ] **AC-O3** — Dado bug confirmado (senão: N/A), primeira visita sem `?lang` e browser em `en` ou `es`, quando se abre o app web, então o idioma do navegador é respeitado; verificado por print / Playwright locale; ambiente: staging web.

### Desejáveis (AC-D)

- não se aplica — a issue não define AC-D.

### Como validar

- Percorrer AC-O1 sempre. AC-O2 e AC-O3 só aplicam se a verificação confirmar o bug; caso contrário marcar N/A com evidência de PASS na verificação.
- Aprovação: AC-O1 concluído; se bug confirmado, AC-O2 e AC-O3 PASS.

## 8. Premissas e decisões

| ID  | Tipo     | Descrição | Dono | Validação |
| --- | -------- | --------- | ---- | --------- |
| P-1 | premissa | A observação da KAN-117 (`?lang` na login) é o baseline de regressão para AC-O2. | QA | comentário / evidência KAN-117 |
| P-2 | premissa | “Primeira visita” = origin sem preferência de idioma persistida (storage limpo). | QA / app | procedimento §6.2 B |
| P-3 | premissa | Só três idiomas de UI: `pt-BR`, `en`, `es`. | produto | AGENTS / BUSINESS §4.2 |
| D-1 | decisão | Esta fatia é **verificação primeiro**; **implementação só se o bug for confirmado**. | produto / issue KAN-143 | AC-O1 → gate de AC-O2/O3 |
| D-2 | decisão | Superfícies mínimas da correção (se houver): login e boas-vindas, conforme AC-O2. | issue | AC-O2 |
| D-3 | decisão | Não inventar regra de precedência `?lang` vs perfil vs geo além do documentado; ambiguidade → pergunta aberta. | create-spec | §12 |

## 9. Impactos

| Área                   | Impacto |
| ---------------------- | ------- |
| Arquitetura/contratos  | possível ajuste só no bootstrap de locale do app web; sem contrato de API |
| Dados                  | nenhum |
| UI/UX e acessibilidade | locale da interface nas telas iniciais |
| Segurança              | nenhum (query `lang` não é credencial) |
| Observabilidade        | opcional: log de locale resolvido no boot — não exigido pela issue |

## 10. Plano de testes

- Widget/unitário: (só se houver correção) resolução de locale a partir de query string e de locale do device/browser; ordem de precedência acordada.
- Integração: não se aplica.
- Manual / Playwright no web: procedimentos A e B da §6.2; prints da login e boas-vindas em en/es.
- Casos de borda: `?lang` inválido; `?lang` + browser diferente; storage com idioma antigo (não é “primeira visita”); valor `pt-BR` explícito.

## 11. Riscos e rollback

| Risco | Probabilidade | Impacto | Mitigação |
| ----- | ------------- | ------- | --------- |
| Corrigir sem confirmar → mudança desnecessária | média | médio | Gate D-1: só código se AC-O1 = FAIL |
| “Primeira visita” mal simulada (storage residual) | alta | alto | limpar origin entre B1–B3 |
| Precedência ambígua com preferência de perfil | média | médio | perguntas §12; não alargar escopo |
| Diferença login vs Início convidado | média | médio | AC-O2 limita a login + boas-vindas |

- Rollback: reverter o commit de locale no app (se houver).
- Critério para abortar implementação: verificação não confirma o bug; ou correção quebra locale persistido do utilizador autenticado.

## 12. Perguntas em aberto

| Pergunta | Bloqueante? | Dono | Prazo |
| -------- | ----------- | ---- | ----- |
| Qual a precedência exacta entre `?lang`, idioma do navegador, geolocalização (“Minha localização”) e preferência de perfil no web? | não | produto | refine-spec / pós-verificação |
| `?lang` deve persistir após o primeiro load ou só afecta aquela sessão/URL? | não | produto | na implementação (se houver) |
| “Tela de boas-vindas” = abertura (`00`) ou outro ecrã? Confirmar rótulo usado no QA. | não | QA | na execução de AC-O1 |
| Sem permissão de geo, `35` manda pt-BR; AC-O3 manda respeitar o browser — qual regra vence no web? | não | produto | alinhar BUSINESS vs comportamento web |

## 13. Resultado

Comportamento de `?lang` e do idioma do navegador no build web está verificado e documentado; se for regressão, login e boas-vindas voltam a respeitar en/es (query e browser na primeira visita); se não for, a fatia encerra sem código.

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
