# [Velocidade][panel] Reduzir o LCP da tela de login de admin-painel.mayahtrip.com e o peso da foto de capa (KAN-140)

- Slug: `kan-140-lcp-login-admin-painel`
- Status: `rascunho`
- Data: 2026-12-02
- Última atualização: 2026-12-02
- Responsável: Developer MayahTrip
- Repositório: `mayahtrip-panel`
- Docs relacionados: `.docs/PANEL/PANEL.md`, `.docs/DESIGN_SYSTEM.md`, `.docs/QA.md`, `.docs/ARCHITECTURE.md`
- Specs relacionadas: irmãs do lote 5 (KAN-134): `kan-138-arranque-frio-login-web`, `kan-136-latencia-busca-cidades`, `kan-137-compressao-cache-api-publica`, `kan-139-lcp-entrar-site-planos`
- ADRs relacionados: nenhum
- Issue: [KAN-140](https://mayahtripdev.atlassian.net/browse/KAN-140) · épico [KAN-134](https://mayahtripdev.atlassian.net/browse/KAN-134)
- Dependência: nenhuma bloqueante; relacionada KAN-75 (Cache-Control/hash/HTTP2/CDN) — externa

## 1. Contexto

**Problema:** a tela de login do painel admin (Angular, repo `mayahtrip-panel`) tem como elemento de LCP uma foto JPEG, `/photos/rio_cristo_redentor.jpg`, com 309 186 B, exibida a ≈ 417×342 px; sem Cache-Control. No Lighthouse mobile o LCP mediano é 10,2 s (Performance 61). O Lighthouse estima 204 KiB de ganho na entrega da imagem, 3,3 s com HTTP moderno, e o CSS do Google Fonts bloqueia a pintura (≈ 790 ms). Também há contraste insuficiente (A11y 89), que é de outra frente.

**Quem sente:** administradores no HML; 10 s para ver a tela de login em 4G lento é desnecessário e o peso (517 KB na primeira carga, 60 % só da foto) se repete a cada visita por falta de cache (cache fica na KAN-75).

**Fatos (Lighthouse mobile 13.6.0, n=3, 2026-12-01 19:48–19:49, Europe/Lisbon):**

- URL: `https://admin-painel.mayahtrip.com/` (login).
- Performance 71/60/61 (mediana 61); FCP mediana 3 618 ms; LCP mediana 10 247 ms; TBT mediana 112 ms; CLS 0; transferido 517 220 B.
- Foto 309 186 B (≈ 60 % do total); image-delivery 204 KiB; modern-http ≈ 3,3 s; render-blocking de fontes ≈ 790 ms.
- `main.js` 345 519 B (106 918 B gzip); foto sem hash; Last-Modified do deploy ≈ 18:29:12 (Lisboa) segundo KAN-65.

**Hipótese / causa raiz:** a foto de capa é um JPEG grande servido sem redimensionamento nem cache e é o LCP; o CSS do Google Fonts bloqueia a pintura; em HTTP/1.1 as duas disputam conexões.

## 2. Necessidade de negócio

Levar o LCP mediano mobile da tela de login para ≤ 4,0 s e a foto de capa para ≤ 60 KB (≤ 61 440 B), melhorando a ferramenta interna sem mudar o comportamento de login.

## 3. Objetivo e resultado observável

- Lighthouse mobile 13.6.0 (n=3) em `https://admin-painel.mayahtrip.com/`: LCP mediano ≤ 4 000 ms.
- GET da imagem de capa: tamanho transferido ≤ 61 440 bytes.
- Visual equivalente em 390×844 e 1366×768; CLS ≤ 0,1.

Entregável: PR em `mayahtrip-panel` (foto otimizada, fontes) e nova medição Lighthouse.

## 4. Usuários e permissões

| Persona/papel | O que pode fazer | Restrições |
| ------------- | ---------------- | ---------- |
| Administrador | Ver a tela de login mais depressa | Conta de painel; sem mudança de auth |
| QA / Developer | Lighthouse + curl size_download | HML; viewport 390×844 / 1366×768 |

## 5. Escopo

### 5.1 Dentro do escopo

- Somente `mayahtrip-panel` (Angular):
  1. Foto responsiva (WebP/AVIF, largura ≤ 834 px para 417 px a 2×), `fetchpriority=high` e dimensões (`width`/`height`).
  2. Fontes com preload / self-host (tirar bloqueio do Google Fonts no caminho crítico do login).
  3. Manter JPEG como fallback se necessário.
  4. Nova medição Lighthouse mobile n=3.

Caminhos prováveis: `public/photos/rio_cristo_redentor.jpg`; template login (`app-login-page`, `section.heroi > img.heroi__foto`); `src/index.html`; `angular.json`.

### 5.2 Fora de escopo

- Cache-Control, hash e HTTP/2/CDN (KAN-75) — VPS/Apache/DNS/CDN/Brotli no servidor: dependência externa, não bloqueante.
- Contraste / landmarks; SEO (KAN-106).
- Specs irmãs: `kan-138-arranque-frio-login-web`, `kan-136-latencia-busca-cidades`, `kan-137-compressao-cache-api-publica`, `kan-139-lcp-entrar-site-planos`.
- Mudar ilustração de estados vazios do DESIGN_SYSTEM (a foto do login fica como composição actual, só otimizada).

## 6. Comportamento esperado

1. A tela de login continua com a mesma composição visual (hero + formulário); a foto de capa é servida em formato/tamanho otimizado ≤ 61 440 B transferidos.
2. Imagem LCP com dimensões explícitas e `fetchpriority=high` para reduzir CLS e atrasos de descoberta.
3. Fontes críticas não bloqueiam a pintura via CSS cross-origin do Google Fonts (preload e/ou self-host).
4. Login (e-mail/senha de administrador) inalterado funcionalmente.
5. CLS ≤ 0,1 em 390×844 e 1366×768.

## 7. Critérios de aceite

### Obrigatórios (AC-O)

- [ ] **AC-O1** — Dado Lighthouse mobile 13.6.0 em `https://admin-painel.mayahtrip.com/`, 3 execuções, quando se mede, então LCP mediano ≤ 4 000 ms; evidência: 3 relatórios JSON/HTML; ambiente: HML.

- [ ] **AC-O2** — Dado a foto de capa, quando se faz GET da imagem, então o tamanho transferido é ≤ 61 440 bytes; evidência: curl -w `size_download`; ambiente: HML.

- [ ] **AC-O3** — Dado a tela de login após a mudança, quando se abre em 390×844 e 1366×768, então visual equivalente, sem layout shift (CLS ≤ 0,1) (regressão); evidência: prints antes/depois; ambiente: HML.

### Desejáveis (AC-D)

- [ ] **AC-D1** — Dado Lighthouse, quando se mede a Performance, então mediana ≥ 85 (hoje 61); evidência: relatório; ambiente: HML.

## 8. Premissas e decisões

| ID  | Tipo     | Descrição | Dono | Validação |
| --- | -------- | --------- | ---- | --------- |
| P-1 | premissa | Alvo foto ≤ 61 440 B (= 60 KiB); LCP mediano ≤ 4 000 ms | QA | AC-O1 / AC-O2 |
| P-2 | premissa | Cache-Control/HTTP2/CDN ficam na KAN-75; esta fatia otimiza o asset e as fontes no build | Orquestrador | Escopo §5.2 |
| D-1 | decisão | WebP/AVIF a ≤ 834 px de largura; JPEG fallback opcional; width/height + fetchpriority=high | Issue KAN-140 | Review + AC-O2/AC-O3 |
| D-2 | decisão | Fora: VPS, Apache, DNS, CDN, Brotli no servidor | Pedido lote 5 | Specs / KAN-75 |

## 9. Impactos

| Área                   | Impacto |
| ---------------------- | ------- |
| Arquitetura/contratos  | Assets estáticos do painel; sem mudança de API |
| Dados                  | Não se aplica |
| UI/UX e acessibilidade | Visual equivalente; contraste A11y fica fora (outra frente) |
| Segurança              | Sem novos segredos; não cachear dados autenticados nesta fatia |
| Observabilidade        | Relatórios Lighthouse + curl size |

## 10. Plano de testes

- **Agente (antes/depois reprodutível):** build local Angular (`mayahtrip-panel`); servir preview; Lighthouse mobile 13.6.0 n=3; curl -w na URL da foto otimizada; screenshots 390×844 e 1366×768; comparar CLS.
- Integração/Playwright do painel se existir smoke de login.
- **HML (oficial QA):** Lighthouse n≥3; curl size_download; prints; PASS/FAIL AC-O; reportar AC-D.
- Casos de borda: browser sem WebP (fallback JPEG se mantido); dark/light se aplicável ao login.
- Ferramentas: Lighthouse 13.6.0, curl -w, Playwright/screenshots.

## 11. Riscos e rollback

| Risco | Probabilidade | Impacto | Mitigação |
| ----- | ------------- | ------- | --------- |
| Compressão excessiva degrada a foto | média | médio | Comparar prints AC-O3; qualidade visual |
| Self-host de fontes incompleto | média | médio | Checklist tipografia no login |
| LCP ainda alto sem KAN-75 (HTTP/1.1) | média | médio | Metas AC-O já incluem piso HML actual; KAN-75 como ganho extra |

- Rollback: reverter PR em `mayahtrip-panel`.
- Critério para abortar: regressão visual clara (AC-O3) ou LCP pior que o baseline sem causa corrigível no asset/fontes.

## 12. Perguntas em aberto

| Pergunta | Bloqueante? | Dono | Prazo |
| -------- | ----------- | ---- | ----- |
| Manter JPEG de fallback além de WebP/AVIF ou só formatos modernos | não | Developer | na implementação |
| Famílias exactas self-hosted no painel (alinhar a DESIGN_SYSTEM) | não | Developer | inspeção do `index.html` |

## 13. Resultado

Login do admin-painel HML com LCP mediano mobile ≤ 4 s e foto de capa ≤ 61 440 B, visual equivalente e CLS ≤ 0,1.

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
