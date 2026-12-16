# KAN-140: LCP do login do admin-painel e peso da foto de capa

**Status:** implementada (stage) · **Task:** KAN-140 · **Repo:** mayahtrip-panel · **Última atualização:** 05/12/2026

## Contexto
No login de admin-painel.mayahtrip.com o LCP é a foto de capa `public/photos/rio_cristo_redentor.jpg` (856×1162, 309 KB) e o CSS do Google Fonts bloqueia a pintura. Medição do QA (HML, Lighthouse mobile 13.6.0): LCP mediano 10,2 s, Performance 61. Alvo: LCP ≤ 4,0 s e foto ≤ 61 440 B. Cache-Control/HTTP/2 ficam na KAN-75; SEO na KAN-106.

## Regras
- A foto de capa vira WebP gerado do JPEG do repo (q75): `rio_cristo_redentor-834.webp` (834×1133, ~41 KB) e `rio_cristo_redentor-480.webp` (480×652, ~17 KB).
- `img.heroi__foto` usa `srcset` 480w/834w, `sizes="(max-width: 860px) 100vw, 53vw"`, `width="834" height="1133"` e `fetchpriority="high"`. Visual, recorte (`object-fit: cover`) e animação não mudam.
- O JPEG original fica no repo como fonte, mas a página não o pede mais.
- Fontes self-hosted em `public/fonts/` (woff2 latin e latin-ext do Google Fonts, SIL OFL): Plus Jakarta Sans variável (400–700) e Instrument Serif 400, declaradas em `src/app/core/styles/fonts.css` com `font-display: swap`, primeiro item de `styles` no `angular.json`.
- `src/index.html` não referencia mais fonts.googleapis.com/fonts.gstatic.com; tem `preload` de `/fonts/plus-jakarta-sans-latin.woff2`.
- O CSP do vhost continua válido (`font-src 'self'` já existe).

## Critérios de aceite
- AC-O1: Lighthouse mobile, 3 execuções → LCP mediano ≤ 4 000 ms.
- AC-O2: GET da foto de capa ≤ 61 440 B.
- AC-O3: visual equivalente em 390×844 e 1366×768, CLS ≤ 0,1.
- AC-D1: Performance mediana ≥ 85.

## Medição local (build de produção servido com gzip, Lighthouse 13.6.0 mobile, n=3)
- Antes (main): Performance 85; LCP 4 204/4 207/4 209 ms (mediana 4 207); 507 142 B; foto 309 064 B.
- Depois: Performance 95; LCP 2 909/2 930/2 923 ms (mediana 2 923); 239 029 B; foto 41 348 B; CLS 0.
- Local não tem a latência da VPS; o QA repete em HML.

## Testes
`src/app/features/auth/login-page/kan-140-lcp.spec.ts` (atributos da foto, peso das variantes, fontes sem Google Fonts). `tsconfig.spec.json` passa a `module: esnext` + `resolveJsonModule` para importar arquivos com `with { loader }` nos testes.

## Retrabalho 05/12/2026 (QA comentário 10554 — AC-O1, LCP mobile 4554 ms em produção)

- **Achado do QA:** em produção, depois do panel PR #9, LCP mobile 3331 / 4576 / 4554 ms (mediana 4554, alvo ≤ 4000). AC-O2 (foto 41178 B, fontes locais) e CLS 0 passaram.
- **Medição e causa (Lighthouse mobile no box, produção, só leitura):** mediana 4377 ms, o elemento LCP é `img.heroi__foto`. A foto não está no HTML inicial: a SPA só a cria depois de `main.js` → chunk lazy do login → 4 chunks de dependências (i18n, formulário, UI). Descoberta tardia (load delay ~1 s) e depois «render delay» de ~2,3 s esperando a cadeia de JS.
- **Correção (painel):** (1) `index.html`: `<link rel="preload" as="image" type="image/webp">` com `imagesrcset`/`imagesizes` idênticos aos da `<img>` e `fetchpriority="high"` (teste garante a igualdade); (2) rota `entrar` eager (`component: LoginPage`), eliminando a cadeia de chunks do login; o painel autenticado continua em lazy; (3) `budgets` no `angular.json` (initial 560 kB aviso / 700 kB erro). Já existiam: webp responsivo, fontes locais com `font-display: swap` e preload, CSS crítico inline (Beasties). Não foi necessário preconnect (tudo no mesmo origin).
- **Efeito medido (build local servido no box, Lighthouse mobile, 3 runs, mediana; latência do servidor calibrada para reproduzir a produção):** 4363 → 2977 ms (alvo ≤ 4000); sem latência: 2919 → 2407 ms; CLS 0. Só o preload não bastava (4371 ms: a imagem chegava cedo, mas o render esperava a cadeia de JS). Custo: main.js 93,6 → 122,6 kB (gzip).
- **Testes:** `src/app/features/auth/login-page/kan-140-lcp.spec.ts` (preload, rota eager, budget); suíte do painel 258 verdes.
- **Branch para a stage:** `perf/kan-140-lcp-login-admin-v2-stage` → mayahtrip-panel PR #13 (squash 45d053e).
- **Branch para a main:** `perf/kan-140-lcp-login-admin-v2-main` (cherry-pick sobre a origin/main, sem PR na main).
- **Como testar:** Lighthouse mobile em `/login` (3 runs, mediana): LCP ≤ 4000 ms, elemento `img.heroi__foto`; na aba Network a foto de capa começa junto com `main.js`, sem chunks do login.
