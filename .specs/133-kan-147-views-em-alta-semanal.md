# [QA][api-v2+app-v2] Registrar views e recalcular «Em alta» semanal (KAN-147)

- Slug: `kan-147-views-em-alta-semanal`
- Status: `rascunho`
- Data: 2026-12-02
- Última atualização: 2026-12-02
- Responsável: Developer MayahTrip
- Repositório: `mayahtrip-backend` (contrato + ranking + POST view); consumo UI guest/logado no `mayahtrip-app` (implementação posterior)
- Docs relacionados: `.docs/BUSINESS/04-modo-convidado.md`, `.docs/BUSINESS/05-inicio.md` (Em alta), `.docs/BUSINESS/09-explorar-feed.md`, `.docs/PRD.md` §2, `.docs/QA.md`
- Specs relacionadas: atualiza/prevalece sobre `kan-119-feed-publico-convidado` (127) e `kan-132-feed-em-alta-convidado` (128) onde conflitar; irmã desta fila: `kan-148-maya-convidado-offline-i18n`
- ADRs relacionados: nenhum (ranking «Para você» continua ADR 0002)
- Issue: [KAN-147](https://mayahtripdev.atlassian.net/browse/KAN-147) · épico [KAN-7](https://mayahtripdev.atlassian.net/browse/KAN-7)
- Dependência: contrato público de feed/«Em alta» da KAN-119 (`127-kan-119-feed-publico-convidado.md`); UI guest base da KAN-132 (`128-kan-132-feed-em-alta-convidado.md`)

## 1. Contexto

**Problema:** «Em alta» ainda não conta views de forma fiável nem aplica a regra de produto fechada pelo Jean em 02/12/2026 11:44 (Lisboa): likes + comentários + views numa janela de 7 dias, com ranking de plataforma para convidado, fallback para a semana anterior e secção ocultável quando vazia. As specs 127/128 e a proposta `max(...)` da D-3 da 127 ficam desalinhadas.

**Impacto:** ranking incompleto; convidado pode ver copy de GPS indevida; secção «Em alta» pode mentir sobre vazio.

**Fatos:**

1. Decisão Jean 02/12/2026 **11:44** (acima das 127/128): registar views; «Em alta» = likes + comentários + views / 7 dias; guest = plataforma (não GPS); fallback semana anterior; secção some se a plataforma não tiver nada; logado mantém «perto de mim» (GPS).
2. Specs 127/128 e BUSINESS/05 já falavam em likes/comentários/views, mas com fórmula `max` e sem views idempotentes nem fallback.

## 2. Necessidade de negócio

Completar o contrato de «Em alta» do épico KAN-7 (lote 4): métrica de view, ranking justo na semana, comportamento distinto guest vs logado, e UI que não mostra secção vazia. Implementação de código fica nos repos app/backend depois; esta fatia fecha o contrato verificável.

## 3. Objetivo e resultado observável

A API regista views de forma idempotente, calcula «Em alta» com as três métricas na janela de 7 dias (com fallback), devolve lista vazia quando não há itens; o app (guest) mostra ranking de plataforma e oculta a secção quando vazio; logado continua com «perto de mim» (GPS).

## 4. Usuários e permissões

| Persona/papel | O que pode fazer | Restrições |
| ------------- | ---------------- | ---------- |
| Anónimo / convidado | Ver «Em alta» = ranking da **plataforma**; contribuir view via POST público (com identificador de dispositivo) | Sem GPS; sem PII; escrita (like/comentar) continua a exigir conta |
| Conta autenticada | Ver «Em alta» / «perto de mim» com GPS; view contada com `userId` | Rate limit no POST view |
| QA | curl + testes unitários/e2e API; prints app | api-v2 staging; web staging |

## 5. Escopo

### 5.1 Dentro do escopo

- **Backend (`mayahtrip-backend`):**
  - Persistir / agregar **views** por review/post.
  - Endpoint público **POST** de view com **rate limit**.
  - Ranking «Em alta»: janela **7 dias**; score com likes + comentários + views; fallback **semana anterior**; lista vazia se ambos vazios.
  - Guest (sem token): ranking da **plataforma**; logado: ramo «perto de mim» (GPS) mantido.
  - Testes **unitários** e **e2e** no backend cobrindo os AC-O.
- **App (`mayahtrip-app`) — contrato de consumo (implementação posterior no repo do app):**
  - Disparar view quando o post fica visível (≥ 50% por ≥ 1 s) no feed ou ao abrir o detalhe.
  - Gerar e guardar localmente UUID de dispositivo (anónimo); enviar no header do POST view.
  - Convidado: consumir ranking de plataforma; **ocultar** a secção «Em alta» quando a lista vier vazia.
  - Logado: manter «perto de mim» (GPS).

### 5.2 Fora de escopo

- Redefinir ML / ranking «Para você» (ADR 0002).
- Pesos diferentes da soma simples **salvo** se o base já os definir (aí usá-los) — ver D-2.
- Spec irmã desta fila: `kan-148-maya-convidado-offline-i18n` (Maya convidado offline/i18n).
- Copy ARB do subtítulo «Os mais curtidos…» (já sinalizado em BUSINESS/05; pode ser ticket à parte).

## 6. Comportamento esperado

### 6.1 Views

1. View conta quando o post fica **visível** no feed (≥ **50%** da área por ≥ **1 s**) **ou** ao **abrir o detalhe** do post/review.
2. Idempotência: no máximo **1 view** por par `(postId, visualizador)` a cada **24 h**.
3. Visualizador: `userId` se logado; se anónimo, **UUID de dispositivo** gerado e guardado localmente pelo app, enviado num **header** (sem IP nem dados pessoais).
4. `POST` público de view: aceita anónimo (header de dispositivo) ou autenticado; aplica **rate limit**; refresh / reenvio dentro da janela de 24 h **não** incrementa o contador.

### 6.2 Ranking «Em alta»

1. Janela actual = últimos **7 dias** a partir de «agora» (UTC do servidor, a confirmar — ver perguntas).
2. **Proposta técnica (Developer, a confirmar — D-2):**  
   `score = likes_7d + comments_7d + views_7d` (soma simples). Se o base já definir pesos, usá-los em vez da soma 1:1. Desempate: data mais recente do post (`createdAt`/`updatedAt` desc).
3. Se a janela actual não tiver itens com score > 0 (ou elegíveis), usar a **semana anterior** = os **7 dias imediatamente anteriores** à janela actual.
4. Se actual e anterior estiverem vazias: o endpoint público de «Em alta» devolve **lista vazia** (`200` + `[]` / página vazia).
5. **Convidado:** ranking da **plataforma inteira** (não GPS).
6. **Logado:** mantém «perto de mim» (GPS), conforme KAN-127 / fluxo autenticado já existente.

### 6.3 App

1. Convidado no Início: mostra cartões do ranking de plataforma quando a lista tem itens.
2. Lista vazia → **não renderiza** a secção «Em alta na semana».
3. Logado sem GPS e sem dados «perto de mim»: copy «Ative o GPS» só nesse caso (não para guest).

## 7. Critérios de aceite

### Obrigatórios (AC-O)

- [ ] **AC-O1** — Dado um post/review e um visualizador (userId ou UUID de dispositivo), quando o mesmo visualizador dispara view duas vezes em menos de 24 h (ex.: refresh), então o contador de views do post incrementa **no máximo uma vez**; verificado por teste unitário + e2e no backend; ambiente: api-v2 (staging / CI).

- [ ] **AC-O2** — Dado posts com likes, comentários e views distintos na janela de 7 dias, quando se pede o ranking «Em alta», então a ordenação usa as **três métricas** segundo D-2 (soma simples, salvo pesos já definidos no base) e desempate por data mais recente; verificado por teste unitário + e2e no backend; ambiente: api-v2.

- [ ] **AC-O3** — Dado a janela actual (7 dias) sem itens elegíveis e a semana anterior com itens, quando se pede «Em alta», então a resposta contém o ranking da **semana anterior**; verificado por teste unitário + e2e no backend; ambiente: api-v2.

- [ ] **AC-O4** — Dado nem a semana actual nem a anterior com itens, quando se pede o endpoint público de «Em alta», então a resposta é lista vazia e o app **oculta** a secção «Em alta na semana»; verificado por e2e/API (lista vazia) + teste de widget/print no app; ambiente: api-v2 + staging web.

- [ ] **AC-O5** — Dado utilizador **não logado**, quando abre o Início com itens em alta na plataforma, então vê o ranking da **plataforma** (não depende de GPS / locais próximos); verificado por print + log de rede; ambiente: staging `web.mayahtrip.com`, 390×844.

- [ ] **AC-O6** — Dado utilizador **logado**, quando abre o Início, então «Em alta» / perto de mim continua a usar **GPS** (comportamento «perto de mim» mantido); verificado por teste/manual com localização; ambiente: staging app/web conforme build.

### Desejáveis (AC-D)

- [ ] **AC-D1** — Dado POST de view sem identificador de visualizador (sem token e sem header de dispositivo), quando a API recebe o pedido, então rejeita de forma documentada (4xx) sem contar view; verificado por teste HTTP; ambiente: api-v2.

### Como validar (issue)

- Percorrer cada AC-O (PASS/FAIL + evidência); reportar AC-D.
- Aprovação só se todos os AC-O passarem.
- Ambientes: api-v2 (staging) e `web.mayahtrip.com` (390×844 / 1366×768); builds de loja quando existirem para AC-O6.

## 8. Premissas e decisões

| ID  | Tipo     | Descrição | Dono | Validação |
| --- | -------- | --------- | ---- | --------- |
| D-1 | decisão | Jean 02/12/2026 11:44: registar views; «Em alta» = likes + comentários + views / 7d; guest = plataforma; fallback semana anterior; secção oculta se vazio; logado = GPS / perto de mim. Prevalece sobre 127/128. | Jean (produto) | BUSINESS/05, 09; AC-O* |
| D-2 | decisão técnica a confirmar | `score = likes_7d + comments_7d + views_7d`; desempate por data mais recente; «semana anterior» = 7 dias imediatos antes da janela actual. Se o base já definir pesos, usá-los. | Developer → produto | refine-spec / PR API |
| D-3 | decisão técnica a confirmar | Views idempotentes: 1/(post, visualizador)/24h; visualizador = userId ou UUID de dispositivo no header; sem IP/PII; POST público com rate limit; trigger de UI ≥50%/≥1s ou detalhe. | Developer → produto | AC-O1; AC-D1 |
| D-4 | decisão técnica a confirmar | Endpoint público de «Em alta» devolve lista vazia quando actual e anterior vazias; app oculta a secção. | Developer → produto | AC-O4 |
| P-1 | premissa | Nome exacto do header do UUID de dispositivo e path do POST view fecham-se no PR da API se ainda não existirem no módulo. | api | contrato no PR |
| P-2 | premissa | Implementação de código ocorre depois, em `mayahtrip-backend` e `mayahtrip-app`; esta spec é o contrato. | Developer | issues de implementação |

## 9. Impactos

| Área                   | Impacto |
| ---------------------- | ------- |
| Arquitetura/contratos  | POST view público; ranking «Em alta» com fallback; header de dispositivo anónimo |
| Dados                  | armazenamento de views / agregados 7d; chave (postId, viewerKey, day-bucket ou timestamp da última view) |
| UI/UX e acessibilidade | secção «Em alta» condicional; guest sem GPS; logado mantém perto de mim |
| Segurança              | sem IP/PII no viewer anónimo; rate limit; não expor dados pessoais no ranking |
| Observabilidade        | correlation id; métricas de rate limit / rejeições do POST view |

## 10. Plano de testes

- Unitário (backend): idempotência 24 h; score com três métricas; fallback semana anterior; lista vazia.
- E2E (backend): POST view → ranking reflecte view; segundo POST mesma chave não incrementa; guest ranking sem geo; logado com geo (smoke).
- Widget/app: secção oculta com `[]`; guest não pede GPS para Em alta; disparo de view na visibilidade/detalhe (pode ser ticket de implementação app).
- Manual 390×844: guest Início com e sem dados; logado com GPS off/on.
- Casos de borda: header ausente; rate limit; post removido/moderado não conta / não aparece.

## 11. Riscos e rollback

| Risco | Probabilidade | Impacto | Mitigação |
| ----- | ------------- | ------- | --------- |
| Inflação de views por UUID rotativo | média | médio | rate limit + 24 h; monitorar |
| Confirmar soma vs pesos atrasar implementação | média | baixo | D-2 marcada a confirmar; default = soma |
| Regressão do ranking logado (GPS) | média | alto | AC-O6 + testes de regressão |

- Rollback: desactivar POST view / feature flag; voltar ranking só likes+comentários se necessário.
- Critério para abortar: vazamento de PII ou ranking guest a exigir GPS.

## 12. Perguntas em aberto

| Pergunta | Bloqueante? | Dono | Prazo |
| -------- | ----------- | ---- | ----- |
| Confirmar D-2 (soma 1:1) vs pesos já existentes no base/código? | não | produto / api | refine-spec / PR |
| Nome do header do UUID e path exacto do POST view? | não | Developer | PR API |
| Fuso da janela de 7 dias (UTC vs timezone do utilizador)? | não | api | PR API |
| Limiar mínimo de score para entrar no ranking (0 conta ou só >0)? | não | produto | refine-spec |

## 13. Resultado

Views idempotentes alimentam «Em alta» (likes+comentários+views / 7d) com fallback de semana e secção ocultável; convidado vê a plataforma; logado mantém perto de mim.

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
