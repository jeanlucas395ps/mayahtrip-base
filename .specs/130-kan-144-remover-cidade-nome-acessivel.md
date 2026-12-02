# [QA][app-v2] Nome acessível localizado no «×» de remover cidade (KAN-144)

- Slug: `kan-144-remover-cidade-nome-acessivel`
- Status: `rascunho`
- Data: 2026-12-02
- Última atualização: 2026-12-02
- Responsável: Developer MayahTrip
- Repositório: `mayahtrip-app`
- Docs relacionados: `.docs/QA.md` (§3 Checklist App — textos localizados; toque), `.docs/DESIGN_SYSTEM.md` (texto via `gen_l10n`), `.docs/BUSINESS/14-nova-viagem.md` (Passo 1: chips de cidade com ✕), `.docs/DESIGN.md`
- Specs relacionadas: `kan-116-rotulos-botoes-icone` (`116-kan-116-rotulos-botoes-icone.md`), `nova-viagem` (`016-nova-viagem.md`), `layout-nova-viagem` (`078-layout-nova-viagem.md`); irmãs desta fila: `kan-145-strings-hardcoded-gen-l10n`, `kan-146-erro-convite-visivel-continuar`
- ADRs relacionados: nenhum
- Issue: [KAN-144](https://mayahtripdev.atlassian.net/browse/KAN-144) · épico [KAN-7](https://mayahtripdev.atlassian.net/browse/KAN-7)

## 1. Contexto

**Problema:** no assistente Nova viagem, o ícone «×» que remove uma cidade selecionada não expõe label/tooltip de acessibilidade em pt / en / es. Achado na validação da KAN-116 (comentário 10163).

**Fato:** a KAN-116 cobriu botões só de ícone do Início e do wizard (fechar/voltar, calendário, contadores, adicionar e-mail), mas **não** o «×» dos chips de cidade do passo 1.

**Quem sente:** utilizadores de leitor de tela (TalkBack/VoiceOver) e QA com dump de semantics; risco de loja e de incumprimento do checklist de i18n/`QA.md` §3.

**Hipótese (não bloqueante):** chip de cidade usa `IconButton`/`GestureDetector` sem `tooltip` / `Semantics(label:)` e sem chave ARB com placeholder da cidade.

## 2. Necessidade de negócio

Completar o buraco de a11y deixado pela KAN-116 no passo 1: o controlo de remoção de destino precisa de nome acessível localizado, para o utilizador saber **qual** cidade remove.

## 3. Objetivo e resultado observável

O «×» de cada cidade selecionada no assistente Nova viagem expõe nome acessível localizado (ex.: «Remover {cidade}») via Semantics/tooltip, com strings em **pt**, **pt_BR**, **en** e **es**.

## 4. Usuários e permissões

| Persona/papel | O que pode fazer | Restrições |
| ------------- | ---------------- | ---------- |
| Convidado / autenticado com leitor de tela | Identificar e ativar o «×» de cada cidade selecionada | Mesmas restrições de `nova-viagem` / `modo-convidado`; o label não libera permissão |
| QA / Playwright com semantics | Dump da árvore e validar labels | Ambiente staging `web.mayahtrip.com`, viewport 390×844 |

## 5. Escopo

### 5.1 Dentro do escopo

- Nome acessível (Semantics e/ou tooltip) do controlo «×» que **remove** uma cidade selecionada no assistente Nova viagem (passo 1 — chips escuros com ✕, `BUSINESS/14`).
- String localizada com o nome da cidade no rótulo (ex. orientativo da issue: «Remover {cidade}»).
- Chaves no `gen_l10n` / ARB em **pt**, **pt_BR**, **en** e **es** (issue KAN-144).
- Sem alteração visual, posição ou comportamento de remoção além do nome acessível.

### 5.2 Fora de escopo

- Reabrir a auditoria completa de botões só de ícone da KAN-116 (já especificada).
- Outros chips com «×» / «Excluir» fora do passo 1 de destinos (ex.: chip de e-mail no passo 3) — ver perguntas.
- Specs irmãs: `kan-145-strings-hardcoded-gen-l10n`, `kan-146-erro-convite-visivel-continuar`.
- Mudança de fluxo, validação de destinos ou layout do passo 1 além do label.

## 6. Comportamento esperado

1. Utilizador no passo 1 tem ≥ 1 cidade selecionada (chip com «×»).
2. O controlo «×» de cada chip expõe `tooltip` e/ou `Semantics(label:)` com string do `gen_l10n` que inclui o nome daquela cidade (ex.: «Remover Lisboa»).
3. Com semantics ativado, o dump mostra `role=button` (ou equivalente) com **label não vazio** para cada «×» de remoção de cidade.
4. Ao mudar o idioma da interface para pt / pt_BR / en / es, o mesmo controlo expõe o label nesse idioma.
5. Toque no «×» continua a remover a cidade (comportamento de `nova-viagem`); esta fatia não altera a lógica de remoção.

## 7. Critérios de aceite

### Obrigatórios (AC-O)

Derivados só do «Esperado» da issue KAN-144.

- [ ] **AC-O1** — Dado o assistente Nova viagem no passo 1 com pelo menos uma cidade selecionada e semantics ativado, quando se inspeciona o controlo «×» de remoção dessa cidade, então o nome acessível (Semantics/tooltip) está preenchido e localizado no idioma activo, no padrão «Remover {cidade}» (ou equivalente localizado com o nome da cidade); verificado por dump da árvore de semantics + print; ambiente: staging `web.mayahtrip.com`, viewport 390×844.

- [ ] **AC-O2** — Dado o mesmo cenário com a interface em **pt**, **pt_BR**, **en** e **es**, quando se lista o «×» de remoção, então o label está no idioma escolhido em cada um dos quatro locales e continua a incluir o nome da cidade; verificado por dump/print por locale; ambiente: staging `web.mayahtrip.com`, viewport 390×844.

### Desejáveis (AC-D)

- não se aplica — a issue não define AC-D.

## 8. Premissas e decisões

| ID  | Tipo     | Descrição | Dono | Validação |
| --- | -------- | --------- | ---- | --------- |
| P-1 | premissa | O nome da cidade no label é o texto já mostrado no chip (destino seleccionado), não um ID interno. | produto | inspeção |
| P-2 | premissa | A issue exige ARB em pt, pt_BR, en e es; o exemplo «Remover {cidade}» é orientativo de significado. | issue | ARB |
| D-1 | decisão | Labels vêm de `gen_l10n`; não hardcode no widget (`DESIGN_SYSTEM.md`). | Developer | revisão de código |
| D-2 | decisão | Escopo = «×» de remover cidade no assistente Nova viagem; não reabrir KAN-116. | produto | issue KAN-144 |
| D-3 | decisão | Filha desta fila: irmãs `kan-145-*` e `kan-146-*` ficam fora. | breakdown | esta spec |

## 9. Impactos

| Área                   | Impacto |
| ---------------------- | ------- |
| Arquitetura/contratos  | nenhum |
| Dados                  | nenhum |
| UI/UX e acessibilidade | Semantics/tooltip no chip de cidade; novas chaves ARB (pt, pt_BR, en, es) |
| Segurança              | nenhum |
| Observabilidade        | nenhum |

## 10. Plano de testes

- Widget/unitário: chip com cidade «Lisboa» → semantics label contém remoção + «Lisboa»; trocar locale e repetir.
- Integração: não se aplica.
- Manual no frame 390×844 em `web.mayahtrip.com`: passo 1 com ≥ 1 cidade; dump semantics do «×»; repetir em pt, pt_BR, en, es (AC-O1, AC-O2).
- Casos de borda: duas cidades seleccionadas (cada «×» com o nome correcto); cidade com nome longo; locale em falta no ARB.

## 11. Riscos e rollback

| Risco | Probabilidade | Impacto | Mitigação |
| ----- | ------------- | ------- | --------- |
| Label sem o nome da cidade («Remover» genérico) passar no dump sem cumprir o Esperado | média | médio | AC-O1 exige o nome da cidade no label |
| Locale `pt` vs `pt_BR` duplicado ou em conflito com a regra de três idiomas do produto | média | médio | pergunta aberta; não inventar regra nova além da issue |
| Controlo custom escapar a `IconButton` | baixa | médio | validar pela árvore de semantics, não só pelo tipo |

- Rollback: remover tooltip/Semantics e chaves ARB desta fatia.
- Critério para abortar: remoção de cidade deixa de funcionar ao tocar no «×».

## 12. Perguntas em aberto

| Pergunta | Bloqueante? | Dono | Prazo |
| -------- | ----------- | ---- | ----- |
| A issue pede pt, pt_BR, en e es; `AGENTS.md` / `DESIGN_SYSTEM.md` listam só pt-BR, en, es. O locale `pt` (ou `pt-PT`) entra no app nesta fatia ou `pt` e `pt_BR` partilham o mesmo ARB? | não | produto / i18n | na implementação |
| Redação exacta en/es (e pt) de «Remover {cidade}»? | não | copy | na implementação ARB |
| O «×»/«Excluir» do chip de e-mail no passo 3 fica nesta fatia ou noutra task? | não | QA / produto | se o dump do passo 3 mostrar label vazio |
| Preferir `tooltip` do `IconButton`, `Semantics(label:)`, ou ambos? | não | Developer / a11y | na implementação |

## 13. Resultado

No assistente Nova viagem, cada «×» de remoção de cidade tem nome acessível localizado (com o nome da cidade) em pt, pt_BR, en e es, verificável em `web.mayahtrip.com` a 390×844.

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
