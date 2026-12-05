# 196 — KAN-106 (retrabalho QA 10557): X-Robots-Tag no build e publicação do painel.mayahtrip.com

**Repos:** mayahtrip-panel (admin-painel.mayahtrip.com) e mayahtrip-web (painel.mayahtrip.com)
**Branches:** panel `fix/kan-106-x-robots-htaccess-main` / `-stage`; web `fix/kan-106-painel-noindex-main` / `-stage`. PRs para a main abertos e **sem merge**: o merge na main do panel dispara produção e é do QA (depois de rever); o do web depende do Jean.

## Problema (QA 10557)
- AC-O1: `admin-painel` responde 200 em `/` e `/entrar` sem `X-Robots-Tag`, embora o PR #10 (4cebe90) tenha o `Header always set X-Robots-Tag` em `scripts/lib/web-release.sh`. O CSP aparece.
- `painel.mayahtrip.com` continua com o build de 02/12: sem header, `/robots.txt` devolve o index.html, title antigo.

## Causa
1. Desde a KAN-104 o deploy corre como `deploy@` (sem root). O passo do vhost SSL só roda se `[[ -f /etc/letsencrypt/live/<domínio>/fullchain.pem ]]`, e esse diretório não é legível para esse utilizador: o teste dá falso e o vhost SSL **deixou de ser sincronizado, em silêncio**. Evidência nos logs do Actions: deploys de 02/12 como root imprimem «vhost preparado: …-le-ssl.conf» e «vhosts actualizados e Apache recarregado»; desde o deploy como `deploy@` só há «vhost inalterado: …conf» (HTTP) e «Apache: sem reload». O vhost SSL em produção é o da KAN-98 (02/12), por isso tem CSP e não tem o X-Robots-Tag. O mesmo código existe no web.
2. Web: o PR #5 (KAN-106) foi só para a stage; o deploy roda em push na main, e a main do web nunca recebeu a KAN-106.

## Decisão
- `public/.htaccess` com `Header always set X-Robots-Tag "noindex, nofollow, noarchive"` (dentro de `<IfModule mod_headers.c>`). Vai no build/release e não depende de root nem de reescrever o vhost (o vhost tem `AllowOverride All` e o mod_headers está ativo, pois o CSP já sai). O header do vhost fica como segunda linha de defesa (`Header always set` repetido não duplica).
- O deploy passa a avisar («AVISO: certificado ilegível … vhost SSL NÃO sincronizado») quando salta o vhost SSL, em vez de falhar em silêncio.
- Web: a branch -main leva o conteúdo do #5 (cherry-pick) + o `.htaccess` + testes. O `/robots.txt` passa a sair como `text/plain` porque o ficheiro está no build (o Apache serve ficheiros existentes antes do fallback da SPA).
- **Não alterado (decisão pendente):** fazer o deploy voltar a sincronizar o vhost SSL (por exemplo testando a existência do `-le-ssl.conf`, legível, em vez do certificado). Isso mexe no vhost de produção, o `sudo cp` do utilizador `deploy` depende da allowlist da KAN-104 (não está no repo), e o CSP do vhost em produção continua com os hashes de 02/12. Fica como follow-up.

## Testes
- panel: `kan-106-noindex.spec.ts` (index.html e `public/.htaccess`); `simulate-deploy-admin-painel.sh` (com a checagem do `.htaccess`); build com `.htaccess` e `robots.txt` em `dist/browser`; Apache 2.4 local com as mesmas diretivas Directory/Rewrite do vhost: `X-Robots-Tag` em `/`, `/entrar`, `/robots.txt` (`text/plain`) e rota inexistente.
- web: `metadados.spec.ts` (121 testes ok): title das rotas reais `/entrar`, `/senha`, `/plano`, `/faturas` nos 3 idiomas (distintos, traduzidos, nunca a chave), `<html lang>` e title em en/es/pt-BR, `.htaccess`; mesma simulação, build e Apache local.
- Limites: o DOM final de uma SPA só se vê num browser (title/lang são aplicados por JS); aqui estão cobertos pelos testes de unidade. O deploy real e o `AllowOverride` do vhost de produção só se confirmam depois do merge (curl -sI).

## Como testar depois do deploy
- AC-O1: `curl -sI https://admin-painel.mayahtrip.com/` e `/entrar`, e `https://painel.mayahtrip.com/`: `X-Robots-Tag: noindex, nofollow, noarchive`.
- AC-O2: `curl -sI …/robots.txt` nos dois: 200 `text/plain`, `User-agent: * / Allow: /`; Lighthouse «robots-txt» passa.
- AC-O3: DOM dump de `/entrar`, `/senha`, `/plano` em pt-BR, en e es no painel.mayahtrip.com: title distinto por rota, meta description, meta robots noindex, `<html lang>` igual ao idioma.
- AC-O4: Lighthouse mobile/desktop (SEO ≥ 95).
