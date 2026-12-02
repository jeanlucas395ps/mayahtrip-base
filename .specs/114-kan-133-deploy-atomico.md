# [QA][app-v2] Deploy atômico e reload condicional do Apache (KAN-133)

- Slug: `kan-133-deploy-atomico`
- Status: `rascunho`
- Data: 2026-12-02
- Última atualização: 2026-12-02
- Responsável: Developer MayahTrip
- Repositório: `mayahtrip-app`, `mayahtrip-backend`, `mayahtrip-web`, `mayahtrip-panel`
- Docs relacionados: `.docs/QA.md` (§4 fluxo crítico 1), `.docs/ARCHITECTURE.md`, `.docs/OBSERVABILITY.md`
- Specs relacionadas: nenhuma (fatia de infra de deploy; irmãs desta fila: `kan-142-criar-viagem-overlay-chips`, `kan-116-rotulos-botoes-icone`)
- ADRs relacionados: nenhum
- Issue: [KAN-133](https://mayahtripdev.atlassian.net/browse/KAN-133) · épico [KAN-7](https://mayahtripdev.atlassian.net/browse/KAN-7)

## 1. Contexto

**Problema:** em 2026-12-01 (Europe/Lisbon) o arranque de https://web.mayahtrip.com ficou em tela branca de forma intermitente. No caso oficial, `flutter_bootstrap.js` (e muitas vezes o `index`) devolvem 200, `main.dart.js` é pedido, mas a resposta não chega ao browser (status -1, sem TTFB, 0 bytes, sem cabeçalhos) durante ≥ 60 s; `flt-glass-pane` não é criado.

**Fatos (observação QA):**
- Runner do GitHub Actions: `ubuntu-latest` (não a VPS). Deploy entra por SSH e corre `scripts/deploy-web.sh` (`mayahtrip-app`) ou `scripts/deploy-teste.sh` (`mayahtrip-backend`).
- Ambos reescrevem o vhost Apache a cada deploy e executam `apache2ctl configtest` + `systemctl reload apache2`.
- Web publica com `rsync -az --delete` direto em `/var/www/web`, sem pasta versionada nem troca de symlink.
- A correlação temporal com reload/rsync **não é uniforme**: houve brancos durante deploy, 0 brancos em outros deploys com reload, e 6 brancos oficiais (janela A 20:00–20:07) **sem** deploy na VPS.
- Num caso pós-deploy, o JS chegou completo mas uma font (`PlusJakartaSans-SemiBold.ttf`) falhou com o mesmo padrão (`ERR_EMPTY_RESPONSE`) e o ecrã ficou branco.
- Hipótese principal de causa (não prova): reload desnecessário do Apache e/ou stress na VPS (rsync, npm, pm2) a derrubar ligações em curso; agravante: `rsync --delete` sem release atómico.

**Quem sente:** qualquer visitante de staging `web.mayahtrip.com` (convidado ou autenticado); impacto crítico — nenhum fluxo funciona enquanto a página fica branca.

## 2. Necessidade de negócio

Eliminar a tela branca por falha de transporte de JS/assets críticos em idle e durante/após deploys de web e de backend, tornando a publicação atómica e o reload do Apache condicional. Sem isso, o staging (e o padrão de deploy) permanece instável no arranque.

## 3. Objetivo e resultado observável

- Publicação web atómica: `releases/<timestamp-sha>` + symlink `current` (troca com `ln -sfn` + `mv -T`); DocumentRoot aponta para `current`; nunca `rsync --delete` no diretório vivo; últimas N releases mantidas para rollback.
- Reload do Apache **só** quando o vhost gerado difere do atual (`cmp`); vhost escrito em ficheiro temporário; se mudar: `apache2ctl configtest` + `systemctl reload apache2`.
- API: `pm2 reload` (não `restart`).
- Cache: `index.html`, `flutter_bootstrap.js` e `flutter_service_worker.js` sem cache; assets com hash com cache longo.
- Preflight: se faltar permissão ou pasta na VPS, o script aborta **antes** de mudar qualquer coisa, com mensagem clara.
- Nenhum segredo nem chave SSH é alterado.
- O mesmo padrão de deploy atómico/condicional aplica-se aos scripts de `mayahtrip-web` (painel.mayahtrip.com) e `mayahtrip-panel` (admin-painel.mayahtrip.com).

## 4. Usuários e permissões

| Persona/papel | O que pode fazer | Restrições |
| ------------- | ---------------- | ---------- |
| Visitante de staging (anon/convidado) | Carregar `web.mayahtrip.com` e ver o login renderizado | Não altera deploy |
| Pipeline CI (environment `hml`) | Publicar via SSH + script no servidor | Sem alterar segredos/chaves SSH; aborta no preflight se faltar pasta/permissão |
| Operador VPS / Jean | Fornecer logs Apache para AC-D2 | Dependência externa |
| Monitoring | Fornecer série de timeouts da VPS para AC-D2 | Dependência externa |

## 5. Escopo

### 5.1 Dentro do escopo

Repos e artefactos:

| Repo | Artefacto | Domínio / superfície |
| ---- | --------- | -------------------- |
| `mayahtrip-app` | `scripts/deploy-web.sh`, `.github/workflows/deploy-hml.yml` | web.mayahtrip.com (app Flutter web) |
| `mayahtrip-backend` | `scripts/deploy-teste.sh` (e workflow de deploy hml associado) | api-v2 (mesma VPS; vhost + pm2) |
| `mayahtrip-web` | script de deploy do repo | painel.mayahtrip.com |
| `mayahtrip-panel` | script de deploy do repo | admin-painel.mayahtrip.com |

Comportamento obrigatório nos scripts aplicáveis:

- Release versionada em `<raiz>/releases/<timestamp-sha>`, troca atómica do symlink `current` (`ln -sfn` + `mv -T`), retenção das últimas N releases para rollback.
- DocumentRoot aponta para `current`; **nunca** `rsync --delete` no diretório vivo.
- Vhost gerado em ficheiro temporário, comparado com `cmp` ao atual; só se mudar: `apache2ctl configtest` e `systemctl reload apache2`.
- `pm2 reload` (não `restart`) na API (`mayahtrip-backend`).
- Cabeçalhos de cache: `index.html`, `flutter_bootstrap.js`, `flutter_service_worker.js` sem cache; assets com hash com cache longo (app web; documentar o mesmo princípio onde o script publicar assets estáticos).
- Preflight de permissão/pastas na VPS: aborta antes de qualquer alteração, com mensagem clara.
- Não alterar segredos nem chaves SSH.
- Manter compressão gzip já ativa.
- Documentar troca atómica, critério de reload e cabeçalhos de cache (AC-D1).

### 5.2 Fora de escopo

- Conteúdo do app Flutter (UI, textos, fluxos).
- CDN.
- Correlação com logs Apache e série do Monitoring (AC-D2): **dependência externa** — Jean (logs) e Monitoring (série de timeouts); fora da implementação desta fatia.
- Specs irmãs desta fila: `kan-142-criar-viagem-overlay-chips`, `kan-116-rotulos-botoes-icone`.
- Alterar o runner CI para correr na VPS.

## 6. Comportamento esperado

### 6.1 Preflight

1. O script verifica existência e permissão de escrita nas pastas necessárias (raiz de releases, destino do symlink, caminho do vhost, etc.).
2. Se falhar: imprime mensagem clara, exit ≠ 0, **sem** criar release, **sem** mexer em symlink, **sem** reescrever vhost, **sem** reload/rsync/pm2.

### 6.2 Publicação atómica (web e superfícies estáticas com o mesmo padrão)

1. Copia o artefacto para `<raiz>/releases/<timestamp-sha>` (novo diretório).
2. Prepara symlink novo apontando para essa release e troca atomicamente para `current` (`ln -sfn` + `mv -T`).
3. DocumentRoot do Apache aponta para `current` (nunca para a pasta em construção).
4. Não corre `rsync --delete` sobre o DocumentRoot vivo.
5. Remove releases antigas além das últimas N (N configurável no script; ver pergunta em aberto).
6. Release anterior permanece disponível até a política de retenção a remover (rollback manual possível).

### 6.3 Vhost e Apache

1. Gera o conteúdo do vhost num ficheiro temporário.
2. Compara com o ficheiro atual (`cmp`).
3. Se idêntico: **não** corre `apache2ctl configtest` nem `systemctl reload apache2` (ou equivalente: não há reload).
4. Se diferente: escreve o novo vhost, corre `apache2ctl configtest` e, só se OK, `systemctl reload apache2`.

Aplica-se a deploys de web (`deploy-web.sh`) e de backend (`deploy-teste.sh`) quando o vhost não mudou (AC-O3).

### 6.4 API (backend)

- Após publicação da API: `pm2 reload` (não `restart`).

### 6.5 Cache (app web)

- `index.html`, `flutter_bootstrap.js`, `flutter_service_worker.js`: sem cache (ex.: `no-cache` / `must-revalidate` ou equivalente documentado).
- Assets com hash no nome: cache longo.
- Gzip permanece ativo.

### 6.6 Segurança operacional

- Scripts e workflows **não** alteram segredos do environment GitHub nem chaves SSH.

## 7. Critérios de aceite

### Obrigatórios (AC-O)

- [ ] **AC-O1** — Dado carga contínua em https://web.mayahtrip.com em idle, durante a execução do pipeline `mayahtrip-app` (mesmo sem troca de artefato) e antes/durante/após um deploy com troca de ETag/Last-Modified, quando um loop de carregamentos (contexto anónimo, cache off, viewport 390×844) cobre toda a janela, então nenhum carregamento fica com `main.dart.js` incompleto ou sem resposta; os bytes recebidos coincidem com o Content-Length do artefato então publicado; o login renderiza (`flt-glass-pane` presente); não há tela branca por falha de transporte de JS ou de assets críticos (fonts); verificado por CSV do loop (horário, ETag, Last-Modified, status, bytes, veredito) + HAR com content, print e console de qualquer branco; ambiente: staging `web.mayahtrip.com`.

- [ ] **AC-O2** — Dado o ficheiro publicado, quando `curl -sI https://web.mayahtrip.com/main.dart.js`, então Content-Length coincide com o ficheiro do build e o ETag muda a cada deploy; verificado pela saída do curl; ambiente: staging `web.mayahtrip.com`.

- [ ] **AC-O3** — Dado um deploy de web (`deploy-web.sh`) ou de backend (`deploy-teste.sh`) em que o vhost Apache não mudou, quando o script corre na VPS, então o Apache não é recarregado; só há reload graceful quando o vhost efetivamente muda; verificado por diff/`cmp` do vhost no script + log do deploy sem «reload apache2» quando o ficheiro é idêntico, com reload apenas no caso de mudança; ambiente: staging (`web.mayahtrip.com` e `api-v2.mayahtrip.com`).

- [ ] **AC-O4** — Dado uma publicação da web, quando os ficheiros novos são copiados, então a publicação é atómica: pasta versionada (`releases/<id>`) + troca de symlink (`current`), mantendo a versão anterior disponível para rollback; o DocumentRoot vivo não é alvo de `rsync --delete`; verificado pelo conteúdo de `scripts/deploy-web.sh` e listagem de `/var/www` (ou equivalente) após um deploy, com a release anterior ainda presente; ambiente: staging `web.mayahtrip.com`.

- [ ] **AC-O5** — Dado um deploy de web e, em janela separada ou contínua, um deploy de backend, quando N≥50 loads contínuas (contexto anónimo, cache off, 390×844) cobrem cada um desses deploys, incluindo o instante do reload (se houver) e o rsync/publicação, então 0 brancos oficiais (`main.dart.js` completo, bytes = Content-Length) e o login renderiza; qualquer anomalia de asset crítico vai com HAR; verificado por CSV do loop + HAR com content, print e console de qualquer branco; ambiente: staging `web.mayahtrip.com`.

### Desejáveis (AC-D)

- [ ] **AC-D1** — Dado o deploy está documentado, quando é consultado, então descreve a troca atómica, o critério de reload do Apache e os cabeçalhos de cache (index sem cache; assets com cache longo); verificado por link/trecho do documento no repo / runbook.

- [ ] **AC-D2** — Dado os intervalos 18:20–18:45, 19:58–20:08 e 20:11–20:28 (Europe/Lisbon) de 2026-12-01, quando se consultam os logs Apache (error/access) de `web.mayahtrip.com` e a série de timeouts da VPS (Monitoring), então é possível correlacionar os brancos (sem TTFB / `ERR_CONNECTION_CLOSED` / `ERR_EMPTY_RESPONSE`) — inclusive os 6 da janela A — com reload, rsync, carga do servidor ou erros do worker; verificado por excerto de log anexado + série do Monitoring. **Dependência externa (Jean / Monitoring) — fora da implementação desta fatia.**

## 8. Premissas e decisões

| ID  | Tipo     | Descrição | Dono | Validação |
| --- | -------- | --------- | ---- | --------- |
| P-1 | premissa | Staging alvo é `web.mayahtrip.com` / `api-v2.mayahtrip.com` na VPS atual; runner CI permanece `ubuntu-latest`. | infra | workflows existentes |
| P-2 | premissa | Gzip já está ativo e deve ser preservado. | infra | `curl` com `Accept-Encoding: gzip` |
| D-1 | decisão | Reload do Apache só ocorre quando `cmp` mostra diferença no vhost. | Developer | log do deploy |
| D-2 | decisão | Publicação web usa `releases/<timestamp-sha>` + `current` com `ln -sfn` + `mv -T`; sem `rsync --delete` no vivo. | Developer | inspeção do script + FS |
| D-3 | decisão | API usa `pm2 reload`, não `restart`. | Developer | log do deploy |
| D-4 | decisão | AC-D2 (logs Apache + Monitoring) é dependência externa (Jean / Monitoring), não bloqueia a implementação dos AC-O. | produto/QA | issue KAN-133 |
| D-5 | decisão | O mesmo padrão atómico/condicional aplica-se a `mayahtrip-web` e `mayahtrip-panel` nos respetivos scripts de deploy. | Developer | pedido KAN-7 lote 1 |

## 9. Impactos

| Área                   | Impacto |
| ---------------------- | ------- |
| Arquitetura/contratos  | Layout de pastas na VPS (`releases` + `current`); DocumentRoot; workflows hml inalterados na essência (ainda SSH + script), mas scripts mudam |
| Dados                  | não se aplica (ficheiros estáticos / processo Node) |
| UI/UX e acessibilidade | Sem mudança de UI; arranque da web deixa de falhar por transporte incompleto |
| Segurança              | Sem alteração de segredos/chaves; preflight reduz deploy a meio |
| Observabilidade        | AC-D2 depende de logs Apache e Monitoring externos |

## 10. Plano de testes

- Widget/unitário: não se aplica (scripts de shell / ops).
- Integração: dry-run / deploy em hml com vhost idêntico (sem reload) e com vhost alterado (com reload); listagem de `releases/` e de `current`.
- Manual no frame 390×844: loop de loads (AC-O1, AC-O5) em idle e durante deploy web+backend; CSV + HAR.
- Casos de borda: preflight sem permissão; falha de `configtest` (não reload); retenção N; rollback apontando `current` para release anterior.

## 11. Riscos e rollback

| Risco | Probabilidade | Impacto | Mitigação |
| ----- | ------------- | ------- | --------- |
| Symlink mal trocado deixa DocumentRoot partido | baixa | alto | `ln -sfn` + `mv -T`; preflight; manter N releases |
| Vhost muda sem `configtest` OK | baixa | alto | só reload após `configtest` |
| Brancos da janela A persistem sem causa nos scripts | média | alto | AC-D2 com Jean/Monitoring; AC-O1/O5 medem o resultado |
| Aplicar padrão em 4 repos de forma inconsistente | média | médio | checklist por repo no PR de implementação |

- Rollback: apontar `current` para a release anterior ainda retida; restaurar vhost anterior se necessário.
- Critério para abortar: preflight falhou; `configtest` falhou; deploy deixaria o DocumentRoot sem `current` válido.

## 12. Perguntas em aberto

| Pergunta | Bloqueante? | Dono | Prazo |
| -------- | ----------- | ---- | ----- |
| Qual o valor de N (quantas releases manter) por superfície (app, web, panel)? | não | infra / Developer | antes da implementação |
| Qual o caminho exato de `<raiz>` por superfície (`/var/www/web`, equivalentes de painel.mayahtrip.com e admin-painel.mayahtrip.com)? | não | infra | antes da implementação |
| Os cabeçalhos de cache longos para assets com hash já existem no vhost ou precisam ser adicionados nesta fatia? | não | Developer | na implementação |
| `mayahtrip-web` e `mayahtrip-panel` usam Apache+symlink na mesma VPS ou outro layout — o script atual já tem vhost a comparar? | não | infra | antes da implementação |
| Política de rollback: só manual (reapontar symlink) ou comando/script dedicado? | não | Developer | documentação AC-D1 |

## 13. Resultado

Deploy de web/backend/web/panel em hml publica de forma atómica (releases + `current`), só recarrega o Apache quando o vhost muda, usa `pm2 reload` na API, documenta cache, e os AC-O1–O5 passam em `web.mayahtrip.com` sem tela branca por JS/assets incompletos.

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
