# [Segurança][api-v2] Endurecer os pipelines de deploy: known_hosts obrigatório, utilizador não-root e actions fixadas por SHA (KAN-104)

- Slug: `kan-104-hardening-deploy`
- Status: `rascunho`
- Data: 2026-12-02
- Última atualização: 2026-12-02
- Responsável: Developer MayahTrip
- Repositório: `mayahtrip-backend` + `mayahtrip-panel` + `mayahtrip-web` + `mayahtrip-app`
- Docs relacionados: `.docs/ARCHITECTURE.md` §3–4, `.docs/DEVELOPMENT.md` §10, `.docs/QA.md`, `.docs/OBSERVABILITY.md`
- Specs relacionadas: `114-kan-133-deploy-atomico.md` (releases atómicas e vhosts); irmãs de segurança `kan-98-csp-frontends`
- ADRs relacionados: nenhum
- Issue: [KAN-104](https://mayahtripdev.atlassian.net/browse/KAN-104) · épico [KAN-6](https://mayahtripdev.atlassian.net/browse/KAN-6)
- Dependência: acesso root à VPS para criar o utilizador (Jean); a rotação das chaves de TESTE fica fora desta task

## 1. Contexto

**Fato:** os workflows `deploy-hml.yml` de `mayahtrip-backend`, `mayahtrip-panel`, `mayahtrip-web` e `mayahtrip-app` fazem deploy por SSH como `root@72.62.138.110`. Quando o secret `DEPLOY_SSH_KNOWN_HOSTS` está vazio, aceitam a chave do servidor com `ssh-keyscan` (trust on first use), sem verificar fingerprint. Usam actions por tag mutável (`actions/checkout@v4`, `actions/setup-node@v4`, `webfactory/ssh-agent@v0.9.0`, `subosito/flutter-action@v2`), e o `webfactory/ssh-agent` recebe a chave privada de deploy.

**Fato:** o processo da API corre como `root` (`node /var/www/mayahtrip/current/dist/main.js`), o PM2 está no utilizador `root` (`pm2-root.service`) e `/var/www/mayahtrip` pertence a outro utilizador (`prometheus`). O `scripts/deploy-teste.sh` chama `pm2 startup systemd -u root`.

**Custo de não resolver:** comprometimento de uma action de terceiro ou MITM na ligação SSH do runner dá root na VPS que guarda os dados de todas as superfícies; qualquer RCE futura na API (dependência, upload) já corre como root.

**Hipótese de causa raiz:** o pipeline foi montado para o ambiente de teste sem hardening; a automação de deploy e o bootstrap do servidor estão no mesmo script e no mesmo utilizador.

## 2. Necessidade de negócio

Fechar os requisitos de segurança de CI/CD do ciclo "pronto para produção" sem parar o deploy HML. A entrega é observável por inspeção dos workflows, pelo utilizador do processo da API e por um deploy HML verde.

## 3. Objetivo e resultado observável

1. Os workflows não aceitam host key por `ssh-keyscan` e falham se `DEPLOY_SSH_KNOWN_HOSTS` estiver vazio.
2. Nenhum workflow usa `root@` por omissão; o deploy HML usa um utilizador dedicado `deploy`.
3. Todas as actions usam SHA completo de 40 caracteres.
4. O processo da API corre com o utilizador `deploy`, não `root`.
5. O deploy HML conclui com sucesso depois da migração.
6. O GitHub Environment `production` existe com revisão obrigatória e política de branch `main`, preparado para receber secrets próprios quando o servidor de produção existir.

## 4. Usuários e permissões

| Persona/papel | O que pode fazer | Restrições |
| ------------- | ---------------- | ---------- |
| Developer | Correr deploy HML, ver logs, fazer rollback | Sem root no dia a dia; SSH como `deploy` |
| Deploy user (`deploy`) | Escrever releases, ler/escrever `.env`, recarregar Apache via sudo restrito | Sem shell root; sem acesso a outros serviços |
| Jean (admin) | Criar utilizador, rodar bootstrap, gerir secrets | Acesso root pontual |
| GitHub Actions | Autenticar por chave SSH e publicar | `permissions: contents: read`; known_hosts obrigatório |

## 5. Escopo

### 5.1 Dentro do escopo

- Criar o utilizador `deploy` na VPS, com chave SSH de deploy, home, grupo `www-data` e sudoers restrito.
- Dar ao `deploy` escrita em `/var/www/mayahtrip`, `/var/www/mayahtrip-releases` (se existir), `/var/www/src`, `/var/www/painel-releases`, `/var/www/admin-painel-releases`, `/var/www/web-releases` e respetivos `releases/`.
- Migrar o PM2 da API de `root` para `deploy` (`pm2 startup systemd -u deploy`), mantendo o processo online e o healthcheck verde.
- Atualizar os quatro workflows:
  - `permissions: contents: read` no topo.
  - Actions fixadas por SHA completo, com comentário da versão.
  - `DEPLOY_SSH_KNOWN_HOSTS` obrigatório; sem `ssh-keyscan`; `StrictHostKeyChecking=yes`.
  - Sem default `root@`; exigir `DEPLOY_SSH_HOST` definido.
- Atualizar os scripts de deploy:
  - Default `deploy@72.62.138.110`.
  - `ssh`/`scp` com `StrictHostKeyChecking=yes`.
  - Bootstrap de servidor (apt, Node, Postgres, Redis, Kafka, Apache, vhosts, `pm2 startup`) só com `DEPLOY_BOOTSTRAP=1` e utilizador root; o deploy normal não faz bootstrap.
  - Remover `chown -R www-data` e `pm2 startup -u root` do caminho de deploy.
  - Usar `sudo` restrito para copiar vhost, `a2ensite`, `a2enmod`, `configtest` e `systemctl reload apache2`.
- Criar o GitHub Environment `production` nos quatro repositórios com required reviewer (Jean) e branch policy `main`.
- Atualizar a variável `DEPLOY_SSH_HOST` dos environments `hml` para `deploy@72.62.138.110`.
- Verificar o deploy HML de cada repositório após o merge.

### 5.2 Fora de escopo

- Criar o servidor de produção ou o workflow de promoção HML→produção (decisão 8 do ciclo 2; será criado já com este padrão).
- Rotação das chaves SSH atuais (item 11 do Jean).
- Migrar para outra plataforma de deploy, Nginx, Kubernetes ou CDN.
- Separar PROD/HML em servidores distintos (task do perfil de produção).
- Alterar a aplicação, a API ou a lógica de negócio.
- Configurar secrets de produção (sem servidor de produção; ficam documentados como pendência).

## 6. Comportamento esperado

### 6.1 Workflows

1. O job `test` continua a correr em `push` para `main` e em `workflow_dispatch`.
2. O job `deploy` usa `environment: hml` e lê `DEPLOY_SSH_HOST` de `vars`.
3. Antes do SSH, o passo "Known hosts" falha com mensagem clara se `DEPLOY_SSH_KNOWN_HOSTS` estiver vazio; não há fallback.
4. O runner escreve o known_hosts com permissões `600`.
5. As actions são referenciadas por SHA completo; o comentário indica a versão (ex.: `# v4.4.0`).
6. O workflow tem `permissions: contents: read` no topo; nenhum job pede `write`.

### 6.2 Servidor

1. O utilizador `deploy` existe, tem home, shell `bash`, chave em `~/.ssh/authorized_keys`, e está no grupo `www-data`.
2. `sudo -n` do `deploy` funciona apenas para os comandos allowlisted; `sudo -n true` pode falhar (não é necessário shell root).
3. O PM2 da API corre no utilizador `deploy`; `pm2-root.service` fica desativado e sem apps.
4. `/var/www/mayahtrip`, `/var/www/src` e as raízes `*-releases` pertencem a `deploy:www-data`, com modo que permite escrita do deploy e leitura do Apache.
5. O processo da API (`dist/main.js`) corre como `deploy`.
6. O healthcheck `http://127.0.0.1:3000/v1/trips` responde 2xx–4xx após a migração.
7. O deploy normal (sem `DEPLOY_BOOTSTRAP`) não instala pacotes, não altera Postgres/Redis/Kafka e não escreve vhosts se estes não mudarem.

### 6.3 Ambiente `production`

1. O environment existe nos quatro repositórios.
2. Tem pelo menos um required reviewer (Jean).
3. A deployment branch policy permite apenas `main`.
4. Os secrets `DEPLOY_SSH_HOST`, `DEPLOY_SSH_KNOWN_HOSTS` e `DEPLOY_SSH_PRIVATE_KEY` de produção serão valores próprios, distintos do HML, quando o servidor de produção existir; até lá, o environment fica criado e protegido, sem valores copiados do HML.

## 7. Critérios de aceite

### Obrigatórios (AC-O)

- [ ] **AC-O1** — Dado os quatro workflows e os scripts de deploy, quando se procura `ssh-keyscan` e `root@`, então não há fallback `ssh-keyscan` nem utilizador `root` por omissão; evidência: `grep -RInE "ssh-keyscan|root@" .github/workflows scripts` (só comentários/documentação, se existirem).
- [ ] **AC-O2** — Dado os quatro workflows, quando se procura `uses: .*@v`, então todas as actions usam SHA de 40 caracteres; evidência: `grep -nE "uses:" .github/workflows/deploy-hml.yml` com SHA.
- [ ] **AC-O3** — Dado a VPS, quando se corre `ps -o user= -p $(pgrep -f 'dist/main.js')`, então o processo da API não corre como `root`; evidência: saída `deploy`.
- [ ] **AC-O4** — Dado um deploy HML após o merge, quando o workflow corre, então conclui com sucesso e o healthcheck público responde; evidência: link do run e `curl` em `https://api-v2.mayahtrip.com/v1/trips`.
- [ ] **AC-O5** — Dado o GitHub Environment `production`, quando se revê, então tem required reviewer e branch policy `main`; evidência: `gh api repos/<owner>/<repo>/environments/production` sem valores de secrets.
- [ ] **AC-O6** — Dado os quatro workflows, quando se lê o topo, então existe `permissions: contents: read`; evidência: `grep -n "permissions:" .github/workflows/deploy-hml.yml`.

### Desejáveis (AC-D)

- [ ] **AC-D1** — Dado os quatro repositórios, quando o Dependabot estiver configurado, então mantém as actions atualizadas por SHA; evidência: PR do Dependabot. Não implementado nesta fatia.
- [ ] **AC-D2** — Dado o environment `production`, quando o workflow de promoção for criado, então usa secrets próprios e aprovação manual; evidência: workflow + environment. Dependente do servidor de produção.

## 8. Premissas e decisões

| ID  | Tipo     | Descrição | Dono | Validação |
| --- | -------- | --------- | ---- | --------- |
| P-1 | premissa | O utilizador dedicado chama-se `deploy` e usa a mesma chave SSH já autorizada em `root` | Jean/Developer | AC-O3/AC-O4 |
| P-2 | premissa | O `deploy` precisa de sudo apenas para: `cp`/`rm` de vhosts, `a2ensite`, `a2enmod`, `apache2ctl configtest`, `systemctl reload apache2` | Developer | `sudo -l` do deploy |
| P-3 | premissa | O Apache lê as releases com as permissões padrão (755/644); não é necessário `chown www-data` no deploy | Developer | AC-O4 |
| P-4 | premissa | O PM2 global está instalado e pode ser usado pelo `deploy`; o daemon é por utilizador | Developer | AC-O3 |
| P-5 | premissa | O healthcheck atual `/v1/trips` continua a ser o gate da API | Código KAN-133 | AC-O4 |
| D-1 | decisão | O bootstrap de servidor fica separado do deploy normal (`DEPLOY_BOOTSTRAP=1`, root); o deploy diário corre como `deploy` | Issue KAN-104 | AC-O1/AC-O4 |
| D-2 | decisão | As actions são fixadas por SHA completo, com comentário da versão; Dependabot fica para follow-up | Issue KAN-104 | AC-O2 |
| D-3 | decisão | O environment `production` é criado já protegido, mas sem secrets copiados do HML; os valores entram com o servidor de produção | Issue KAN-104 + decisão 8 do ciclo 2 | AC-O5 |

## 9. Impactos

| Área                   | Impacto |
| ---------------------- | ------- |
| Arquitetura/contratos  | Muda o utilizador e o caminho do deploy; não muda contrato de API |
| Dados                  | Nenhuma migração de dados; Postgres/Redis/Kafka continuam locais |
| UI/UX e acessibilidade | Nenhum |
| Segurança              | Elimina root no deploy e TOFU; reduz cadeia de supply chain |
| Observabilidade        | Logs do PM2 passam para `/home/deploy/.pm2/logs`; healthcheck mantém-se |

## 10. Plano de testes

- **Inspeção:** `grep` de `ssh-keyscan`, `root@`, `uses:`, `permissions:` nos quatro workflows e scripts.
- **Sintaxe:** `bash -n` em todos os scripts alterados; validação YAML dos workflows.
- **Servidor:** `id deploy`, `sudo -l -U deploy`, `ps -o user= -p $(pgrep -f dist/main.js)`, `pm2 jlist` como deploy, `curl` local em `/v1/trips`.
- **Deploy HML:** `workflow_dispatch` nos quatro repos; acompanhar com `gh run watch`; validar healthcheck público.
- **Environment:** `gh api repos/<owner>/<repo>/environments/production` para regras; sem leitura de secrets.
- **Regressão:** `npm test` no backend/painel/web, `flutter test` no app (o pipeline já corre); verificar os três hosts e a API no fim.

## 11. Riscos e rollback

| Risco | Probabilidade | Impacto | Mitigação |
| ----- | ------------- | ------- | --------- |
| Downtime durante a migração do PM2 root→deploy | Média | Alto | Janela curta; parar root e subir deploy na mesma sessão; healthcheck antes de fechar |
| `deploy` sem permissão em algum caminho e deploy falhar | Média | Médio | Preflight dos scripts verifica escrita; chown explícito antes do merge |
| Sudoers demasiado amplo | Baixa | Alto | Allowlist por comando e caminho; revisão com `sudo -l` |
| Workflow falhar por known_hosts com formato inesperado | Média | Médio | Testar `ssh -o StrictHostKeyChecking=yes` como deploy antes do merge; manter rollback para root temporário |
| Environment `production` sem secrets reais | Alta | Baixo | Documentado como pendência; não bloqueia HML; entra com o servidor novo |
| Pipeline de outro repo correr durante a janela de migração | Baixa | Alto | Migrar e atualizar a variável na mesma janela; não fazer merge de outros repos até validar |

- **Rollback do deploy:** reverter o merge do PR; os scripts antigos voltam a correr como root. Em emergência, repor `DEPLOY_SSH_HOST=root@72.62.138.110` e reativar `pm2-root.service` com a release atual.
- **Rollback do PM2:** parar o PM2 do `deploy`, reativar `pm2-root.service`, `pm2 start` do ecosystem na release atual e validar `/v1/trips`.
- **Critério para abortar:** se o healthcheck da API não voltar em 60 s após a migração, restaurar root e parar a mudança.

## 12. Perguntas em aberto

| Pergunta | Bloqueante? | Dono | Prazo |
| -------- | ----------- | ---- | ----- |
| Quem é o required reviewer além do Jean? | não | Jean | Próximo ciclo |
| O servidor de produção usará o mesmo domínio/IP ou um novo? | não | Jean | Quando o servidor existir |
| Vamos configurar Dependabot para actions? | não | Developer | Próximo ciclo |
| O `deploy` deve ter shell restrita (`git-shell`/`rbash`)? | não | Segurança | Próximo ciclo |

## 13. Resultado

O deploy HML corre como `deploy`, sem root por omissão e sem TOFU, com actions fixadas por SHA, a API corre sem privilégios e o environment `production` existe protegido para a promoção futura.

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
