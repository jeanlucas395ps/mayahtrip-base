# [Velocidade][api-v2] Reduzir a latência da busca de cidades GET /v1/geography/cities?q= (KAN-136)

- Slug: `kan-136-latencia-busca-cidades`
- Status: `rascunho`
- Data: 2026-12-02
- Última atualização: 2026-12-02
- Responsável: Developer MayahTrip
- Repositório: `mayahtrip-backend`
- Docs relacionados: `.docs/BUSINESS/14-nova-viagem.md`, `.docs/QA.md`, `.docs/ARCHITECTURE.md`, `.docs/TECH/TECH.md`
- Specs relacionadas: irmãs do lote 5 (KAN-134): `kan-138-arranque-frio-login-web`, `kan-137-compressao-cache-api-publica`, `kan-140-lcp-login-admin-painel`, `kan-139-lcp-entrar-site-planos`
- ADRs relacionados: nenhum
- Issue: [KAN-136](https://mayahtripdev.atlassian.net/browse/KAN-136) · épico [KAN-134](https://mayahtripdev.atlassian.net/browse/KAN-134)
- Dependência: nenhuma (entre as specs deste lote); relacionada KAN-115 (disparo da busca no app) e KAN-65 (piso VPS) — não bloqueantes

## 1. Contexto

**Problema:** no passo 1 do assistente «Nova viagem», o texto digitado chama `GET /v1/geography/cities?q=…` (alias `/geography/destinations`). A busca leva cerca de 1,0 s a mais que o piso de rede, enquanto os endpoints geográficos sem busca (`cities/popular`, `countries/popular`, `continents`, `cities/:id`) respondem no piso (≈ 300–320 ms). A causa é o custo da consulta de busca, não a rede nem o proxy. Hoje o app ainda não dispara essa busca (KAN-115); quando for corrigido, cada tecla vai pagar este custo.

**Quem sente:** viajante no fluxo crítico «Criar viagem em 4 passos» (QA.md §4, item 5); cada busca demora 1,3–1,6 s com conexão reaproveitada e 2,1 s p50 (p95 3,0 s) com conexão nova — sensação de campo travado.

**Fatos (medição QA, 2026-12-01, 19:42–19:51, Europe/Lisbon):**

- Superfície: api-v2 `GET https://api-v2.mayahtrip.com/v1/geography/cities?q={termo}&idioma=pt-BR` e `GET /v1/geography/destinations?q={termo}`; HML; público, sem Authorization; 200 em todas as amostras; resposta 1,6–32 KB.
- Box QA: piso de rede ≈ 310–340 ms; TLS a frio 600–850 ms.
- `q=lisb`: p50 1 369 ms, p95 1 515 ms (n=10, conexão reaproveitada); `q=paris`: p50 1 342 ms, p95 1 548 ms; `destinations?q=rom`: p50 1 558 ms, p95 1 687 ms (32 KB).
- Conexão nova a cada requisição, `q=lisb`: p50 2 094 ms, p95 3 029 ms (n=10).
- Referência sem busca: `cities/popular` p50 302 ms; `cities/:id` p50 310 ms; piso (404) p50 338 ms.
- Stack: NestJS + TypeORM/Postgres; `buscarDestinos` faz COUNT + lista com LEFT JOIN em `geographic_translations` e EXISTS em `geographic_aliases`; ILIKE com ESCAPE em `c.name`, `COALESCE(tc.translated_name,'')`, `a.alias`.
- Já existe `cities_name_trgm_idx` (migration `1794852431572-CatalogoBuscaIndices.ts`); não há índice trigram em `geographic_translations.translated_name` nem em `geographic_aliases.alias`.

**Hipótese / causa raiz:** o OR com COALESCE e o EXISTS impedem o uso do índice trigram de `cities.name`; translations/aliases sem índice trigram → varredura sequencial e ordenação com CASE. Hipótese a confirmar com `EXPLAIN ANALYZE` no HML (QA sem acesso ao banco).

## 2. Necessidade de negócio

Levar o p95 da busca de cidades para ≤ 700 ms medido do mesmo box (≈ 400 ms acima do piso de rede), sem mudar o resultado nem a ordenação, antes do app passar a chamar a busca a cada tecla (KAN-115).

## 3. Objetivo e resultado observável

Com a mesma massa de dados HML e `idioma=pt-BR`, para `q=lisb`, `q=paris` e `q=rom` (conexão reaproveitada, n=10 após 1 fria): p95 ≤ 700 ms e HTTP 200; ordem e total dos resultados preservados (Lisboa primeiro para `lisb`; ordem exacto → prefixo → demais).

Entregável: PR em `mayahtrip-backend` com índice(s) via migration TypeORM (com `down`) e/ou ajuste da consulta, mais a nova medição anexada.

## 4. Usuários e permissões

| Persona/papel | O que pode fazer | Restrições |
| ------------- | ---------------- | ---------- |
| Viajante (app-v2, passo 1) | Receber sugestões de cidade mais depressa ao digitar | Endpoint público; sem Authorization |
| QA | Medir com curl -w no HML | Piso de rede do cliente ≤ 350 ms |
| Developer | Migration + consulta; medir localmente e no HML | Sem mudar ordem/total dos resultados |

## 5. Escopo

### 5.1 Dentro do escopo

- Somente `mayahtrip-backend` (api-v2 / Postgres):
  1. Consulta `buscarDestinos` (COUNT + lista) e/ou índices em `geography.cities`, `geographic_translations` e `geographic_aliases`.
  2. Índices via **migration TypeORM escrita à mão** (projeto não usa `migration:generate`), **com `down`**.
  3. Paginação continua a funcionar; ordem e total dos resultados **sem mudança** (ou app continua a paginar sem quebrar).
  4. `EXPLAIN (ANALYZE, BUFFERS)` das duas consultas (evidência AC-D2).
  5. Opcional sugerido na issue: total estimado ou LIMIT+1; cache curto em memória para termos repetidos — só se não alterar ordem/total observável nos AC-O.

Caminhos prováveis: `src/modules/geografia/infrastructure/persistence/geografia-pg.repositorio.ts`; migrations em `src/modules/admin/infrastructure/persistence/migrations/`.

### 5.2 Fora de escopo

- Corrigir a busca no app (KAN-115).
- Cache de CDN; mudar a regra de relevância.
- VPS, Apache, DNS, CDN e Brotli no servidor (KAN-75, KAN-65) — dependência externa (piso ≈ 1 s a frio da VPS não é tratado aqui), não bloqueante.
- Specs irmãs: `kan-138-arranque-frio-login-web`, `kan-137-compressao-cache-api-publica`, `kan-140-lcp-login-admin-painel`, `kan-139-lcp-entrar-site-planos`.

## 6. Comportamento esperado

1. `GET /v1/geography/cities?q=&idioma=&page=&pageSize=` (e alias destinations) responde 200 com a mesma semântica de ordenação: exacto → prefixo → demais.
2. Para `q=lisb`, o primeiro item continua a ser Lisboa; o `total` (ou a paginação equivalente) não quebra o cliente.
3. Índices novos entram por migration com `up`/`down`; `npm run migration:run` / `migration:revert` aplicáveis.
4. Sem alteração de contrato JSON além do necessário para performance (preferência: zero mudança de shape).
5. Endpoints geográficos sem busca permanecem no piso (regressão: não piorar).

## 7. Critérios de aceite

### Obrigatórios (AC-O)

- [ ] **AC-O1** — Dado o HML com a mesma massa de dados e a busca `q=lisb`, `q=paris` e `q=rom` (`idioma=pt-BR`), quando se faz 1 requisição fria e 10 sequenciais na mesma conexão com curl -w para cada termo, então o p95 do tempo total de cada termo é ≤ 700 ms e todas as respostas são 200; evidência: saída do curl -w (ttfb/total) das 10 amostras por termo, com a mediana e o p95 calculados; ambiente: HML, api-v2, a partir de um cliente com piso de rede ≤ 350 ms.

- [ ] **AC-O2** — Dado a busca com `q=lisb` antes e depois da mudança, quando se comparam o JSON de `items` (ids e ordem) e o `total`, então o primeiro item é Lisboa, a ordem exacto → prefixo → demais é mantida e o total é igual ao anterior (ou o app continua paginando sem quebrar); evidência: diff dos JSON antes/depois; ambiente: HML.

### Desejáveis (AC-D)

- [ ] **AC-D1** — Dado a mesma carga de teste, quando se mede `q=lisb` com conexão nova a cada requisição (n=10), então p95 ≤ 1 500 ms (hoje 3 029 ms); evidência: curl -w; ambiente: HML.

- [ ] **AC-D2** — Dado um `EXPLAIN ANALYZE` da consulta, quando se anexa à task, então o plano mostra uso de índice nas três tabelas; evidência: texto do plano sem dados de utilizador; ambiente: HML.

## 8. Premissas e decisões

| ID  | Tipo     | Descrição | Dono | Validação |
| --- | -------- | --------- | ---- | --------- |
| P-1 | premissa | Massa de dados HML estável entre medições antes/depois | Ops / QA | Comparar `total` e amostra de ids |
| P-2 | premissa | Cliente de medição com piso de rede ≤ 350 ms (igual ao método QA) | QA / Developer | curl 404 / estático de referência |
| P-3 | premissa | KAN-115 corrige o disparo no app; esta fatia só o custo no servidor | Orquestrador | Issue KAN-115 |
| D-1 | decisão | Índices via migration TypeORM com `down`; sem mudar a ordem nem o total dos resultados | Pedido lote 5 | AC-O2 + review da migration |
| D-2 | decisão | VPS/Apache/CDN/Brotli fora; latência de piso KAN-65 é dependência externa não bloqueante | Pedido lote 5 | Escopo §5.2 |

## 9. Impactos

| Área                   | Impacto |
| ---------------------- | ------- |
| Arquitetura/contratos  | Contrato HTTP inalterado se só índices/consulta interna |
| Dados                  | Novos índices GIN trigram (provável) em translations/aliases; migration reversível |
| UI/UX e acessibilidade | App sente latência menor no passo 1; UI não muda nesta fatia |
| Segurança              | Endpoint público; não cachear dados de utilizador |
| Observabilidade        | Anexar curl -w e EXPLAIN sem PII |

## 10. Plano de testes

- **Agente (antes/depois reprodutível):** API local com banco de teste; `npm run migration:run`; autocannon ou curl -w (1 fria + 10 sequenciais) para `lisb`/`paris`/`rom`; diff JSON de `items`/`total`; `EXPLAIN ANALYZE` local; `npm run migration:revert` para validar `down`.
- Integração: Vitest/supertest da busca se já existir cobertura; regressão de ordenação.
- Manual: não se aplica UI nesta fatia.
- **HML (oficial QA):** curl -w com n ≥ do «antes»; PASS/FAIL AC-O; reportar AC-D.
- Casos de borda: termo vazio/curto; página > 1; alias destinations vs cities.
- Ferramentas: curl -w, EXPLAIN ANALYZE.

## 11. Riscos e rollback

| Risco | Probabilidade | Impacto | Mitigação |
| ----- | ------------- | ------- | --------- |
| Índice muda plano mas não atinge p95 ≤ 700 ms | média | médio | Ajustar consulta (COUNT/LIMIT+1) sem mudar ordem |
| `down` incompleto | baixa | médio | Testar `migration:revert` no banco de teste |
| Mudança acidental de ordenação | média | alto | AC-O2 com diff JSON obrigatório |
| EXPLAIN no HML sem acesso ao banco pelo QA | alta | baixo | Developer anexa plano; AC-D2 desejável |

- Rollback: `npm run migration:revert` + revert do PR.
- Critério para abortar: AC-O2 falha (ordem/total) ou p95 piora sem hipótese clara.

## 12. Perguntas em aberto

| Pergunta | Bloqueante? | Dono | Prazo |
| -------- | ----------- | ---- | ----- |
| Acesso Developer ao Postgres HML para EXPLAIN (AC-D2) | não | Ops / Jean | na implementação |
| Adoptar LIMIT+1 / total estimado vs COUNT(*) exacto | não | Developer | se p95 não fechar só com índices |
| Cache em memória de termos repetidos (TTL) | não | Developer | opcional após índices |

## 13. Resultado

Busca de cidades em HML com p95 ≤ 700 ms (conexão reaproveitada) para lisb/paris/rom, sem mudar ordem nem total, via migration TypeORM reversível.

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
