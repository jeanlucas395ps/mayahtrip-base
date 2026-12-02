# [Velocidade][api-v2] Ativar compressão e Cache-Control/ETag nas respostas públicas de geografia, catálogo e capas (KAN-137)

- Slug: `kan-137-compressao-cache-api-publica`
- Status: `rascunho`
- Data: 2026-12-02
- Última atualização: 2026-12-02
- Responsável: Developer MayahTrip
- Repositório: `mayahtrip-backend`
- Docs relacionados: `.docs/QA.md`, `.docs/ARCHITECTURE.md`, `.docs/BUSINESS/14-nova-viagem.md`
- Specs relacionadas: irmãs do lote 5 (KAN-134): `kan-138-arranque-frio-login-web`, `kan-136-latencia-busca-cidades`, `kan-140-lcp-login-admin-painel`, `kan-139-lcp-entrar-site-planos`
- ADRs relacionados: nenhum
- Issue: [KAN-137](https://mayahtripdev.atlassian.net/browse/KAN-137) · épico [KAN-134](https://mayahtripdev.atlassian.net/browse/KAN-134)
- Dependência: nenhuma bloqueante; relacionadas KAN-75 (estáticos) e KAN-65 (VPS) — externas

## 1. Contexto

**Problema:** as respostas públicas da API (JSON de geografia e catálogo e as capas JPEG) saem sem `Content-Encoding` mesmo com `Accept-Encoding: gzip, br`, e sem `Cache-Control`. O JSON de `/geography/countries` chega com 54 338 bytes (gzip -6 reduziria para 9 782 B, −82 %); `/geography/destinations?q=rom` chega com 32 123 B (gzip: 4 542 B). As capas de cidade e de lugar são JPEG 800×451 de ≈ 114 KB, sem `Cache-Control` nem `ETag`, e o app mostra em cartões pequenos. Só existe ETag fraco nos JSON, e o cliente ainda paga a ida e volta de ≈ 300 ms para revalidar. A KAN-75 trata de compressão e cache dos estáticos (web, painel, admin-painel); a API não está coberta.

**Quem sente:** cada tela do app que lista países, destinos, lugares ou capas baixa 5–10× mais bytes que o necessário em rede móvel e refaz o download das capas a cada abertura. Em 4G lento, 114 KB por capa × 6 populares ≈ 0,7 MB só de imagens no passo 1 do assistente.

**Fatos (medição QA, 2026-12-01, 19:41–19:52, Europe/Lisbon, n=10 por endpoint):**

- `GET /geography/countries`: 54 338 B transferidos (`Accept-Encoding gzip,br`; sem `Content-Encoding`), p50 363 ms / p95 383 ms.
- `/geography/destinations?q=rom`: 32 123 B; `/catalog/places?q=museu`: 19 815 B; `/catalog/places/:id`: 22 917 B.
- Capa de cidade 113 976 B (p50 387 ms); capa de lugar 114 780 B 800×451 (p50 487 ms); nenhuma com `Cache-Control` ou `ETag`.
- Estimativa: gzip -6 de countries = 9 782 B.
- Resposta atual JSON: `Content-Type application/json`, ETag fraco (`W/"…"`), sem `Content-Encoding`, sem `Cache-Control`; capas `image/jpeg` sem ETag nem Cache-Control; HTTP/1.1.
- Stack: NestJS 11 + TypeORM/Postgres, Apache 2.4.58 na frente (`X-Powered-By Express`).

**Hipótese / causa raiz:** nenhuma camada comprime JSON (sem middleware `compression` no Nest; Apache só comprime estáticos) e os controllers não definem `Cache-Control`; as capas vêm do armazenamento e são reenviadas inteiras a cada pedido.

## 2. Necessidade de negócio

Reduzir os bytes transferidos e permitir cache de cliente/CDN nos dados públicos, **sem cachear nada autenticado**, melhorando o passo 1 do assistente e listagens em rede móvel.

## 3. Objetivo e resultado observável

- Com `Accept-Encoding: gzip, br`, `GET /v1/geography/countries?idioma=pt-BR` devolve `Content-Encoding` gzip ou br e ≤ 12 000 bytes transferidos.
- Todos os GET públicos de geografia, catálogo e capas trazem `Cache-Control`; capas trazem `ETag` e `max-age` ≥ 86 400; rotas autenticadas **nunca** recebem `Cache-Control: public`.
- Cliente sem `Accept-Encoding` continua a receber 200 com o mesmo JSON.

Entregável: PR em `mayahtrip-backend` com middleware de compressão NestJS e cabeçalhos nas rotas públicas, com medição de bytes antes/depois.

## 4. Usuários e permissões

| Persona/papel | O que pode fazer | Restrições |
| ------------- | ---------------- | ---------- |
| Viajante (cliente app, rotas públicas) | Baixar JSON/capas menores e cacheáveis | Só rotas públicas listadas |
| Conta autenticada | Continua sem cache público em `/v1/trips`, `/v1/me/profile`, etc. | `no-store` ou sem cache público |
| QA / Developer | Validar cabeçalhos e bytes com curl | Mascarar tokens nas evidências |

## 5. Escopo

### 5.1 Dentro do escopo

- Somente `mayahtrip-backend` (api-v2):
  1. **Compressão no NestJS** via middleware `compression`, **apenas para respostas acima de ≈ 1 KB** — **não** no Apache.
  2. `Cache-Control: public` **somente** nas rotas públicas de **geografia**, **catálogo** e **capas** (ex.: `max-age=300, stale-while-revalidate` nos JSON públicos estáveis; capas com cache longo).
  3. Rotas autenticadas (ex.: `/v1/trips`, `/v1/me/profile`) **nunca** recebem `Cache-Control: public` — usar `no-store` ou omitir cache público.
  4. **ETag** nas capas (forte); `Cache-Control` com `max-age` ≥ 86 400 nas capas.
  5. Opcional (AC-D1): variante menor da capa (≤ 400 px, WebP) ≤ 40 KB.
  6. Medição de bytes antes/depois anexada ao PR.

Caminhos prováveis: `src/common/http/preparar-aplicacao.ts`; `geografia.controller.ts`; `catalogo.controller.ts` (capas como `StreamableFile`).

Rotas alvo (públicas): `GET /v1/geography/countries`, `/v1/geography/destinations`, `/v1/geography/cities`, `/v1/catalog/places`, `/v1/catalog/places/:id` e as rotas `…/cover`.

### 5.2 Fora de escopo

- Estáticos web/painel/admin, CDN/Cloudflare, Brotli no servidor Apache (KAN-75) — dependência externa; tudo que dependa de SSH ou log do servidor fica registado como dependência externa, sem bloquear o resto.
- VPS, DNS (KAN-65 / KAN-75).
- Respostas autenticadas (exceto garantir que **não** ganham cache público).
- Specs irmãs: `kan-138-arranque-frio-login-web`, `kan-136-latencia-busca-cidades`, `kan-140-lcp-login-admin-painel`, `kan-139-lcp-entrar-site-planos`.
- Alterar `CORS_ALLOWED_ORIGINS`.

## 6. Comportamento esperado

1. Pedido com `Accept-Encoding: gzip, br` a JSON público ≥ ≈ 1 KB: resposta com `Content-Encoding: gzip` ou `br` e corpo comprimido.
2. Pedido sem `Accept-Encoding`: 200, corpo JSON idêntico ao actual (regressão).
3. GET públicos de geografia/catálogo/capas: cabeçalho `Cache-Control` presente; capas também `ETag` e `max-age` ≥ 86 400.
4. GET autenticados de exemplo (`/v1/trips`, `/v1/me/profile`): **sem** `Cache-Control: public` (preferência `no-store` ou equivalente sem cache partilhável).
5. Compressão implementada no NestJS (`prepararAplicacao` / middleware), não via `mod_deflate`/`mod_brotli` do Apache nesta fatia.
6. Variável `CORS_ALLOWED_ORIGINS` inalterada.

## 7. Critérios de aceite

### Obrigatórios (AC-O)

- [ ] **AC-O1** — Dado `Accept-Encoding: gzip, br`, quando se faz `GET /v1/geography/countries?idioma=pt-BR`, então a resposta tem `Content-Encoding` gzip ou br e o tamanho transferido é ≤ 12 000 bytes; evidência: `curl -sS -D- -o /dev/null -H "Accept-Encoding: gzip, br" -w "%{size_download}"`; ambiente: HML.

- [ ] **AC-O2** — Dado os GET públicos de geografia e catálogo e as capas, quando se consultam os cabeçalhos, então todos trazem `Cache-Control` e as capas trazem `ETag` e `max-age` ≥ 86 400, e nenhuma rota autenticada (ex.: `/v1/trips`, `/v1/me/profile`) passa a ter `Cache-Control: public`; evidência: `curl -sSI` de cada rota (mascarar tokens); ambiente: HML.

- [ ] **AC-O3** — Dado um cliente sem compressão (sem `Accept-Encoding`), quando se faz o mesmo GET, então a resposta continua 200 com o mesmo JSON (regressão); evidência: curl sem o cabeçalho, comparar o corpo; ambiente: HML.

### Desejáveis (AC-D)

- [ ] **AC-D1** — Dado a capa de cidade, quando se pede a variante pequena, então ≤ 40 KB para 400 px de largura (hoje 114 KB); evidência: curl -w `size_download`; ambiente: HML.

## 8. Premissas e decisões

| ID  | Tipo     | Descrição | Dono | Validação |
| --- | -------- | --------- | ---- | --------- |
| D-1 | decisão | Compressão no NestJS (`compression`), só respostas ≳ 1 KB; **não** no Apache | Pedido lote 5 | Review de `prepararAplicacao` / middleware |
| D-2 | decisão | `Cache-Control: public` só em geografia, catálogo e capas públicas; autenticadas com `no-store` ou sem cache público | Pedido lote 5 | AC-O2 |
| D-3 | decisão | ETag (forte) nas capas; `max-age` ≥ 86 400 | Issue KAN-137 | AC-O2 |
| D-4 | decisão | Apache/CDN/Brotli de servidor e estáticos ficam na KAN-75 — dependência externa não bloqueante | Pedido lote 5 | Escopo §5.2 |
| P-1 | premissa | Alvo bytes: countries ≤ 12 KB transferidos; destinations?q=rom ≤ 6 KB (meta de produto; AC-O1 formaliza countries) | QA | curl size_download |
| P-2 | premissa | Não alterar `CORS_ALLOWED_ORIGINS` | Developer | Diff |

## 9. Impactos

| Área                   | Impacto |
| ---------------------- | ------- |
| Arquitetura/contratos  | Cabeçalhos HTTP novos; corpo comprimido quando negociado; shape JSON inalterado |
| Dados                  | Sem schema; opcional variante de capa (AC-D1) |
| UI/UX e acessibilidade | Menos bytes no app; UI inalterada |
| Segurança              | Proibido cache público em rotas autenticadas; mascarar tokens nas evidências |
| Observabilidade        | Medição size_download / cabeçalhos |

## 10. Plano de testes

- **Agente (antes/depois reprodutível):** API local; curl com e sem `Accept-Encoding` em countries/destinations/places/covers; verificar `Content-Encoding`, `size_download`, `Cache-Control`, `ETag`; curl autenticado (token de teste) em `/v1/trips` e `/v1/me/profile` para garantir ausência de `Cache-Control: public`; comparar corpo JSON sem compressão.
- Integração: teste HTTP (supertest) dos cabeçalhos se o repo já tiver padrão.
- **HML (oficial QA):** mesmos curls; PASS/FAIL AC-O; reportar AC-D.
- Casos de borda: resposta < ≈ 1 KB (pode não comprimir); Accept-Encoding só gzip; capa 304 com ETag se aplicável.
- Ferramentas: curl -w / -D-, comparação de corpo.

## 11. Riscos e rollback

| Risco | Probabilidade | Impacto | Mitigação |
| ----- | ------------- | ------- | --------- |
| Cache público vazar para rota autenticada | média | alto | AC-O2 explícito; lista allow de rotas públicas |
| Double-compress se Apache também comprimir no futuro | baixa | médio | Esta fatia só Nest; documentar para KAN-75 |
| ETag fraco vs forte em capas | baixa | baixo | Spec exige ETag nas capas; preferir forte |
| Variante WebP quebra cliente antigo | baixa | médio | AC-D1 opcional; manter JPEG por omissão |

- Rollback: reverter PR do middleware/cabeçalhos.
- Critério para abortar: qualquer rota autenticada com `Cache-Control: public`, ou JSON diferente sem compressão (AC-O3).

## 12. Perguntas em aberto

| Pergunta | Bloqueante? | Dono | Prazo |
| -------- | ----------- | ---- | ----- |
| Valores exactos de `max-age` / `stale-while-revalidate` por rota JSON (sugestão issue: 300) | não | Developer | na implementação |
| Entregar variante `cover?w=400` WebP nesta fatia ou adiar (AC-D1) | não | Developer | após AC-O |
| Confirmar lista completa de rotas `…/cover` no controller | não | Developer | inspeção do repo |

## 13. Resultado

API pública HML comprime JSON ≳ 1 KB no NestJS, envia Cache-Control só em geografia/catálogo/capas (com ETag e max-age ≥ 86400 nas capas), e nunca marca rotas autenticadas como public cacheable.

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
