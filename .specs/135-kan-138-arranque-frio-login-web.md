# [Velocidade][app-v2] Reduzir o tempo até o login pronto no arranque a frio de web.mayahtrip.com (KAN-138)

- Slug: `kan-138-arranque-frio-login-web`
- Status: `rascunho`
- Data: 2026-12-02
- Última atualização: 2026-12-02
- Responsável: Developer MayahTrip
- Repositório: `mayahtrip-app`
- Docs relacionados: `.docs/BUSINESS/01-login.md`, `.docs/BUSINESS/04-modo-convidado.md`, `.docs/DESIGN_SYSTEM.md`, `.docs/DESIGN.md`, `.docs/QA.md`, `.docs/ARCHITECTURE.md`
- Specs relacionadas: irmãs do lote 5 (KAN-134): `kan-136-latencia-busca-cidades`, `kan-137-compressao-cache-api-publica`, `kan-140-lcp-login-admin-painel`, `kan-139-lcp-entrar-site-planos`; relacionadas (não duplicatas): `kan-133-deploy-atomico`
- ADRs relacionados: nenhum
- Issue: [KAN-138](https://mayahtripdev.atlassian.net/browse/KAN-138) · épico [KAN-134](https://mayahtripdev.atlassian.net/browse/KAN-134)
- Dependência: nenhuma (entre as specs deste lote); ganho adicional com KAN-75 (Brotli/Cache-Control/CDN de estáticos) — dependência externa, não bloqueante

## 1. Contexto

**Problema:** no arranque a frio (cache vazio) do web de teste (Flutter, CanvasKit, dart2js) o primeiro pixel só aparece depois de ≈ 5 s e o ecrã de login só fica utilizável depois de ≈ 8,4 s (5 cargas, Playwright, 390×844). No Lighthouse mobile o LCP mediano é 26,1 s, o TBT 2,4 s e o JavaScript de arranque leva 11,2 s; a pontuação de Performance é 32.

**Quem sente:** todo utilizador novo (e quem limpa o cache) espera ≈ 8 s a frio antes de poder tocar em «Entrar»; em rede móvel real o tempo sobe com o peso. O web é build de teste, mas o arranque lento é o primeiro contato do Jean e dos testadores com o produto e esconde falhas como a tela branca (KAN-133).

**Fatos (medição QA, 2026-12-01, 19:41–19:52, Europe/Lisbon):**

- Superfície: app-v2 `https://web.mayahtrip.com/` (ecrã de login → «Explorar como convidado»); ambiente HML.
- Medido a partir do box do QA (Linux, 8 vCPU) com saída por proxy; piso de rede até a VPS 72.62.138.110 ≈ 310–340 ms; handshake TLS a frio 600–850 ms; carga da máquina entre 4 e 9 em parte das execuções.
- Trabalho de arranque dominado por: `main.dart.js` (4 678 312 B; 1 337 523 B gzip), CanvasKit (≈ 1,5 MB do gstatic), oito fontes TTF pedidas ao mesmo tempo (≈ 64 KB cada, sem compressão) e o parse/execução do bundle.
- Playwright, cache vazio, 390×844 @2x, n=5 (19:44): FCP 4 876–5 520 ms (mediana 5 212 ms); `flt-glass-pane` 4,99–5,50 s (mediana 5,18 s); login pronto 8,12–8,76 s (mediana 8,43 s, máx 8,76 s).
- Lighthouse mobile 13.6.0, n=3 (19:46–19:47): Performance 29/32/37 (mediana 32); FCP mediana 2 745 ms; LCP mediana 26 079 ms; TBT mediana 2 398 ms (máx 22 909 ms na 1.ª execução com CPU saturada); CLS 0; transferido 3,48 MiB (mediana); JS não usado 951 KiB (≈ 4 s); bootup 11,2 s; main thread 12,0 s. Sem tela branca nas 5 + 3 cargas.
- Build observado: `flutter_bootstrap.js?v=20261201182651-04d748e44d4ca4d5`; engine `4d35714800b9266b6693a58e1225ecd7e9e45ed7`; renderer canvaskit; `main.dart.js` Last-Modified 2026-12-01 18:26:50 GMT.

**Hipótese / causa raiz:** o tempo é dominado pelo download e pela execução de um único `main.dart.js` de 4,7 MB que inclui todas as rotas, e pelo CanvasKit e pelas 8 fontes TTF carregados antes do primeiro frame; nada é diferido além do login. 951 KiB de JS não usado no arranque confirmam isso.

## 2. Necessidade de negócio

Reduzir o tempo até o login pronto e o bloqueio da thread principal no arranque a frio, sem mudar funcionalidade. É o principal sintoma de lentidão do web de teste e a porta de entrada do produto para Jean e testadores.

## 3. Objetivo e resultado observável

No HML, com o mesmo método de medição do «antes»:

- mediana do tempo até o login pronto ≤ 5,0 s (n=5; máximo ≤ 6,5 s);
- Lighthouse mobile TBT mediano ≤ 1 200 ms e Performance mediana ≥ 50 (n=3);
- fluxo «Explorar como convidado» → passo 1 do assistente continua a funcionar com Instrument Serif e Plus Jakarta Sans aplicadas.

Entregável: PR em `mayahtrip-app` com as mudanças de arranque e nova medição (Playwright 5 cargas + Lighthouse mobile 3 execuções).

## 4. Usuários e permissões

| Persona/papel | O que pode fazer | Restrições |
| ------------- | ---------------- | ---------- |
| Viajante / visitante (celular, pt-BR) | Ver o login pronto mais cedo no arranque a frio; «Explorar como convidado» | Sem mudança de comportamento funcional |
| QA (Mayahtrip QA Tester) | Repetir medição HML com n ≥ do «antes» | Mesma máquina; carga < 4 para AC-O1 |
| Developer | Implementar e medir no ambiente do agente + HML | Sem acesso SSH/VPS nesta fatia |

## 5. Escopo

### 5.1 Dentro do escopo

- Somente `mayahtrip-app` (Flutter web / app-v2):
  1. Fontes: subconjunto só do que o login usa; `font-display`; reduzir pesos de Plus Jakarta Sans (hoje 5 → 2–3); subconjunto latino; WOFF2 quando possível.
  2. Carregamento diferido de módulos/rotas fora do login (deferred components: wizard, mapa, perfil).
  3. Avaliar renderer skwasm/WASM do Flutter estável; considerar CanvasKit local em `/canvaskit` sob o mesmo cache.
  4. Preload de recursos críticos no `index.html`.
  5. Remoção do script `gsi/client` do caminho crítico até o botão Google ser necessário.
  6. Medição com `--profile` / DevTools do que executa antes do primeiro frame.
  7. Nova medição Playwright (5) + Lighthouse mobile (3) anexada ao PR.

Caminhos prováveis (a confirmar no repo privado): `web/index.html`, `pubspec.yaml` (fonts), config de build web (`--web-renderer` / `--wasm`), `lib/main.dart`.

### 5.2 Fora de escopo

- Compressão, Cache-Control e CDN de estáticos (KAN-75); VPS, Apache, DNS, CDN e Brotli no servidor — dependência externa, não bloqueante.
- Metadados/SEO (KAN-107).
- Tela branca / deploy atómico (KAN-133 / `kan-133-deploy-atomico`).
- Specs irmãs deste lote: `kan-136-latencia-busca-cidades`, `kan-137-compressao-cache-api-publica`, `kan-140-lcp-login-admin-painel`, `kan-139-lcp-entrar-site-planos`.
- Alterar comportamento funcional do login ou do modo convidado.

## 6. Comportamento esperado

1. Arranque a frio (cache vazio) em `https://web.mayahtrip.com/`: o ecrã de login fica utilizável mais cedo (metas em AC-O1/AC-O2), sem mudança de copy, layout ou fluxos.
2. Fontes Instrument Serif e Plus Jakarta Sans continuam aplicadas no login e após «Explorar como convidado».
3. «Explorar como convidado» abre o passo 1 do assistente sem erro no console.
4. O script Google Identity Services (`gsi/client`) não bloqueia o caminho crítico até o utilizador precisar do botão Google.
5. Rotas pesadas (wizard, mapa, perfil) não precisam estar no bundle inicial necessário ao login.
6. Nenhuma alteração de comportamento funcional (auth, convidado, navegação).

## 7. Critérios de aceite

### Obrigatórios (AC-O)

- [ ] **AC-O1** — Dado cache vazio, viewport 390×844 e o mesmo script de medição (goto → `flt-glass-pane` → «Explorar como convidado» visível), quando se carrega `https://web.mayahtrip.com/` 5 vezes, então a mediana do tempo até o login pronto é ≤ 5,0 s e o máximo ≤ 6,5 s; evidência: saída do script (5 tempos), HAR sanitizado de 1 execução e screenshot; ambiente: HML, mesma máquina (carga < 4).

- [ ] **AC-O2** — Dado Lighthouse mobile 13.6.0, 3 execuções, quando se mede a mesma URL, então o TBT mediano é ≤ 1 200 ms e a Performance mediana é ≥ 50; evidência: 3 relatórios JSON/HTML anexados; ambiente: HML, mesma máquina.

- [ ] **AC-O3** — Dado o app após a mudança, quando se faz «Explorar como convidado» e abre o passo 1 do assistente, então as telas abrem normalmente, sem erro no console e com as fontes Instrument Serif e Plus Jakarta Sans aplicadas (regressão); evidência: prints antes/depois e log do console; ambiente: HML, 390×844.

### Desejáveis (AC-D)

- [ ] **AC-D1** — Dado Lighthouse mobile, quando se mede o LCP, então mediana ≤ 15 s (hoje 26,1 s); evidência: relatório Lighthouse; ambiente: HML.

## 8. Premissas e decisões

| ID  | Tipo     | Descrição | Dono | Validação |
| --- | -------- | --------- | ---- | --------- |
| P-1 | premissa | A medição «depois» usa o mesmo método, máquina e n ≥ do «antes» (Playwright n=5; Lighthouse mobile 13.6.0 n=3); alvo HML com carga < 4 para AC-O1 | QA / Developer | Comparar scripts e condições no relatório |
| P-2 | premissa | A parte de entrega (Brotli, Cache-Control, CDN) é da KAN-75 e não entra aqui; ganho máximo quando as duas saírem | Orquestrador | Issue KAN-75 |
| P-3 | premissa | O QA não tem o código do app (privado); o orquestrador deve repassar acesso ao Developer | Orquestrador | Acesso ao `mayahtrip-app` |
| D-1 | decisão | Fora de escopo deste lote: VPS, Apache, DNS, CDN e Brotli no servidor (KAN-75, KAN-65); dependência externa não bloqueia o resto | Developer / pedido lote 5 | Specs irmãs e KAN-75 |
| D-2 | decisão | Ordem da fila do lote 5: KAN-138 → KAN-136 → KAN-137 → KAN-140 → KAN-139 | Orquestrador | breakdown-specs |
| D-3 | decisão | Avaliação de skwasm/WASM e CanvasKit local fica nesta fatia; a escolha final segue o que o build Flutter estável permitir sem regressão funcional (AC-O3) | Developer | Medição local + AC-O3 |

## 9. Impactos

| Área                   | Impacto |
| ---------------------- | ------- |
| Arquitetura/contratos  | Bundle web pode passar a deferred components / renderer diferente; contrato de API inalterado |
| Dados                  | Não se aplica |
| UI/UX e acessibilidade | Mesmo visual e fontes; só tempo até interativo; sem mudança de contraste/SEO nesta fatia |
| Segurança              | Não cachear respostas autenticadas nem dados de utilizador; sem novos segredos |
| Observabilidade        | Evidências: Playwright, HAR sanitizado, Lighthouse JSON/HTML |

## 10. Plano de testes

- **Agente (antes/depois reprodutível):** build local Flutter web; Playwright (5 cargas, 390×844, cache vazio, mesmo script goto → `flt-glass-pane` → «Explorar como convidado»); Lighthouse mobile 13.6.0 (3 execuções) contra o build local ou preview; comparar medianas com o «antes» documentado.
- Widget/unitário: não é o núcleo; regressão visual/fontes coberta por inspeção + console.
- Integração: não se aplica (sem contrato de API novo).
- Manual no frame 390×844: «Explorar como convidado» → passo 1 do assistente; confirmar fontes e ausência de erro no console.
- **HML (oficial QA):** repetir medição com n ≥ do «antes»; PASS/FAIL por AC-O; reportar AC-D.
- Casos de borda: cache vazio vs quente; primeira execução com CPU saturada (descartar ou anotar como no «antes»).
- Ferramentas: curl -w (piso), Lighthouse mobile 13.6.0, Playwright, HAR sanitizado.

## 11. Riscos e rollback

| Risco | Probabilidade | Impacto | Mitigação |
| ----- | ------------- | ------- | --------- |
| Deferred loading quebra rota após login | média | alto | AC-O3; smoke do assistente passo 1 |
| skwasm/WASM regressão em browser alvo | média | alto | Manter fallback CanvasKit; só promover se AC-O passarem |
| Subconjunto de fontes corta glifo usado no login | baixa | médio | Checklist Instrument Serif + Plus Jakarta Sans no login |
| Medição HML com carga ≥ 4 enviesa resultado | média | médio | Exigir carga < 4 (AC-O1); anotar condições |

- Rollback: reverter o PR em `mayahtrip-app` (build web anterior).
- Critério para abortar: regressão funcional no login/convidado (AC-O3) ou Performance/TBT piores que o baseline sem caminho claro de recuperação.

## 12. Perguntas em aberto

| Pergunta | Bloqueante? | Dono | Prazo |
| -------- | ----------- | ---- | ----- |
| Caminhos exactos no `mayahtrip-app` privado (confirmados pelo Developer) | não | Developer | na implementação |
| Renderer final (canvaskit vs skwasm) após avaliação estável | não | Developer | após medição local |
| Acesso do Developer ao repo privado já está garantido pelo orquestrador? | não | Orquestrador | antes do PR de código |

## 13. Resultado

Login da web HML fica pronto em mediana ≤ 5,0 s a frio, com TBT mediano ≤ 1 200 ms e Performance mediana ≥ 50, sem mudar funcionalidade nem fontes de marca.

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
