# [QA][app-v2] Carregar o feed «Para você» e «Em alta» para o convidado (KAN-132)

- Slug: `kan-132-feed-em-alta-convidado`
- Status: `rascunho`
- Data: 2026-12-02
- Última atualização: 2026-12-02 (Jean 11:44: Em alta guest = plataforma; fallback semana anterior; secção oculta se vazio — detalhe em KAN-147)
- Responsável: Developer MayahTrip
- Repositório: `mayahtrip-app`
- Docs relacionados: `.docs/BUSINESS/04-modo-convidado.md`, `.docs/BUSINESS/05-inicio.md` (Em alta; GPS), `.docs/BUSINESS/09-explorar-feed.md`, `.docs/PRD.md` §2, `.docs/QA.md`, `.docs/DESIGN.md` (cartões 236×330)
- Specs relacionadas: depende de `kan-119-feed-publico-convidado` (KAN-119); evolução views/ranking `kan-147-views-em-alta-semanal` (KAN-147; prevalece onde conflitar); irmãs: `kan-127-maya-convidado`, `kan-129-catalogo-lugares-hml`
- ADRs relacionados: nenhum
- Issue: [KAN-132](https://mayahtripdev.atlassian.net/browse/KAN-132) · épico [KAN-7](https://mayahtripdev.atlassian.net/browse/KAN-7)
- Dependência: [KAN-119](https://mayahtripdev.atlassian.net/browse/KAN-119) / spec `127-kan-119-feed-publico-convidado.md` (endpoint público)

## 1. Contexto

**Problema:** como convidado o app não chama nenhum endpoint de feed. «Explorar» mostra «Nada por aqui»; o Início mostra «Nada em alta por perto ainda. Ative o GPS» mesmo no browser sem GPS. O PRD §2 promete exploração de Início e feed sem conta.

**Impacto:** convidado só vê estados vazios no primeiro uso.

**Fatos observados (staging, convidado, pt-BR, viewport 390×844):**

1. Sem requisições de feed na sessão guest; API devolve 401 em `GET /v1/feed` sem token (corrigido na KAN-119).
2. Prints: `30-guest-explorar.png`, `02-guest-after-click.png`.

**Hipótese (não bloqueante):** cliente trata guest como sem rede/sem GPS para o feed; precisa do endpoint público e de chamar mesmo sem sessão.

## 2. Necessidade de negócio

Cumprir o modo convidado: mostrar feed «Para você» e carrossel «Em alta na semana» (236×330) com conteúdo público; acções de escrita abrem a folha de conta (BUSINESS/04). Decisões Jean (02/12/2026 10:58) sobre leitura pública e critério de «Em alta» já registadas em BUSINESS/05 e 09 via KAN-119.

## 3. Objetivo e resultado observável

Como convidado, Explorar e Início mostram cartões de vídeo em «Para você» e «Em alta na semana»; curtir abre a folha «Crie sua conta para curtir e seguir viajantes»; a mensagem «Ative o GPS» só aparece quando a falta de GPS for realmente a causa do vazio.

## 4. Usuários e permissões

| Persona/papel | O que pode fazer | Restrições |
| ------------- | ---------------- | ---------- |
| Convidado | Ver «Para você» e «Em alta»; abrir página do lugar / perfil público conforme regras existentes | Curtir/salvar/seguir/comentar → folha de conta (`04`); sem personalização |
| Conta autenticada | Fora do núcleo desta fatia (regressão: feed autenticado não quebra) | — |
| QA | Print + log de rede | 390×844 e 1366×768; pt-BR |

## 5. Escopo

### 5.1 Dentro do escopo

- **Somente app** (`mayahtrip-app`):
  - Consumir o feed / «Em alta» **públicos** da KAN-119 **sem** token quando em modo convidado.
  - Mostrar cartões em Explorar («Para você») e no bloco «Em alta na semana» do Início (tamanho **236×330** conforme BUSINESS/05 / DESIGN).
  - Tratar «sem GPS»: **não** mostrar «Nada em alta por perto ainda. Ative o GPS» quando o vazio não for causado por GPS (ex.: web sem permissão + conteúdo público disponível, ou feed global sem depender de localização).
  - Curtir (e demais escritas já listadas em `04`) → folha «Crie sua conta para curtir e seguir viajantes» (motivo da tabela `04`).

### 5.2 Fora de escopo

- Contrato da API (KAN-119 / `kan-119-feed-publico-convidado`).
- Fórmula exacta de ranking (decisão técnica D-3 da KAN-119).
- Abas Seguindo / Salvos / Próximas viagens para guest (continuam a exigir conta ou estado vazio com convite — não redesenhar aqui além do necessário para não mentir «Ative o GPS»).
- Specs irmãs: `kan-127-maya-convidado`, `kan-119-feed-publico-convidado`, `kan-129-catalogo-lugares-hml`.

## 6. Comportamento esperado

1. Convidado em `web.mayahtrip.com` → «Explorar como convidado».
2. **Início:** bloco «Em alta na semana» chama a leitura pública de «Em alta» (**Jean 11:44:** ranking da **plataforma** para convidado; 7 dias; likes + comentários + views; fallback semana anterior no backend — KAN-147) e mostra cartões quando houver dados; **não** usa GPS para convidado.
3. **Explorar:** aba «Para você» chama `GET /v1/feed?aba=para-voce` (ou contrato equivalente da KAN-119) **sem** Authorization e mostra posts.
4. Toque em **Curtir** → folha «Crie sua conta para curtir e seguir viajantes» (BUSINESS/04); idem salvar/seguir conforme tabela existente.
5. Se a API pública falhar (rede): estado de erro recuperável distinto do vazio «Ative o GPS».
6. Se a API devolver lista vazia (nem semana actual nem anterior): **ocultar a secção «Em alta na semana»** no Início (Jean 11:44 / KAN-147) — **não** «Ative o GPS» nem o vazio «Nada por aqui» neste bloco. (O vazio «Nada por aqui» de BUSINESS/09 continua a aplicar-se às abas do Explorar quando legítimo.)

## 7. Critérios de aceite

### Obrigatórios (AC-O)

- [ ] **AC-O1** — Dado convidado com o feed público disponível, quando abre Explorar e Início, então há cartões de vídeo em «Para você» e em «Em alta na semana»; verificado por print + log de rede; ambiente: staging `web.mayahtrip.com`, viewport 390×844, pt-BR.

- [ ] **AC-O2** — Dado convidado, quando toca em curtir, então abre a folha «Crie sua conta para curtir e seguir viajantes»; verificado por print; ambiente: staging `web.mayahtrip.com`, viewport 390×844, pt-BR.

### Desejáveis (AC-D)

- não se aplica — a issue não define AC-D.

### Como validar (issue)

- Percorrer cada AC-O (PASS/FAIL + evidência); AC-D N/A.
- Aprovação só se todos os AC-O passarem.
- Ambientes: `web.mayahtrip.com` (390×844 e desktop 1366×768) e, quando houver build de loja, iOS/Android.

## 8. Premissas e decisões

| ID  | Tipo     | Descrição | Dono | Validação |
| --- | -------- | --------- | ---- | --------- |
| D-1 | decisão | Leitura pública de posts/reviews e «Em alta» (likes + comentários + views, 7 dias; guest = plataforma; fallback semana anterior; secção oculta se vazio) — Jean 02/12/2026 **11:44** (atualiza 10:58); contrato KAN-119 + KAN-147. | Jean | BUSINESS/05, 09; AC-O1; KAN-147 |
| D-2 | decisão | «Ative o GPS» só quando o utilizador está **logado** e a falta de GPS for a causa real do vazio; convidado nunca usa GPS para «Em alta». | issue KAN-132 + Jean 11:44 | print Início guest |
| P-1 | premissa | KAN-119 entregue em staging antes de validar AC-O1 ponta a ponta. | api | curl 200 sem token |
| P-2 | premissa | Cartões 236×330 e layout de Em alta seguem BUSINESS/05 / DESIGN existentes (sem inventar tokens). | design | inspeção visual |

## 9. Impactos

| Área                   | Impacto |
| ---------------------- | ------- |
| Arquitetura/contratos  | cliente chama feed sem token em guest; mapeia DTO público |
| Dados                  | nenhum local obrigatório além de cache de UI |
| UI/UX e acessibilidade | deixa de mostrar vazios falsos; folha de conta em curtir |
| Segurança              | sem enviar token inventado; escritas continuam bloqueadas |
| Observabilidade        | log de rede nas evidências QA |

## 10. Plano de testes

- Widget/unitário: guest ViewModel dispara fetch sem Authorization; curtir abre folha; GPS ausente não força copy «Ative o GPS» quando há dados.
- Integração: mock da API pública → cartões; 401 legado não deve ocorrer após KAN-119.
- Manual 390×844: guest → Início Em alta + Explorar Para você (rede) → curtir → folha; desktop 1366×768.
- Casos de borda: API vazia; API offline; após login o feed autenticado continua a funcionar.

## 11. Riscos e rollback

| Risco | Probabilidade | Impacto | Mitigação |
| ----- | ------------- | ------- | --------- |
| Validar AC-O1 antes da API pública | alta | médio | ordenar KAN-119 primeiro; mock no app |
| Continuar a exigir GPS para Em alta | média | alto | ramo explícito feed global vs. «perto» |
| Folha de conta com motivo errado | baixa | baixo | tabela BUSINESS/04 |

- Rollback: voltar a não chamar feed em guest (não desejável) ou feature flag.
- Critério para abortar: regressão do feed autenticado ou escrita anónima.

## 12. Perguntas em aberto

| Pergunta | Bloqueante? | Dono | Prazo |
| -------- | ----------- | ---- | ----- |
| Logado: «perto de mim» (GPS) vs. bloco «Em alta na semana» — Jean 11:44 confirma GPS só para logado; detalhe de UI autenticada fora do núcleo guest desta spec (KAN-147). | não | produto / QA | KAN-147 / refine-spec |
| Abas Seguindo/Salvos no guest: estado vazio BUSINESS/09 ou abrir folha de conta ao entrar na aba? | não | produto | se o QA reabrir |
| Copy do subtítulo «Os mais curtidos…» actualiza nesta task de app ou noutro ticket de ARB? | não | copy | alinhamento BUSINESS/05 |

## 13. Resultado

Como convidado, Explorar e Início mostram «Para você» e «Em alta» públicos; curtir pede conta; «Ative o GPS» deixa de aparecer quando não for a causa.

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
