# [SEO][app-v2] Metadados, ícones do manifest e robots.txt em web.mayahtrip.com (KAN-107)

- Slug: `kan-107-metadados-icones-robots-web`
- Status: `rascunho`
- Data: 2026-12-02
- Última atualização: 2026-12-02
- Responsável: Developer MayahTrip
- Repositório: `mayahtrip-app` (ficheiros em `web/`)
- Docs relacionados: `.docs/ARCHITECTURE.md`, `.docs/QA.md`, `.docs/BUSINESS/BUSINESS.md`, `.docs/BUSINESS/01-login.md`, `.docs/DESIGN_SYSTEM.md`
- Specs relacionadas: irmãs deste lote (`kan-170-roteiro-zero-paradas-apos-geracao`, `kan-153-distribuir-paradas-roteiro-sugerido`, `kan-154-mala-unsupported-clear`, `kan-149-i18n-residual-inicio-assistente`); citada em `kan-138-arranque-frio-login-web` (fora de escopo SEO); ícones/fonte visual da KAN-26
- ADRs relacionados: nenhum
- Issue: [KAN-107](https://mayahtripdev.atlassian.net/browse/KAN-107) · lote [KAN-151](https://mayahtripdev.atlassian.net/browse/KAN-151)
- Dependência: nenhuma entre as specs deste lote; `X-Robots-Tag` no Apache/VPS é dependência externa se o pipeline do app não puder emitir o header (ver D-2)

## 1. Contexto

**Problema:** o host de teste `https://web.mayahtrip.com` (build Flutter web da V2) ainda não cumpre o pacote mínimo de metadados/SEO de staging: falta garantir title/description/OG/Twitter dentro dos limites, os quatro ícones do `manifest.json` a devolver PNG válido, `/robots.txt` válido, e `noindex, nofollow` em todas as rotas (meta + header).

**Quem sente:** QA e quem partilha links do ambiente de teste (WhatsApp/previews); crawlers que indexariam um host que não deve aparecer em busca.

**Fatos:**

- O host é **só** o build de teste da V2; não é o site público de marketing/planos.
- Decisão fechada: **não remover** o `noindex`; aplicar `noindex, nofollow` (e `noarchive` no header) em **todas** as rotas.
- Grafia textual «MayahTrip»; logotipo visual «mayahtrip».
- A Maya é **apoio**, nunca o centro do `title`, `description`, H1 ou OG.
- Posicionamento: comunidade, roteiro, gastos e mala.
- Proibido em metadados: «A new Flutter project», «Maya B.», «MyIATrip», «Myia Coins».
- Ícones e favicons foram especificados/anexados na KAN-26 (`favicon.svg`/`ico`/`png`, `apple-touch-icon`, `icons/*`); esta fatia edita `manifest.json` e `index.html` e **publica** esses ficheiros no pipeline do app.
- Fora deste incremento: cache/compressão, conteúdo SEO por rota, e VPS/Apache fora do pipeline (excepto a dependência explícita do `X-Robots-Tag` se aplicável).

## 2. Necessidade de negócio

Fechar metadados e robots do ambiente de teste para o Lighthouse SEO ≥ 95, previews coerentes e garantia de que o host de teste não é indexado — sem regredir splash/login nem A11y 100.

## 3. Objetivo e resultado observável

1. `web/index.html` e `web/manifest.json` com title/description/OG/Twitter válidos (limites e grafia/posicionamento fechados).
2. Os 4 ícones do manifest (`Icon-192`, `Icon-512`, `Icon-maskable-192`, `Icon-maskable-512`) respondem `200` `image/png`.
3. `/robots.txt` `200` `text/plain` válido (auditoria Lighthouse `robots-txt` passa); meta robots `noindex,nofollow` no HTML; `X-Robots-Tag: noindex, nofollow, noarchive` em `/`, `/v/teste` e rotas do app (via pipeline do app **ou** Apache, ver D-2).
4. Lighthouse mobile: SEO ≥ 95; A11y 100 mantida; splash/login sem regressão.

## 4. Usuários e permissões

| Persona/papel | O que pode fazer | Restrições |
| ------------- | ---------------- | ---------- |
| Visitante / testador em `web.mayahtrip.com` | Abrir o app; ver splash/login inalterados funcionalmente | Host de teste; não indexar |
| QA | Verificar headers, meta, ícones, robots e Lighthouse | HML, mobile Lighthouse |
| Crawler / preview (WhatsApp) | Ler OG + robots; não indexar | `noindex` permanente neste host |

## 5. Escopo

### 5.1 Dentro do escopo

- `mayahtrip-app`, pasta `web/`:
  - Editar `web/index.html` (title, description, meta robots, OG, Twitter card, locale/url).
  - Editar `web/manifest.json` (nome, description, ícones).
  - Publicar os ficheiros de ícone/favicon da especificação KAN-26 necessários ao manifest e ao HTML.
  - Servir `/robots.txt` válido via artefacto/pipeline do app (ficheiros estáticos em `web/` ou equivalente do build Flutter web).
  - Garantir meta `robots` `noindex,nofollow` em todas as rotas HTML servidas pelo app.
  - Emitir `X-Robots-Tag: noindex, nofollow, noarchive` pelo pipeline do app se for possível; senão documentar e depender do Apache (D-2), mantendo meta + robots.txt nesta fatia.
- Verificação Lighthouse mobile (SEO + A11y) e smoke de splash/login.

### 5.2 Fora de escopo

- Remover ou relaxar o `noindex` neste host.
- Cache, compressão, CDN, Brotli (KAN-75 / irmãs de performance).
- Conteúdo SEO distinto por rota da SPA.
- VPS/Apache fora do pipeline, excepto a dependência explícita do header `X-Robots-Tag` (D-2).
- Deep link / `.well-known` — AC-D2 fica fora se não houver deep link activo (ver perguntas).
- Specs irmãs: `kan-170-roteiro-zero-paradas-apos-geracao`, `kan-153-distribuir-paradas-roteiro-sugerido`, `kan-154-mala-unsupported-clear`, `kan-149-i18n-residual-inicio-assistente`.
- Alterar copy de produto dentro das telas Flutter (só metadados HTML/manifest/robots).

## 6. Comportamento esperado

1. `GET https://web.mayahtrip.com/` devolve HTML com:
   - `<title>` ≤ 60 caracteres, grafia «MayahTrip», posicionamento comunidade/roteiro/gastos/mala; Maya não é o centro.
   - `<meta name="description">` ≤ 155 caracteres, ≠ template Flutter, mesmas regras de grafia/posicionamento.
   - `<meta name="robots" content="noindex,nofollow">` (ou equivalente válido).
   - `og:title`, `og:description`, `og:image` (1200×630, ficheiro ≤ 300 KB), `og:url`, `og:locale`, e `twitter:card`.
2. `manifest.json` aponta para os quatro ícones; cada URL responde `200` com `Content-Type` `image/png`.
3. `GET /robots.txt` → `200` `text/plain`, sintaxe válida para a auditoria Lighthouse `robots-txt`.
4. Respostas de `/`, `/v/teste` e rotas do app incluem `X-Robots-Tag: noindex, nofollow, noarchive` (app ou Apache conforme D-2).
5. Splash HTML e ecrã de login não regridem (marca, fluxo «Explorar como convidado» / login).
6. Lighthouse mobile: SEO ≥ 95; Accessibility 100 mantida.

## 7. Critérios de aceite

### Obrigatórios (AC-O)

- [ ] **AC-O1** — Dado o HTML servido em `https://web.mayahtrip.com/`, quando se inspecciona head/meta/OG/Twitter, então: `description` ≠ template Flutter («A new Flutter project» e variantes); `title` ≤ 60 e `description` ≤ 155; existem `og:title`, `og:description`, `og:image` (imagem 1200×630 com ficheiro ≤ 300 KB), `og:url`, `og:locale`, `twitter:card`; grafia «MayahTrip» e posicionamento comunidade/roteiro/gastos/mala; Maya não é o centro do title/description/H1/OG; sem «Maya B.», «MyIATrip», «Myia Coins»; verificado por inspeção do HTML + ficheiro da imagem OG; ambiente: HML.

- [ ] **AC-O2** — Dado o `manifest.json` publicado, quando se faz GET aos quatro ícones (`Icon-192`, `Icon-512`, `Icon-maskable-192`, `Icon-maskable-512`), então cada um devolve `200` com `Content-Type` `image/png`; verificado por HTTP GET / curl; ambiente: HML.

- [ ] **AC-O3** — Dado o host de teste, quando se pede `/robots.txt` e se inspeccionam HTML e headers de `/`, `/v/teste` e rotas do app, então: `/robots.txt` é `200` `text/plain` válido (Lighthouse `robots-txt` passa); o HTML tem meta robots `noindex,nofollow`; as respostas têm `X-Robots-Tag: noindex, nofollow, noarchive` (via pipeline do app ou Apache conforme D-2); verificado por Lighthouse + inspeção de headers; ambiente: HML. **Não remover o noindex.**

- [ ] **AC-O4** — Dado Lighthouse mobile no host após a mudança, quando se corre a auditoria, então SEO ≥ 95 e Accessibility 100 mantida; splash/login não regridem; verificado por relatório Lighthouse + smoke manual 390×844; ambiente: HML.

### Desejáveis (AC-D)

- [ ] **AC-D1** — Dado um link de `web.mayahtrip.com` partilhado no WhatsApp, quando o preview é gerado, então title/description/imagem reflectem os OG desta fatia; verificado por preview manual; ambiente: WhatsApp + HML.

- [ ] **AC-D2** — Ficheiros `.well-known` — **fora de escopo nesta fatia se não houver deep link activo**; se deep link existir e for exigido pelo produto, tratar em follow-up (ver perguntas).

## 8. Premissas e decisões

| ID  | Tipo     | Descrição | Dono | Validação |
| --- | -------- | --------- | ---- | --------- |
| P-1 | premissa | `web.mayahtrip.com` é exclusivamente o build de teste da V2 | produto | ARCHITECTURE + issue |
| P-2 | premissa | Os assets de ícone/favicon da KAN-26 são a fonte a publicar; esta fatia edita manifest/index e publica | Developer | AC-O2 + diff `web/` |
| P-3 | premissa | Redacção exacta de title/description pode ser proposta pelo Developer desde que cumpra limites, grafia e posicionamento | Developer / copy | AC-O1 |
| D-1 | decisão | Ordem da fila deste lote: KAN-107 → KAN-170 → KAN-153 → KAN-154 → KAN-149 | Orquestrador | breakdown-specs |
| D-2 | decisão | Se o `X-Robots-Tag` só puder ser aplicado no Apache/VPS (fora do pipeline do app), fica como **dependência externa** explícita; a fatia no app cobre meta robots + `robots.txt` + restantes AC-O; o header deve existir em HML para fechar AC-O3 | Developer / infra | headers em HML |
| D-3 | decisão | Não remover `noindex` neste host | produto | AC-O3 |
| D-4 | decisão | Maya nunca é o centro de title, description, H1 ou OG | produto | AC-O1 |

## 9. Impactos

| Área                   | Impacto |
| ---------------------- | ------- |
| Arquitetura/contratos  | Artefactos estáticos `web/`; possível header no vhost Apache se D-2 |
| Dados                  | Não se aplica |
| UI/UX e acessibilidade | Sem mudança de UI Flutter; A11y Lighthouse 100 a manter; splash/login intactos |
| Segurança              | Host de teste continua não indexável (`noindex`) |
| Observabilidade        | Evidências: Lighthouse JSON/HTML, headers, GETs dos ícones |

## 10. Plano de testes

- Widget/unitário: não se aplica (estáticos web).
- Integração / HTTP: GET `/`, `/robots.txt`, quatro ícones, `/v/teste`; assert status, content-type, meta e `X-Robots-Tag`.
- Lighthouse mobile: SEO ≥ 95, A11y 100, auditoria `robots-txt`.
- Manual 390×844: splash → login; sem regressão visual/funcional.
- Casos de borda: imagem OG ≤ 300 KB e 1200×630; title/description nos limites; ausência de strings proibidas.

## 11. Riscos e rollback

| Risco | Probabilidade | Impacto | Mitigação |
| ----- | ------------- | ------- | --------- |
| `X-Robots-Tag` só no Apache e deploy do app não o reaplica | média | alto para AC-O3 | D-2; checklist de vhost no PR |
| Imagem OG > 300 KB ou proporção errada | média | médio | comprimir antes do merge |
| Regressão splash/login ao editar `index.html` | baixa | alto | AC-O4 smoke |

- Rollback: reverter commits em `web/` (e config Apache se tocada).
- Critério para abortar: A11y Lighthouse < 100 ou login/splash quebrados.

## 12. Perguntas em aberto

| Pergunta | Bloqueante? | Dono | Prazo |
| -------- | ----------- | ---- | ----- |
| Existe deep link activo que exija `.well-known` neste host? (AC-D2) | não | produto | na implementação |
| Redacção final exacta de title/description (dentro dos limites) fica com copy ou com o Developer? | não | copy / Developer | no PR |
| Caminho canónico de `og:url` (sempre `/` ou URL absoluta da rota)? | não | Developer | no PR |

## 13. Resultado

`web.mayahtrip.com` publica metadados/OG/Twitter válidos, os quatro ícones PNG do manifest, `robots.txt` válido e `noindex,nofollow` (meta + `X-Robots-Tag`) em todas as rotas, com Lighthouse SEO ≥ 95 e A11y 100, sem regredir splash/login.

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
