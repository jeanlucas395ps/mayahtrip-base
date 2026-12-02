# [Velocidade][site-planos] Reduzir o LCP da tela de entrada de painel.mayahtrip.com para ≤ 2,5 s no mobile (KAN-139)

- Slug: `kan-139-lcp-entrar-site-planos`
- Status: `rascunho`
- Data: 2026-12-02
- Última atualização: 2026-12-02
- Responsável: Developer MayahTrip
- Repositório: `mayahtrip-web`
- Docs relacionados: `.docs/WEB/WEB.md`, `.docs/WEB/02-login.md`, `.docs/DESIGN_SYSTEM.md`, `.docs/QA.md`, `.docs/ARCHITECTURE.md`
- Specs relacionadas: irmãs do lote 5 (KAN-134): `kan-138-arranque-frio-login-web`, `kan-136-latencia-busca-cidades`, `kan-137-compressao-cache-api-publica`, `kan-140-lcp-login-admin-painel`
- ADRs relacionados: nenhum
- Issue: [KAN-139](https://mayahtripdev.atlassian.net/browse/KAN-139) · épico [KAN-134](https://mayahtripdev.atlassian.net/browse/KAN-134)
- Dependência: nenhuma bloqueante; relacionada KAN-75 (cache/HTTP2 do mesmo host) — externa; ganho máximo quando as duas saírem

## 1. Contexto

**Problema:** o site de planos (Angular, repo `mayahtrip-web`) carrega a tela «Entrar» com FCP mediano de 2,7 s e LCP mediano de 3,7 s no Lighthouse mobile (Performance 81). A primeira execução fez LCP 8,1 s e Performance 58. O Lighthouse aponta: CSS do Google Fonts bloqueando a renderização (≈ 796 ms), 240 KiB sem cache eficiente, HTTP/1.1 (≈ 610 ms de ganho com HTTP/2) e imagens sem width/height. Também registra problemas de acessibilidade e SEO (A11y 94, SEO 83) que são de outras frentes e não entram aqui.

**Quem sente:** viajante que vem do app pelo botão «Ver PRO»; é a porta de entrada da assinatura do PRO — LCP de 3,7 s em 4G lento (8 s no pior caso) reduz a conversão.

**Fatos (Lighthouse mobile 13.6.0, n=3, 2026-12-01 19:47–19:48, Europe/Lisbon):**

- URL: `https://painel.mayahtrip.com/` (rota `/entrar`).
- Performance 58/86/81 (mediana 81); FCP 7 332/1 841/2 734 ms (mediana 2 734 ms); LCP 8 069/3 659/3 674 ms (mediana 3 674 ms); TBT mediana 136 ms; CLS 0; transferido 295 337 B.
- Render-blocking do CSS do Google Fonts ≈ 796 ms; cache-insight 240 KiB; modern-http 610 ms.
- `main.js` 441 633 B (133 134 B gzip); `styles.css` 47 808 B (9 624 B gzip); `/photos/coliseu.jpg` 55 377 B; `/maya/maya.png` 23 703 B (exibida a 96 px).
- `index.html` liga a `fonts.googleapis.com/css2` (Instrument Serif + Plus Jakarta Sans); `angular.json` com `optimization.fonts.inline=false`.

**Hipótese / causa raiz:** o CSS do Google Fonts (cross-origin) bloqueia a pintura e custa 2 ligações extras em HTTP/1.1; a imagem do LCP é descoberta tarde porque está dentro do componente Angular; o bundle de 130 KiB (gzip) vem sem cache (cache na KAN-75).

## 2. Necessidade de negócio

Levar o LCP mediano do Lighthouse mobile da tela de entrada para ≤ 2,5 s e o FCP para ≤ 1,8 s, protegendo a conversão PRO sem mudar o fluxo de login do site.

## 3. Objetivo e resultado observável

- Lighthouse mobile 13.6.0 (n=3) em `https://painel.mayahtrip.com/entrar`: LCP mediano ≤ 2 500 ms e FCP mediano ≤ 1 800 ms.
- Visual igual ao anterior em 390×844 e 1366×768; fontes Instrument Serif / Plus Jakarta Sans aplicadas; CLS ≤ 0,1.

Entregável: PR em `mayahtrip-web` (fontes, imagens, preload) e nova medição Lighthouse.

## 4. Usuários e permissões

| Persona/papel | O que pode fazer | Restrições |
| ------------- | ---------------- | ---------- |
| Viajante (assinatura PRO) | Abrir `/entrar` mais depressa | Mesma conta do app; sem Google neste site (WEB/02) |
| QA / Developer | Lighthouse + prints | HML; 390×844 e 1366×768 |

## 5. Escopo

### 5.1 Dentro do escopo

- Somente `mayahtrip-web` (Angular / site-planos):
  1. Fontes self-hosted ou com preload e `font-display: swap` (Instrument Serif + Plus Jakarta Sans; woff2, subconjunto latino).
  2. Dimensões e tamanho das imagens (`/maya/maya.png` a 96 px → ≤ 192 px WebP; `/photos/coliseu.jpg` com width/height / srcset).
  3. Preload do `main.js` e do CSS; preload do hero se for o LCP.
  4. Lazy do que não é da tela de entrada.
  5. Manter a ordem dos scripts.
  6. Nova medição Lighthouse mobile n=3.

Caminhos prováveis: `src/index.html`, `angular.json`, `src/app/pages/entrar.page.ts`, `public/`.

### 5.2 Fora de escopo

- Cache-Control, hash do bundle e HTTP/2/CDN (KAN-75); VPS, Apache, DNS, CDN e Brotli no servidor — dependência externa, não bloqueante.
- Meta description e robots (KAN-106); acessibilidade (A11y) nesta fatia.
- Specs irmãs: `kan-138-arranque-frio-login-web`, `kan-136-latencia-busca-cidades`, `kan-137-compressao-cache-api-publica`, `kan-140-lcp-login-admin-painel`.
- Mudar regras de login (WEB/02): e-mail/senha da conta do app; sem Google neste site.

## 6. Comportamento esperado

1. `/entrar` renderiza o mesmo layout e copy; fontes de marca aplicadas via self-host/preload com `font-display: swap`.
2. Imagens da tela de entrada têm dimensões explícitas e peso adequado ao tamanho de exibição.
3. Recursos críticos (CSS, main, hero se LCP) são descobertos cedo via preload; o que não é da entrada pode ser lazy.
4. Fluxo Entrar / Esqueci a senha / Sair inalterado.
5. CLS ≤ 0,1; sem regressão visual em mobile e desktop.

## 7. Critérios de aceite

### Obrigatórios (AC-O)

- [ ] **AC-O1** — Dado Lighthouse mobile 13.6.0 em `https://painel.mayahtrip.com/entrar`, 3 execuções, quando se mede, então LCP mediano ≤ 2 500 ms e FCP mediano ≤ 1 800 ms; evidência: 3 relatórios JSON/HTML; ambiente: HML.

- [ ] **AC-O2** — Dado a tela de entrada após a mudança, quando se abre em 390×844 e em 1366×768, então visual igual ao anterior, fontes Instrument Serif/Plus Jakarta Sans aplicadas e CLS ≤ 0,1 (regressão); evidência: prints antes/depois e CLS do Lighthouse; ambiente: HML.

### Desejáveis (AC-D)

- [ ] **AC-D1** — Dado Lighthouse mobile, quando se mede a Performance, então mediana ≥ 90 (hoje 81); evidência: relatório; ambiente: HML.

## 8. Premissas e decisões

| ID  | Tipo     | Descrição | Dono | Validação |
| --- | -------- | --------- | ---- | --------- |
| P-1 | premissa | Metas: LCP mediano ≤ 2,5 s e FCP mediano ≤ 1,8 s (Lighthouse mobile, n=3) | QA | AC-O1 |
| P-2 | premissa | KAN-75 (cache/HTTP2) no mesmo host soma ganho; não bloqueia esta fatia | Orquestrador | Issue KAN-75 |
| D-1 | decisão | Self-host `/fonts` woff2 + preload + `font-display: swap`; width/height/srcset; preload hero se LCP | Issue KAN-139 | Review + AC-O |
| D-2 | decisão | Fora: VPS, Apache, DNS, CDN, Brotli no servidor | Pedido lote 5 | Escopo §5.2 |

## 9. Impactos

| Área                   | Impacto |
| ---------------------- | ------- |
| Arquitetura/contratos  | Assets e `index.html` do site-planos; API inalterada |
| Dados                  | Não se aplica |
| UI/UX e acessibilidade | Visual igual; A11y/SEO ficam noutras issues |
| Segurança              | Sem novos segredos; não cachear dados autenticados nesta fatia |
| Observabilidade        | Relatórios Lighthouse |

## 10. Plano de testes

- **Agente (antes/depois reprodutível):** build local Angular (`mayahtrip-web`); preview de `/entrar`; Lighthouse mobile 13.6.0 n=3; screenshots 390×844 e 1366×768; verificar fontes aplicadas e CLS.
- Playwright smoke de abrir `/entrar` se existir no repo.
- **HML (oficial QA):** Lighthouse n≥3; prints; PASS/FAIL AC-O; reportar AC-D.
- Casos de borda: primeira execução fria (como no «antes» com LCP 8,1 s); desktop 1366×768.
- Ferramentas: Lighthouse 13.6.0, Playwright/screenshots.

## 11. Riscos e rollback

| Risco | Probabilidade | Impacto | Mitigação |
| ----- | ------------- | ------- | --------- |
| Self-host incompleto muda métrica tipográfica | média | médio | AC-O2 checklist Instrument Serif + Plus Jakarta Sans |
| Preload excessivo atrasa outro recurso | baixa | baixo | Limitar preload ao crítico da entrada |
| Metas apertadas sem KAN-75 | média | médio | Medir no mesmo HML do baseline; KAN-75 como reforço |

- Rollback: reverter PR em `mayahtrip-web`.
- Critério para abortar: regressão visual/fontes (AC-O2) ou FCP/LCP piores que o baseline sem alavanca restante no escopo.

## 12. Perguntas em aberto

| Pergunta | Bloqueante? | Dono | Prazo |
| -------- | ----------- | ---- | ----- |
| Elemento exacto de LCP após otimização (foto vs texto) | não | Developer | DevTools na medição local |
| Inline parcial de CSS crítico vs só preload | não | Developer | se FCP não fechar |

## 13. Resultado

Tela `/entrar` do site-planos HML com LCP mediano ≤ 2,5 s e FCP mediano ≤ 1,8 s no Lighthouse mobile, visual e fontes de marca preservados.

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
