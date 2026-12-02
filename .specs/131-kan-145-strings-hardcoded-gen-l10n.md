# [QA][app-v2] Passar strings hardcoded em pt para gen_l10n (KAN-145)

- Slug: `kan-145-strings-hardcoded-gen-l10n`
- Status: `rascunho`
- Data: 2026-12-02
- Última atualização: 2026-12-02
- Responsável: Developer MayahTrip
- Repositório: `mayahtrip-app`
- Docs relacionados: `.docs/QA.md` (§3 — sem string fora do `gen_l10n`; textos em pt-BR, en e es), `.docs/DESIGN_SYSTEM.md` (texto via `gen_l10n`), `.docs/BUSINESS/01-login.md` (linha dos Termos), `.docs/BUSINESS/00-abertura.md`, `.docs/BUSINESS/35-idioma-e-moeda.md`, `.docs/AGENTS.md`
- Specs relacionadas: `kan-116-rotulos-botoes-icone` (`116-kan-116-rotulos-botoes-icone.md`), `kan-126-saudacao-maya` (`113-kan-126-saudacao-maya.md`), `kan-143-verificar-idioma-lang-navegador` (`123-kan-143-verificar-idioma-lang-navegador.md`); irmãs desta fila: `kan-144-remover-cidade-nome-acessivel`, `kan-146-erro-convite-visivel-continuar`
- ADRs relacionados: nenhum
- Issue: [KAN-145](https://mayahtripdev.atlassian.net/browse/KAN-145) · épico [KAN-7](https://mayahtripdev.atlassian.net/browse/KAN-7)

## 1. Contexto

**Problema:** com o app em en/es, alguns textos de UI continuam em português. Achado na validação da KAN-116 (comentário 10163) e antes na KAN-126. Exemplo citado: a linha dos Termos na tela de boas-vindas / login (`BUSINESS/01`: «Ao continuar, você aceita os Termos de uso e a Política de privacidade.»).

**Fato:** a regra de produto (`DESIGN_SYSTEM.md` / `QA.md`) exige frases da interface via `gen_l10n`, sem string fixa no componente. Strings ainda hardcoded em pt quebram en/es mesmo quando o locale activo está correcto.

**Quem sente:** quem usa o app em English ou Español; QA ao validar i18n em staging.

**Hipótese (não bloqueante):** literais em widgets (ou ficheiros sem ARB) que nunca passaram pelo levantamento de i18n; a linha dos Termos é um exemplo, não a lista fechada.

## 2. Necessidade de negócio

Garantir que a UI reflecte o idioma escolhido: levantar as strings visíveis ainda fixas em português e movê-las para `gen_l10n` nos locales pedidos pela issue, alinhado ao checklist de QA.

## 3. Objetivo e resultado observável

1. Inventário das strings de UI visíveis hardcoded em português no `mayahtrip-app`.
2. Essas strings passam a vir do `gen_l10n` em **pt**, **pt_BR**, **en** e **es**.
3. Com o app em en/es, os textos de UI que estavam fixos em pt (incl. a linha dos Termos no exemplo da issue) aparecem no idioma activo — não nomes de lugar da API nem conteúdo de utilizador.

## 4. Usuários e permissões

| Persona/papel | O que pode fazer | Restrições |
| ------------- | ---------------- | ---------- |
| Visitante / convidado / conta com UI em en ou es | Ver textos de interface no idioma activo | Só locales suportados pela issue / produto |
| QA | Percorrer ecrãs citados e confirmar ausência de pt residual em controlos de UI | staging `web.mayahtrip.com`, 390×844 |

## 5. Escopo

### 5.1 Dentro do escopo

- **Levantar** strings **visíveis** de UI hardcoded em português no app (`mayahtrip-app`).
- **Migrar** essas strings para `gen_l10n` (ARB) em **pt**, **pt_BR**, **en** e **es**.
- Incluir explicitamente o exemplo da issue: linha dos Termos na tela de boas-vindas (login / abertura conforme o fluxo actual — ver perguntas).
- Escopo de conteúdo: **textos de UI** (rótulos, botões, rodapés, mensagens de interface do app).

### 5.2 Fora de escopo

- **Nomes de lugar / catálogo vindos da API** (não traduzir nesta fatia).
- **Conteúdo de utilizador** (nomes, comentários, mensagens livres).
- Corrigir resolução de locale (`?lang` / browser) — isso é a KAN-143 (`kan-143-verificar-idioma-lang-navegador`), não esta fatia.
- Labels só de ícone / Semantics da KAN-116 e KAN-144 (já ou em irmãs), excepto se forem literais pt hardcoded descobertos no levantamento e ainda fora do ARB.
- Specs irmãs: `kan-144-remover-cidade-nome-acessivel`, `kan-146-erro-convite-visivel-continuar`.
- Traduzir conteúdo de Termos/Política (páginas legais) — `BUSINESS/01` marca o **conteúdo** dos Termos como A DEFINIR; aqui só a **linha de aceite** da UI.

## 6. Comportamento esperado

1. Developer / QA percorre o código e as superfícies de UI e regista strings literais em português usadas na interface.
2. Cada string do inventário passa a uma chave ARB com valores em pt, pt_BR, en e es; o widget deixa de ter a frase fixa.
3. Com locale `en` ou `es`, a linha dos Termos (exemplo) e as demais strings inventariadas aparecem no idioma activo.
4. Nomes de cidades/lugares da API e texto introduzido pelo utilizador **não** entram no inventário nem no ARB desta fatia.
5. Não inventar copy nova de produto: a versão pt (ou pt_BR) reflecte o texto actual; en/es são traduções equivalentes.

## 7. Critérios de aceite

### Obrigatórios (AC-O)

Derivados só do «Esperado» da issue KAN-145 («Levantar todas as strings hardcoded e passá-las para gen_l10n em pt, pt_BR, en e es»), com o exemplo da descrição e o limite de escopo da issue (UI, não API/user content).

- [ ] **AC-O1** — Dado o código do `mayahtrip-app`, quando se conclui o levantamento, então existe inventário das strings de UI visíveis ainda hardcoded em português (incluindo a linha dos Termos citada na issue, se ainda estiver literal); verificado por lista anexada à issue/PR de implementação ou ficheiro de inventário no repo do app; ambiente: revisão de código + inspeção em staging `web.mayahtrip.com`, viewport 390×844.

- [ ] **AC-O2** — Dado o inventário do AC-O1, quando a fatia está implementada, então cada string inventariada é obtida via `gen_l10n` (sem literal de UI correspondente no widget) com entradas em **pt**, **pt_BR**, **en** e **es**; verificado por revisão de código (ARB + uso) e por inspeção visual com locale `en` e `es` nas superfícies afectadas; ambiente: staging `web.mayahtrip.com`, viewport 390×844.

- [ ] **AC-O3** — Dado o app com idioma `en` (e, em seguida, `es`), quando se observa a linha dos Termos na tela de boas-vindas / login (exemplo da issue) e as demais strings inventariadas nessas superfícies, então o texto está no idioma activo e **não** permanece em português; verificado por print; ambiente: staging `web.mayahtrip.com`, viewport 390×844. Nomes de lugar da API e conteúdo de utilizador **não** entram neste critério.

### Desejáveis (AC-D)

- não se aplica — a issue não define AC-D.

## 8. Premissas e decisões

| ID  | Tipo     | Descrição | Dono | Validação |
| --- | -------- | --------- | ---- | --------- |
| P-1 | premissa | A linha dos Termos em `BUSINESS/01` («Ao continuar, você aceita…») é o exemplo canónico da issue; pode estar na folha de login ou noutro ecrã rotulado «boas-vindas» pelo QA. | produto / QA | AC-O3 |
| P-2 | premissa | Issue exige pt, pt_BR, en, es no ARB desta fatia. | issue | ARB |
| D-1 | decisão | Escopo = textos de UI; excluir nomes de lugar da API e conteúdo de utilizador (pedido explícito). | produto | AC-O3 + fora de escopo |
| D-2 | decisão | Não misturar com verificação/correção de `?lang` (KAN-143). | breakdown | specs relacionadas |
| D-3 | decisão | Conteúdo legal completo dos Termos/Política permanece A DEFINIR; só a linha de UI. | BUSINESS/01 | fora de escopo |

## 9. Impactos

| Área                   | Impacto |
| ---------------------- | ------- |
| Arquitetura/contratos  | nenhum |
| Dados                  | nenhum |
| UI/UX e acessibilidade | Várias chaves ARB; widgets deixam de ter literais pt |
| Segurança              | nenhum |
| Observabilidade        | nenhum |

## 10. Plano de testes

- Widget/unitário: smoke de `AppLocalizations` para chaves novas nos 4 locales, se o repo já tiver harness.
- Integração: não se aplica.
- Manual 390×844 em `web.mayahtrip.com`: locale en e es; login/boas-vindas (Termos) + ecrãs do inventário; confirmar ausência de pt residual nas strings inventariadas.
- Casos de borda: string composta com placeholder; texto rico (links Termos/Privacidade); locale `pt` vs `pt_BR`.

## 11. Riscos e rollback

| Risco | Probabilidade | Impacto | Mitigação |
| ----- | ------------- | ------- | --------- |
| Inventário incompleto (string pt descoberta depois) | alta | médio | inventário versionado; task de follow-up se sobrar |
| Traduzir por engano nome de lugar da API | média | médio | AC-O3 e fora de escopo explícitos |
| Conflito pt vs regra de três idiomas do produto | média | médio | pergunta aberta |

- Rollback: reverter ARB e widgets desta fatia.
- Critério para abortar: regressão grave de copy em pt-BR nas telas tocadas ou quebra de build `gen_l10n`.

## 12. Perguntas em aberto

| Pergunta | Bloqueante? | Dono | Prazo |
| -------- | ----------- | ---- | ----- |
| «Tela de boas-vindas» na issue = passo início do login (`01`), abertura (`00`), ou outro ecrã? | não | QA | no levantamento |
| Locale `pt` além de `pt_BR`: criar ARB próprio ou mapear `pt` → `pt_BR`? (tensão com `AGENTS.md` / três idiomas) | não | produto / i18n | na implementação |
| O levantamento é **todo o app** ou só as superfícies já vistas em QA (login/boas-vindas + ecrãs da KAN-116/126)? | não | produto / QA | no início da implementação |
| Traduções en/es da linha dos Termos: redacção fechada por copy ou proposta do Developer? | não | copy | na implementação ARB |

## 13. Resultado

As strings de UI hardcoded em português inventariadas passam pelo `gen_l10n` em pt, pt_BR, en e es; com o app em en/es, a linha dos Termos e as demais strings inventariadas deixam de ficar em português (sem traduzir API nem conteúdo de utilizador).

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
