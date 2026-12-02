# [Segurança][panel] Adicionar Content-Security-Policy e frame-ancestors ao painel, ao site de planos e ao web (KAN-98)

- Slug: `kan-98-csp-frontends`
- Status: `rascunho`
- Data: 2026-12-02
- Última atualização: 2026-12-02
- Responsável: Developer MayahTrip
- Repositório: `mayahtrip-panel` + `mayahtrip-web` + `mayahtrip-app`
- Docs relacionados: `.docs/ARCHITECTURE.md`, `.docs/DEVELOPMENT.md` §9, `.docs/OBSERVABILITY.md`, `.docs/QA.md`
- Specs relacionadas: `114-kan-133-deploy-atomico.md` (vhosts e releases atómicas); irmãs de segurança `kan-104-hardening-deploy`
- ADRs relacionados: nenhum
- Issue: [KAN-98](https://mayahtripdev.atlassian.net/browse/KAN-98) · épico [KAN-6](https://mayahtripdev.atlassian.net/browse/KAN-6)
- Dependência: KAN-74 trata HSTS/nosniff/X-Frame-Options e deixa CSP fora de escopo; esta spec cobre só CSP, incluindo `frame-ancestors`

## 1. Contexto

**Fato:** os três front-ends V2 servidos pelo Apache da VPS — `admin-painel.mayahtrip.com` (Angular, painel de administração), `painel.mayahtrip.com` (Angular, site de planos/checkout) e `web.mayahtrip.com` (Flutter web) — não enviam `Content-Security-Policy` nem `Content-Security-Policy-Report-Only`. O painel guarda o access token de administrador em `sessionStorage`; o site de planos guarda a sessão do viajante em `localStorage`. Qualquer XSS lê o token.

**Fato:** o ciclo de segurança de 2026-12-01 não encontrou XSS (semgrep sem achados de `innerHTML`/`bypassSecurityTrust`). A CSP é defesa em profundidade, não correção de uma falha explorada.

**Custo de não resolver:** uma dependência comprometida ou conteúdo de utilizador renderizado no painel de moderação/denúncias passa a ter caminho direto para o token de administrador ou a sessão do viajante; sem `frame-ancestors`, o painel pode ser embutido em iframe para clickjacking em ações de estorno/planos.

**Hipótese de causa raiz:** os vhosts dos SPAs só têm `Cache-Control`; o hardening de headers não foi configurado. Os vhosts são gerados por `scripts/lib/web-release.sh` em cada repositório e reaplicados no deploy atómico (KAN-133), portanto a correção durável é nesse gerador, não apenas no servidor.

## 2. Necessidade de negócio

Fechar o requisito de defesa em profundidade do ciclo "pronto para produção" nos três front-ends, sem quebrar login, navegação, checkout nem o arranque do Flutter web. A entrega é observável por headers HTTP, consola do browser e tentativa de iframe.

## 3. Objetivo e resultado observável

1. `GET /` por HTTPS nos três hosts devolve `Content-Security-Policy` em modo enforce com `frame-ancestors 'none'` e `object-src 'none'`.
2. Login e navegação principais do painel e do site de planos, e arranque/login do web, funcionam sem violações CSP na consola.
3. O painel não pode ser embutido num iframe de outro domínio.
4. O próximo deploy de cada repositório reaplica a mesma CSP sem intervenção manual.

## 4. Usuários e permissões

| Persona/papel | O que pode fazer | Restrições |
| ------------- | ---------------- | ---------- |
| Administrador | Continuar a entrar e operar o painel | Sem mudança de auth; token continua em `sessionStorage` |
| Viajante | Continuar a entrar e fazer checkout no site de planos | Sem mudança de sessão; token continua em `localStorage` |
| Viajante web | Continuar a abrir o app Flutter e entrar com Google | CanvasKit e GIS precisam de origens permitidas |
| Developer/QA | Verificar headers, consola e iframe | Acesso aos três hosts e ao repositório |

## 5. Escopo

### 5.1 Dentro do escopo

- `mayahtrip-panel`: acrescentar CSP ao vhost SSL gerado por `scripts/lib/web-release.sh`.
- `mayahtrip-web`: acrescentar CSP ao vhost SSL gerado por `scripts/lib/web-release.sh`.
- `mayahtrip-app`: acrescentar CSP ao vhost SSL gerado por `scripts/lib/web-release.sh`, com as origens do Flutter web/CanvasKit e do Google Sign-In.
- CSP enforce (não apenas Report-Only) já no primeiro deploy, com allowlist mínima por host.
- Reaplicação da CSP pelo deploy atómico existente e verificação nos três hosts.
- Teste de iframe do `admin-painel` bloqueado.
- Teste de consola sem violações nas telas principais.

### 5.2 Fora de escopo

- HSTS, `X-Content-Type-Options`, `X-Frame-Options` e redirect HTTP→HTTPS: KAN-74.
- Migrar tokens de `sessionStorage`/`localStorage` para cookies `HttpOnly`: decisão de arquitetura separada.
- `report-uri`/`report-to` e serviço de recolha de relatórios: AC-D1, sem endpoint escolhido.
- Brotli/CDN/cache: KAN-75.
- Endurecimento do pipeline e do utilizador de deploy: `kan-104-hardening-deploy`.
- Alterar código Angular/Flutter para remover `unsafe-inline` ou nonces.

## 6. Comportamento esperado

### 6.1 Política por host

**Painel (`admin-painel.mayahtrip.com`)** — Angular, fontes Google, bandeiras `flagcdn.com`, imagens `https:`:

```text
default-src 'self';
script-src 'self';
style-src 'self' 'unsafe-inline' https://fonts.googleapis.com;
font-src 'self' https://fonts.gstatic.com;
img-src 'self' data: https:;
connect-src 'self' https://api-v2.mayahtrip.com;
frame-ancestors 'none';
object-src 'none';
base-uri 'self';
form-action 'self'
```

**Site de planos (`painel.mayahtrip.com`)** — Angular, mesmas fontes, sem `flagcdn` conhecido; usa `https:` para imagens:

```text
default-src 'self';
script-src 'self';
style-src 'self' 'unsafe-inline' https://fonts.googleapis.com;
font-src 'self' https://fonts.gstatic.com;
img-src 'self' data: https:;
connect-src 'self' https://api-v2.mayahtrip.com;
frame-ancestors 'none';
object-src 'none';
base-uri 'self';
form-action 'self'
```

**Web/Flutter (`web.mayahtrip.com`)** — CanvasKit em `www.gstatic.com`, fontes `fonts.gstatic.com`, Google Sign-In em `accounts.google.com`:

```text
default-src 'self';
script-src 'self' 'wasm-unsafe-eval' https://www.gstatic.com https://accounts.google.com;
style-src 'self' 'unsafe-inline';
font-src 'self' data: https://fonts.gstatic.com;
img-src 'self' data: blob: https:;
connect-src 'self' https://api-v2.mayahtrip.com https://www.gstatic.com https://accounts.google.com;
frame-src https://accounts.google.com;
worker-src 'self' blob:;
frame-ancestors 'none';
object-src 'none';
base-uri 'self';
form-action 'self'
```

### 6.2 Regras

1. O header é emitido no vhost SSL, uma vez por host, com `Header always set Content-Security-Policy "..."`.
2. O vhost HTTP continua só a redirecionar para HTTPS; não precisa de CSP.
3. A CSP é gerada pelo mesmo script que gera o vhost, para sobreviver ao próximo deploy.
4. Se uma origem necessária for descoberta em falta, ajusta-se a allowlist no gerador e redeploya-se; não se remove a política inteira.
5. `frame-ancestors 'none'` e `object-src 'none'` são obrigatórios em todos os hosts.
6. A política não usa `unsafe-eval`; no Flutter usa `'wasm-unsafe-eval'`, que só permite WebAssembly.

## 7. Critérios de aceite

### Obrigatórios (AC-O)

- [ ] **AC-O1** — Dado cada um dos três hosts (`admin-painel`, `painel`, `web`), quando se faz `GET /` por HTTPS, então a resposta inclui `Content-Security-Policy` em enforce com `frame-ancestors 'none'` e `object-src 'none'`; evidência: `curl -sk -D - -o /dev/null https://<host>/ | grep -i content-security-policy` nos três hosts.
- [ ] **AC-O2** — Dado o painel e o site de planos, quando se faz login de teste e se navega pelas telas principais, então não há violações CSP na consola do browser; evidência: consola do Playwright/Chromium sem entradas `Refused to ... because it violates the following Content Security Policy`, sem tokens visíveis.
- [ ] **AC-O3** — Dado o web Flutter, quando se abre `https://web.mayahtrip.com/` e se chega ao login, então a aplicação arranca e não há violações CSP na consola; evidência: consola do Playwright/Chromium e screenshot do login.
- [ ] **AC-O4** — Dado uma página externa de teste com `<iframe src="https://admin-painel.mayahtrip.com/">`, quando é aberta no browser, então o iframe é bloqueado por `frame-ancestors`; evidência: consola do browser com recusa e screenshot.
- [ ] **AC-O5** — Dado o gerador de vhost de cada repositório, quando se inspeciona o vhost SSL gerado, então a CSP está no ficheiro e o deploy atómico a reaplica; evidência: `grep -n "Content-Security-Policy" scripts/lib/web-release.sh` e `curl` após deploy.

### Desejáveis (AC-D)

- [ ] **AC-D1** — Dado a CSP em produção, quando se configura `report-uri`/`report-to`, então os relatórios chegam a um endpoint ou serviço de monitorização; evidência: relatório recebido. Não implementado nesta fatia (sem endpoint escolhido).

## 8. Premissas e decisões

| ID  | Tipo     | Descrição | Dono | Validação |
| --- | -------- | --------- | ---- | --------- |
| P-1 | premissa | A CSP entra em enforce, não em Report-Only, porque o AC-O1 do Jira exige enforce | Issue KAN-98 | AC-O1 |
| P-2 | premissa | `style-src 'unsafe-inline'` é necessário porque Angular injeta estilos inline; não há nonce no build | Developer | AC-O2 |
| P-3 | premissa | `'wasm-unsafe-eval'` é necessário para o CanvasKit do Flutter web | Developer | AC-O3 |
| P-4 | premissa | `accounts.google.com` é necessário para o GIS sob demanda no web | Código `web/index.html` | AC-O3 |
| P-5 | premissa | As imagens externas do painel/site usam `https:`; não há origem fixa além de `flagcdn.com` | Developer | AC-O2 |
| D-1 | decisão | A CSP é gerada no `web-release.sh` de cada repo, junto do vhost, e não apenas aplicada à mão no servidor | Issue KAN-98 + KAN-133 | AC-O5 |
| D-2 | decisão | `frame-ancestors 'none'` substitui `X-Frame-Options` nesta fatia; HSTS/nosniff ficam na KAN-74 | Issue KAN-98 | Escopo §5.2 |

## 9. Impactos

| Área                   | Impacto |
| ---------------------- | ------- |
| Arquitetura/contratos  | Nenhum contrato de API; muda o header dos três vhosts estáticos |
| Dados                  | Não se aplica |
| UI/UX e acessibilidade | Nenhuma mudança visual; risco de bloqueio de recurso se a allowlist faltar |
| Segurança              | Reduz superfície de XSS/clickjacking; token continua em storage web (fora de escopo) |
| Observabilidade        | Sem `report-uri` nesta fatia; violações visíveis na consola durante a verificação |

## 10. Plano de testes

- **Headers:** `curl -sk -D - -o /dev/null` nos três hosts; grep de `Content-Security-Policy`, `frame-ancestors`, `object-src`.
- **Console:** Playwright/Chromium em `admin-painel` e `painel` com login de teste; recolher `console` e `pageerror`; falhar se houver violação CSP.
- **Web:** Playwright/Chromium em `web.mayahtrip.com`; esperar o splash sair e a tela de login; recolher consola.
- **Iframe:** página local com iframe do `admin-painel`; verificar recusa.
- **Idempotência:** correr o deploy de cada repo e repetir os curls; a CSP deve manter-se.
- **Regressão:** `npm test` no painel e no web; `flutter test` no app (o pipeline já corre).

## 11. Riscos e rollback

| Risco | Probabilidade | Impacto | Mitigação |
| ----- | ------------- | ------- | --------- |
| CSP bloquear um recurso não previsto (fonte, imagem, worker) | Média | Alto (tela quebrada) | Testar os três hosts com Playwright antes de considerar pronto; allowlist por host |
| Flutter não arrancar por falta de `wasm-unsafe-eval`/gstatic | Média | Alto | AC-O3 dedicado; ajustar allowlist e redeployar |
| Deploy reescrever vhost e perder a CSP | Baixa | Médio | CSP no gerador `web-release.sh`, não só no servidor; AC-O5 |
| `unsafe-inline` em styles reduz o ganho | Baixa | Baixo | Aceite nesta fatia; nonce/hash é evolução separada |

- **Rollback:** remover a linha `Header always set Content-Security-Policy` do gerador e redeployar; ou, em emergência, substituir o header por `Content-Security-Policy-Report-Only` no vhost e recarregar o Apache. O deploy atómico mantém a release anterior.
- **Critério para abortar:** se o login do painel, o checkout do site ou o arranque do web não funcionarem com a CSP e a allowlist não resolver em 1 iteração, voltar a Report-Only e abrir item de follow-up.

## 12. Perguntas em aberto

| Pergunta | Bloqueante? | Dono | Prazo |
| -------- | ----------- | ---- | ----- |
| Qual endpoint/serviço recebe os relatórios CSP (`report-uri`/`report-to`)? | não | Segurança/Jean | Próximo ciclo |
| Vale migrar tokens para cookie `HttpOnly` no painel/site? | não | Arquitetura | Próximo ciclo |
| O `frame-ancestors 'none'` deve ser `'self'` em algum host? | não | Segurança | Revisão da spec |

## 13. Resultado

Os três front-ends V2 respondem com CSP enforce contendo `frame-ancestors 'none'` e `object-src 'none'`, sem violações nas telas principais, e o próximo deploy reaplica a política automaticamente.

## 14. Definition of Ready

- [x] Problema, usuário e valor claros
- [x] Escopo e fora de escopo explícitos
- [x] Critérios de aceite mensuráveis (`AC-*`)
- [x] Premissas com dono e validação
- [x] Impactos mapeados
- [x] Plano de testes definido
- [x] Riscos e rollback definidos
- [x] Sem pergunta bloqueante em aberto
- [ ] Spec revisada com `refine-spec` (skill não existe neste workspace)
- [ ] Aprovada pelo responsável
