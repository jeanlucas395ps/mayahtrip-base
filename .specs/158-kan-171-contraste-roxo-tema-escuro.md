# [Bug][app-v2+docs] Tema escuro: roxo de ação legível em texto/ícones (KAN-171)

- Slug: `kan-171-contraste-roxo-tema-escuro`
- Status: `rascunho`
- Data: 2026-12-03
- Última atualização: 2026-12-03
- Responsável: Developer MayahTrip
- Repositório: `mayahtrip-app` · token documentado em `mayahtrip-base` (`.docs/DESIGN_SYSTEM.md`)
- Docs relacionados: `.docs/DESIGN_SYSTEM.md` (token dark actualizado nesta fatia), `.docs/DESIGN.md` § Dark Mode (`link / texto roxo` → `#C9C1FF`), `.docs/QA.md` §3 App / contraste, `.docs/BUSINESS/33-aparencia.md`
- Specs relacionadas: `aparencia` (`038-…`); irmãs deste lote: `kan-176-patch-trips-destinations`, `kan-178-credenciais-dom-pos-login`, `kan-182-maya-aviso-erro-409`, `kan-185-places-reviews-multipart`, `kan-158-display-name-generico`, `kan-160-capas-places-placeholder`, `kan-169-home-arranque-pedidos`, `kan-173-i18n-en-es-catalogo`, `kan-175-compartilhar-ui-convidado`
- ADRs relacionados: nenhum
- Issue: [KAN-171](https://mayahtripdev.atlassian.net/browse/KAN-171) · lote 03/12
- Dependência: nenhuma

## 1. Contexto

**Problema:** no tema **Escuro**, o roxo de ação `#2B207F` usado como **texto/links** fica ilegível: «curiosidade» **1,48:1**; «Divulgar» e «Tentar de novo» **1,35:1**; «Todas» quase invisível.

**Quem sente:** utilizadores em modo noturno; QA de acessibilidade.

**Fatos:**

1. `#2B207F` é a cor de ação do **tema claro** (DESIGN_SYSTEM / DESIGN.md).
2. No escuro, DESIGN.md já define `link / texto roxo` → `#C9C1FF`; exemplos do pedido: lavanda `#EBE8FF` ou lima `#C9FF27`.
3. Contraste alvo: ≥ **4,5:1** (texto normal) e ≥ **3:1** (texto grande/ícones).
4. Escopo: todos os usos do roxo de ação como cor de **texto/ícone** no tema escuro. Fora: paleta do tema claro.
5. DESIGN_SYSTEM actualizado neste commit com o token dark.

## 2. Necessidade de negócio

Links e acções ilegíveis no escuro falham WCAG AA e o contrato de Design System.

## 3. Objetivo e resultado observável

1. Tema Escuro, Home: «curiosidade» e «Todas» ≥ 4,5:1.
2. Perfil «Divulgar» e Mala «Tentar de novo» ≥ 4,5:1.
3. (Desejável) Varrer telas principais; nenhum texto/ícone de ação roxa < 3:1.

## 4. Usuários e permissões

| Persona/papel | O que pode fazer | Restrições |
| ------------- | ---------------- | ---------- |
| Conta com Aparência Escuro / sistema escuro | Ler links e CTAs de texto | Feed/abertura/login/foto não mudam de tema |
| QA | Medir contraste | staging, tema Escuro |

## 5. Escopo

### 5.1 Dentro do escopo

- **App:** substituir usos de `#2B207F` (ou token de ação claro) como **cor de texto/ícone** no tema escuro pela variante clara do design (`#C9C1FF` / lavanda / lima conforme DESIGN.md — preferir o token `link / texto roxo` já definido).
- Cobrir pelo menos: Home («curiosidade», «Todas»), Perfil («Divulgar»), Mala («Tentar de novo»), e demais usos de texto/ícone de ação no escuro encontrados na varredura AC-D1.
- **Docs:** `.docs/DESIGN_SYSTEM.md` com token dark de ação-como-texto (neste commit).

### 5.2 Fora de escopo

- Paleta / fundos / botões preenchidos do **tema claro**.
- Alterar a cor de ação `#2B207F` no claro.
- Specs irmãs.
- Telas que não trocam de tema (feed, abertura, login, foto) — excepto se algum texto roxo claro vazar incorrectamente.

## 6. Comportamento esperado

1. Com tema Escuro activo, textos/links que usavam `#2B207F` passam a usar a variante clara documentada.
2. Medição de contraste (texto vs fundo do cartão/sheet noturno) ≥ 4,5:1 nos AC-O.
3. Ícones tintados com a cor de ação no escuro ≥ 3:1 (AC-D1).
4. Tema Claro inalterado visualmente nesta fatia.

## 7. Critérios de aceite

### Obrigatórios (AC-O)

- [ ] **AC-O1** — Dado tema Escuro na Home, quando se medem «curiosidade» e «Todas», então o contraste de cada um é ≥ **4,5:1** face ao fundo; verificado por ferramenta de contraste / inspeção de cor; ambiente: staging, 390×844.

- [ ] **AC-O2** — Dado tema Escuro, quando se medem Perfil «Divulgar» e Mala «Tentar de novo», então cada um tem contraste ≥ **4,5:1**; verificado igualmente; ambiente: staging.

### Desejáveis (AC-D)

- [ ] **AC-D1** — Dado varredura das telas principais em tema Escuro, quando se encontram textos/ícones com a cor de ação, então nenhum fica < **3:1**; verificado por checklist QA; ambiente: staging.

## 8. Premissas e decisões

| ID  | Tipo     | Descrição | Dono | Validação |
| --- | -------- | --------- | ---- | --------- |
| D-1 | decisão  | No escuro, texto/ícone de ação usa variante clara (ex. `#C9C1FF`), nunca `#2B207F` sobre fundo noturno. | Pedido KAN-171 + DESIGN.md | AC-O* |
| D-2 | decisão  | Actualizar DESIGN_SYSTEM com o token dark no mesmo commit da spec. | Pedido KAN-171 | diff docs |
| D-3 | decisão  | Fora: paleta do tema claro. | Pedido KAN-171 | escopo |
| P-1 | premissa | Fundos de referência: `bg` `#0E0C1D` / `card` `#19162E` (DESIGN.md Dark Mode). | Design | medições |
| P-2 | premissa | Preferir token já em DESIGN.md (`#C9C1FF`) sobre inventar cor nova; lima só onde o design já usa acento. | Developer | PR |

## 9. Impactos

| Área                   | Impacto |
| ---------------------- | ------- |
| Arquitetura/contratos  | ThemeExtension / tokens Flutter |
| Dados                  | Nenhum |
| UI/UX e acessibilidade | Contraste AA no escuro |
| Segurança              | Nenhum |
| Documentação           | DESIGN_SYSTEM.md |

## 10. Plano de testes

- Manual tema Escuro: Home, Perfil, Mala — medir AC-O1/O2.
- Varredura AC-D1: Carteira, Viagem, Configurações, Busca (texto de ação).
- Regressão tema Claro: links continuam `#2B207F`.
- Casos de borda: Aparência Automático com SO escuro.

## 11. Riscos e rollback

| Risco | Probabilidade | Impacto | Mitigação |
| ----- | ------------- | ------- | --------- |
| Hardcode `#2B207F` em widgets sem Theme | alta | média | Grep + ThemeExtension |
| Lima em texto sobre fundo claro residual | baixa | média | Só tema escuro; regra DESIGN |

- Rollback: reverter app + doc.
- Critério para abortar: nenhum — tokens já existem em DESIGN.md.

## 12. Perguntas em aberto

| Pergunta | Bloqueante? | Dono | Prazo |
| -------- | ----------- | ---- | ----- |
| Lista fechada de telas «principais» para AC-D1? | não | QA | checklist no PR |

## 13. Resultado

No tema Escuro, texto e ícones de ação usam variante clara com contraste ≥ 4,5:1 (AC-O) / ≥ 3:1 (AC-D); DESIGN_SYSTEM documenta o token.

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
