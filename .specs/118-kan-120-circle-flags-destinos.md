# [QA][app-v2] Substituir emoji de bandeira dos destinos por circle-flags (KAN-120)

- Slug: `kan-120-circle-flags-destinos`
- Status: `rascunho`
- Data: 2026-12-02
- Última atualização: 2026-12-02
- Responsável: Developer MayahTrip
- Repositório: `mayahtrip-app`
- Docs relacionados: `.docs/DESIGN_SYSTEM.md` («Sem emoji»), `.docs/DESIGN.md` (bandeiras circulares, circle-flags, sombra), `.docs/BUSINESS/14-nova-viagem.md` (chips escuros com ✕), `.docs/QA.md`
- Specs relacionadas: `nova-viagem` (`016-nova-viagem.md`), `layout-nova-viagem` (`078-layout-nova-viagem.md`), `busca-cidade-passo1` (`109-busca-cidade-passo1.md`); irmãs desta fila: `kan-128-cartoes-resultado-busca`, `kan-121-aba-carteira`, `kan-122-contador-adultos-criancas`, `kan-123-email-invalido-convidar`
- ADRs relacionados: nenhum
- Issue: [KAN-120](https://mayahtripdev.atlassian.net/browse/KAN-120) · épico [KAN-7](https://mayahtripdev.atlassian.net/browse/KAN-7)

## 1. Contexto

**Problema:** no passo 1 do assistente de nova viagem, ao escolher uma cidade, o chip em «CIDADES SELECIONADAS» mostra a bandeira como emoji de sistema (ex.: «🇮🇹 Roma»), retangular e dependente da fonte do SO. Em Windows o emoji de bandeira pode nem renderizar como bandeira.

**Fato:** design system exige bandeiras circulares da biblioteca **circle-flags** e proíbe emoji em qualquer parte da interface (`DESIGN_SYSTEM.md`, `DESIGN.md`).

**Hipótese (não bloqueante):** o chip concatena o emoji do país no texto em vez do asset SVG circular previsto (iso2 / `countryIso2` já vem de `/v1/geography/cities/popular`).

**Quem sente:** quem cria viagem no passo 1; inconsistência de marca.

Evidência QA: `09-step1-roma-selected.png`; semantics mostra texto «🇮🇹 Roma».

## 2. Necessidade de negócio

Alinhar o assistente à regra «Sem emoji» e às bandeiras circulares do design system, evitando dependência da fonte do SO e quebrando a marca.

## 3. Objetivo e resultado observável

No chip de cidade selecionada (e em qualquer outro ponto do assistente que mostre bandeira), a bandeira é SVG circular (circle-flags), com a sombra do DESIGN.md; o texto do chip é só o nome da cidade (ex.: «Roma»), sem emoji; há ✕ para remover.

## 4. Usuários e permissões

| Persona/papel | O que pode fazer | Restrições |
| ------------- | ---------------- | ---------- |
| Convidado / autenticado no passo 1 | Ver chips de destinos com bandeira circular | Mesmas regras de `nova-viagem` / `modo-convidado` |
| QA | Validar print + dump de semantics | staging, 390×844, pt-BR |

## 5. Escopo

### 5.1 Dentro do escopo

- Chip de cidade selecionada no passo 1 («CIDADES SELECIONADAS»).
- Qualquer outro ponto do **assistente de nova viagem** que mostre bandeira (substituir emoji por circle-flags / SVG circular).
- Usar o iso2 (`countryIso2` ou equivalente) para escolher o asset.
- Visual esperado do chip: chip escuro, bandeira circular SVG, sombra `0 0 0 1.5px rgba(21,18,46,.08), 0 2px 6px rgba(21,18,46,.12)`, ✕, texto só com o nome da cidade.
- Se o pacote Flutter `circle_flags` / assets `circle-flags` **ainda não** estiver no `pubspec`, registar a dependência nova (licença MIT, impacto de tamanho do bundle) na implementação — **não é decisão bloqueante** para esta spec.

### 5.2 Fora de escopo

- Ecrã «Onde já estive» (task própria; já referencia circle-flags em `32-onde-ja-estive.md`).
- Redesign do passo 1 além da bandeira/chip.
- Specs irmãs: `kan-128-cartoes-resultado-busca`, `kan-121-aba-carteira`, `kan-122-contador-adultos-criancas`, `kan-123-email-invalido-convidar`.

## 6. Comportamento esperado

1. Utilizador escolhe uma cidade (ex.: Roma) no passo 1.
2. O chip em «CIDADES SELECIONADAS» mostra: bandeira circular SVG (não emoji) + nome «Roma» + ✕.
3. Na árvore de semantics, o texto acessível do chip **não** contém emoji de bandeira; o nome da cidade permanece legível.
4. Qualquer outra bandeira no assistente segue o mesmo padrão (SVG circular circle-flags).
5. Remover pelo ✕ continua como em `016-nova-viagem` / `078-layout-nova-viagem`.

## 7. Critérios de aceite

### Obrigatórios (AC-O)

- [ ] **AC-O1** — Dado Roma escolhida no passo 1, quando se observa o chip, então a bandeira é um SVG circular (não emoji) e o texto do chip é só «Roma»; verificado por print + dump de semantics; ambiente: staging `web.mayahtrip.com`, viewport 390×844, pt-BR.

### Desejáveis (AC-D)

- [ ] **AC-D1** — Dado qualquer cidade escolhida, quando se observa o chip, então a sombra e o tamanho seguem `DESIGN.md`; verificado por print; ambiente: staging `web.mayahtrip.com`.

### Como validar (issue)

- Percorrer AC-O (PASS/FAIL + evidência); reportar AC-D (feito / não feito / N/A).
- Aprovação só se todos os AC-O passarem.
- Ambientes: `web.mayahtrip.com` (390×844 e 1366×768) e, quando houver build de loja, iOS/Android.

## 8. Premissas e decisões

| ID  | Tipo     | Descrição | Dono | Validação |
| --- | -------- | --------- | ---- | --------- |
| P-1 | premissa | `countryIso2` (ou campo equivalente) já vem na resposta de cidades populares / busca e basta para o asset. | api/app | contrato geography |
| P-2 | premissa | Biblioteca alvo: **circle-flags** (MIT), conforme DESIGN.md / protótipo `flags/`. | design | DESIGN.md |
| D-1 | decisão | Proibido emoji na UI (`DESIGN_SYSTEM.md`); chip usa SVG, não caractere Unicode de bandeira. | design system | AC-O1 semantics |
| D-2 | decisão | Se faltar dependência no `pubspec`, adicionar `circle_flags` (ou assets estáticos MIT) e documentar licença MIT + tamanho; **não bloqueia** a aprovação da spec. | Developer | pubspec / build size |
| D-3 | decisão | «Onde já estive» fica fora (issue). | produto | issue |

## 9. Impactos

| Área                   | Impacto |
| ---------------------- | ------- |
| Arquitetura/contratos  | possível nova dependência Flutter (`circle_flags` / assets) |
| Dados                  | nenhum |
| UI/UX e acessibilidade | chips sem emoji; semantics sem 🇮🇹; sombra do design |
| Segurança              | nenhum |
| Observabilidade        | nenhum |
| Bundle / licença       | MIT; medir delta de tamanho se pacote novo entrar no pubspec |

## 10. Plano de testes

- Widget/unitário: chip com iso2 IT → widget/imagem circular, sem código de emoji no texto; smoke com outro iso2.
- Integração: não se aplica.
- Manual 390×844: escolher Roma → print do chip + dump semantics (AC-O1); comparar sombra/tamanho com DESIGN.md (AC-D1). Desktop 1366×768: regressão.
- Casos de borda: iso2 ausente/inválido (fallback sem emoji — ver perguntas); várias cidades no chip row.

## 11. Riscos e rollback

| Risco | Probabilidade | Impacto | Mitigação |
| ----- | ------------- | ------- | --------- |
| Pacote novo aumenta o bundle web de forma relevante | média | baixo–médio | preferir assets subset se já no repo; medir tamanho |
| Iso2 em falta quebra o chip | baixa | médio | fallback visual sem emoji (não reintroduzir emoji) |
| Semantics ainda anunciar emoji se ficar num `Semantics` legado | média | médio | AC-O1 exige dump |

- Rollback: reverter o widget do chip / remoção da dependência se tiver sido adicionada só por esta fatia.
- Critério para abortar: regressão que impede selecionar/remover destinos.

## 12. Perguntas em aberto

| Pergunta | Bloqueante? | Dono | Prazo |
| -------- | ----------- | ---- | ----- |
| Preferir pacote pub `circle_flags` ou assets SVG já em `.docs/prototype/flags/` / app? | não | Developer | na implementação (registar licença MIT + tamanho se pubspec mudar) |
| Qual o tamanho/delta aceitável do bundle web ao incluir o pacote completo vs. subset de países? | não | Developer | ao adicionar dependência |
| Fallback quando `countryIso2` vier nulo: chip só com nome, ou pin genérico? | não | design | na implementação |
| Há bandeira emoji noutros passos do assistente além do chip (ex.: lista de busca de cidade)? | não | QA | mapear no dump do passo 1 |

## 13. Resultado

No assistente de nova viagem, destinos selecionados (e demais bandeiras do fluxo) usam circle-flags circulares com a sombra do design; nenhum emoji de bandeira aparece no chip nem na semantics.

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
