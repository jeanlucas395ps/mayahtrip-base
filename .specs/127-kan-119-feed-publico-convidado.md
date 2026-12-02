# [QA][api-v2] Permitir leitura pública do feed e de «Em alta» para o convidado (KAN-119)

- Slug: `kan-119-feed-publico-convidado`
- Status: `rascunho`
- Data: 2026-12-02
- Última atualização: 2026-12-02 (Jean 11:44: views registadas; «Em alta» = likes+comentários+views / 7d; guest=plataforma; fallback semana anterior — detalhe em KAN-147)
- Responsável: Developer MayahTrip
- Repositório: `mayahtrip-backend`
- Docs relacionados: `.docs/BUSINESS/04-modo-convidado.md`, `.docs/BUSINESS/05-inicio.md` (Em alta), `.docs/BUSINESS/09-explorar-feed.md`, `.docs/PRD.md` §2 (Visitante), `.docs/QA.md`
- Specs relacionadas: irmã app `kan-132-feed-em-alta-convidado` (consome este contrato); evolução views/ranking `kan-147-views-em-alta-semanal` (KAN-147; prevalece onde conflitar); irmãs desta fila: `kan-127-maya-convidado`, `kan-129-catalogo-lugares-hml`
- ADRs relacionados: nenhum (ranking «Para você» heurístico já em ADR 0002 — não redefine ML)
- Issue: [KAN-119](https://mayahtripdev.atlassian.net/browse/KAN-119) · épico [KAN-7](https://mayahtripdev.atlassian.net/browse/KAN-7)
- Dependência: nenhuma (a task de app KAN-132 depende desta)

## 1. Contexto

**Problema:** GET `/v1/feed` está sob `AccessTokenGuard` na classe do controller e responde **401** sem token. O app como convidado não tem endpoint público: Explorar mostra «Nada por aqui» e o Início «Nada em alta por perto ainda». O PRD §2 define que o Visitante explora Início, busca, feed e página do lugar sem conta. A busca pública (`GET /v1/catalog/places`) já prova que leitura anónima é viável.

**Impacto:** convidado sem conteúdo de comunidade no primeiro uso; compromete aquisição.

**Fatos observados (api-v2 staging):**

1. `GET https://api-v2.mayahtrip.com/v1/feed?aba=para-voce` → 401 `{"message":"Não foi possível entrar."}` (~1,0 s), `correlationId=e9fe08fb-e8cb-4b08-9988-c8b68b8b6824`.
2. `GET /feed` (sem `/v1`) → 404.
3. App guest: sem chamada de feed; estados vazios (prints `30-guest-explorar.png`, `02-guest-after-click.png`).

**Hipótese (não bloqueante):** controller inteiro com `AccessTokenGuard`; use case exige `contaId`.

## 2. Necessidade de negócio

Cumprir a promessa do modo convidado (PRD §2 / BUSINESS/04): leitura pública e paginada do feed «Para você» e do ranking «Em alta na semana», sem token. Escrita (curtir/salvar/seguir/comentar) continua a exigir conta.

## 3. Objetivo e resultado observável

Sem `Authorization`: `GET /v1/feed?aba=para-voce` (e leitura de «Em alta») devolve **200** com lista paginada, sem campos pessoais indevidos de terceiros; `POST .../likes` continua **401**; o app guest consegue ver conteúdo quando a task de app consumir o contrato (AC-O3 depende do app).

## 4. Usuários e permissões

| Persona/papel | O que pode fazer | Restrições |
| ------------- | ---------------- | ---------- |
| Anónimo / convidado | Ler feed «para-voce» e «Em alta» públicos, paginados | Sem personalização por conta; sem seguir/salvos; sem escrita |
| Conta autenticada | Ler (com personalização quando aplicável) + escrever | «seguindo» e «salvos» só com token |
| QA | curl mascarado + prints (com app) | api-v2 staging; web staging |

## 5. Escopo

### 5.1 Dentro do escopo

- **Somente API** (`mayahtrip-backend`):
  - Leitura **pública** (sem token) de posts/reviews: feed **«Para você»** e ranking **«Em alta na semana»** (janela **últimos 7 dias**).
  - Somente leitura; **paginado**; métricas agregadas (likes/comentários/views) **sem** dados pessoais indevidos de terceiros.
  - Escrita (`POST` likes e afins) continua **401** sem token.
  - Abas **seguindo** e **salvos** continuam a exigir autenticação (401 sem token).
- Rate limit existente pode aplicar-se (observado `X-RateLimit-Limit: 120`).

### 5.2 Fora de escopo

- Mudanças de UI no app (KAN-132 / `kan-132-feed-em-alta-convidado`).
- ML / redefinição do ranking «Para você» autenticado (ADR 0002).
- Desempate fino e quantidade exacta exibida no carrossel do Início além do mínimo verificável — ver decisão técnica D-3 e pergunta.
- Specs irmãs: `kan-127-maya-convidado`, `kan-132-feed-em-alta-convidado`, `kan-129-catalogo-lugares-hml`.

## 6. Comportamento esperado

1. **Decisão Jean (02/12/2026 10:58):** todo review/post é **público** para leitura (sem token); curtir/salvar/seguir/comentar exigem conta.
2. `GET /v1/feed?aba=para-voce` **sem** `Authorization` → **200**, lista paginada de publicações públicas (feed global / sem personalização por `contaId`).
3. Leitura de **«Em alta na semana»**: ranking na janela dos **últimos 7 dias** (sempre semanal) combinando **likes + comentários + views**. **Jean 02/12/2026 11:44 (prevalece):** sem token = ranking da **plataforma** (não GPS); se a semana actual estiver vazia, fallback para a **semana anterior**; lista vazia se ambos vazios (o app oculta a secção — KAN-147 / KAN-132). Registo de views e fórmula de score: **KAN-147** (esta spec só garante leitura pública do ranking; D-3 abaixo fica **superseded** pela proposta da KAN-147). Exposição via o contrato de feed/ranking que a API já tiver (ou query/aba dedicada); se não houver rota nomeada, a implementação escolhe o caminho mínimo compatível com o app (documentar no PR de API).
4. `POST /v1/posts/{id}/likes` (e outras escritas) **sem** token → **401**.
5. Resposta pública: paginação `page` / `pageSize` com **limite máximo** (AC-D1).
6. Conteúdo removido/moderado não entra (já BUSINESS painel); posts de bloqueados só relevam com sessão — anónimo vê o feed público global.

## 7. Critérios de aceite

### Obrigatórios (AC-O)

- [ ] **AC-O1** — Dado request sem Authorization, quando `GET /v1/feed?aba=para-voce`, então 200 com lista paginada de publicações, sem campos pessoais indevidos de terceiros; verificado por curl mascarado + resposta; ambiente: api-v2 (staging).

- [ ] **AC-O2** — Dado request sem Authorization, quando `POST /v1/posts/{id}/likes`, então continua 401; verificado por curl mascarado; ambiente: api-v2 (staging).

- [ ] **AC-O3** — Dado o app como convidado, quando abre Explorar e Início, então vê vídeos em «Para você» e cartões em «Em alta na semana» (**depende da task do app** KAN-132); verificado por prints; ambiente: staging `web.mayahtrip.com`.

### Desejáveis (AC-D)

- [ ] **AC-D1** — Dado resposta pública, quando é paginada, então suporta `page`/`pageSize` com limite máximo; verificado por curl; ambiente: api-v2 (staging).

### Como validar (issue)

- Percorrer cada AC-O (PASS/FAIL + evidência); reportar AC-D (feito / não feito / N/A).
- Aprovação só se todos os AC-O passarem.
- Ambientes: `web.mayahtrip.com` (390×844 e 1366×768) e, quando houver build de loja, iOS/Android (para AC-O3 com app).

## 8. Premissas e decisões

| ID  | Tipo     | Descrição | Dono | Validação |
| --- | -------- | --------- | ---- | --------- |
| D-1 | decisão | Todo review e post é **público** (leitura sem token, só leitura, paginada). Curtir/salvar/seguir/comentar exigem conta. | Jean (produto), 02/12/2026 10:58 | AC-O1 / AC-O2; BUSINESS/09 |
| D-2 | decisão | «Em alta» combina **likes + comentários + views** na **semana** (últimos 7 dias). Convidado = ranking da plataforma; logado = perto de mim (GPS); fallback semana anterior; secção oculta se vazio. | Jean (produto), 02/12/2026 **11:44** (atualiza 10:58) | BUSINESS/05; KAN-147 |
| D-3 | decisão técnica **superseded** | A proposta `max(likes_7d, comments_7d, views_7d)` desta spec fica **substituída** pela soma simples da KAN-147 (`score = likes_7d + comments_7d + views_7d`, desempate por data). Manter só como histórico. | Developer / produto | ver D-* da `133-kan-147-views-em-alta-semanal` |
| P-1 | premissa | Guard opcional (token válido personaliza; ausente = feed global) é caminho sugerido; implementação escolhe o padrão Nest já usado noutras rotas públicas. | api | code review |
| P-2 | premissa | AC-O3 só passa após KAN-132 consumir o endpoint; esta spec entrega o contrato HTTP. | app | KAN-132 |

## 9. Impactos

| Área                   | Impacto |
| ---------------------- | ------- |
| Arquitetura/contratos  | rotas de leitura do módulo comunidade públicas ou com guard opcional; contrato de «Em alta» |
| Dados                  | agregados semanais likes/comentários/views; sem PII extra |
| UI/UX e acessibilidade | nenhum nesta fatia (API) |
| Segurança              | leitura anónima só de conteúdo já público; escrita continua autenticada; rate limit |
| Observabilidade        | correlation id nas respostas; sem token no log |

## 10. Plano de testes

- Unitário/use case: feed sem `contaId` devolve página; likes sem auth rejeitado.
- Integração HTTP: curl AC-O1/AC-O2/AC-D1 em staging; pagination bounds.
- Manual app: AC-O3 após KAN-132.
- Casos de borda: `aba=seguindo`/`salvos` sem token → 401; pageSize acima do máximo → rejeição ou clamp documentado.

## 11. Riscos e rollback

| Risco | Probabilidade | Impacto | Mitigação |
| ----- | ------------- | ------- | --------- |
| Expor campo pessoal (e-mail, etc.) no DTO público | média | alto | whitelist de campos no mapper público |
| Fórmula D-3 divergir do que o produto quer depois | média | médio | marcada como «a confirmar»; fácil trocar score |
| App ainda não chama o endpoint (AC-O3) | alta até KAN-132 | médio | AC-O1/O2 aprovam API; O3 rastreia dependência |

- Rollback: voltar a exigir token nas rotas de leitura (feature flag ou revert do guard).
- Critério para abortar: vazamento de PII ou escrita anónima possível.

## 12. Perguntas em aberto

| Pergunta | Bloqueante? | Dono | Prazo |
| -------- | ----------- | ---- | ----- |
| Fórmula de score e views idempotentes: fechadas na KAN-147 (soma simples a confirmar). | não | produto / Developer | KAN-147 |
| «Em alta» é query do mesmo `GET /v1/feed` (ex. `aba=em-alta`) ou endpoint dedicado já existente a documentar? | não | Developer | no PR de implementação |
| Quantidade máxima devolvida / pageSize default do carrossel Início (protótipo mostra 4)? | não | produto | se o app precisar de contrato explícito |
| Campos exactos do DTO público (avatar URL, @handle, contagens) — alinhar ao app actual? | não | api + app | contrato no PR |

## 13. Resultado

Sem token, a API devolve feed «Para você» e «Em alta» (7 dias, likes/comentários/views) em leitura paginada; escritas continuam 401.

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
