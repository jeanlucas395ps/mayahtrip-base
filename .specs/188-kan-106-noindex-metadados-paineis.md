# KAN-106: painel e admin-painel fora dos buscadores, com title, description e lang corretos

**Status:** implementada (stage) · **Task:** KAN-106 · **Repos:** mayahtrip-web (painel.mayahtrip.com), mayahtrip-panel (admin-painel.mayahtrip.com) · **Última atualização:** 05/12/2026

## Contexto
As duas áreas autenticadas não tinham diretiva de indexação: sem meta robots, sem X-Robots-Tag e com /robots.txt caindo no fallback SPA (200 text/html). O site de planos tinha o mesmo title em todas as rotas, sem description, e `<html lang>` fixo em pt-BR mesmo com a interface em en/es.

## Regras
- Vhost SSL dos dois deploys (`scripts/lib/web-release.sh`): `Header always set X-Robots-Tag "noindex, nofollow, noarchive"`. Entra em produção só no deploy da main.
- `public/robots.txt` nos dois repos: `User-agent: *` + `Allow: /` (decisão da task: Allow + noindex, para o Google ler o noindex). Arquivo real, então o Apache serve text/plain sem cair no fallback SPA.
- `src/index.html` nos dois: `<meta name="robots" content="noindex, nofollow" />` e meta description (web: «Gerencie seu plano PRO e suas faturas na MayahTrip.»; panel: «Painel interno da MayahTrip.»).
- Site de planos: `Route.title` é uma chave de `textos.ts`; `TituloTraduzido` (TitleStrategy, `core/metadados.ts`) monta «<Página> | MayahTrip» no idioma ativo e atualiza meta description e `document.documentElement.lang`, também quando o idioma muda sem navegar.
  - Títulos: Entrar / Recuperar senha / Início / Seu plano / Pagamento / Faturas / Fatura (en: Sign in / Reset password / Home / Your plan / Payment / Invoices / Invoice; es: Entrar / Recuperar contraseña / Inicio / Tu plan / Pago / Facturas / Factura).
  - Description en «Manage your PRO plan and invoices on MayahTrip.»; es «Gestiona tu plan PRO y tus facturas en MayahTrip.».
- O admin-painel mantém o title «MayahTrip · Painel» (fora dos AC).

## Critérios de aceite
- AC-O1: curl -sI nos dois hosts → X-Robots-Tag com noindex e nofollow.
- AC-O2: /robots.txt → 200 text/plain; audit robots-txt passa.
- AC-O3: /entrar, /senha, /plano → title distinto, description, meta robots noindex e lang = idioma ativo.
- AC-O4: Lighthouse SEO ≥ 95 e Boas práticas 100. **Conflito:** com noindex o audit `is-crawlable` falha por definição e o SEO fica em 66 (todos os outros audits de SEO passam; BP 100). Pergunta aberta ao Jean/QA.

## Testes
- web: `src/app/core/metadados.spec.ts` (7). panel: `src/app/core/seo/kan-106-noindex.spec.ts`.
- `scripts/simulate-deploy-*.sh`, passo 5: vhost SSL com X-Robots-Tag e robots.txt válido (roda em Linux: usa `mv -T`).
