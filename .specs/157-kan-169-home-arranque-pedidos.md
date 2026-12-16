# [Bug][app-v2] Home autenticada: menos pedidos duplicados no arranque (KAN-169)

- Slug: `kan-169-home-arranque-pedidos`
- Status: `rascunho`
- Data: 2026-12-03
- Última atualização: 2026-12-05
- Responsável: Developer MayahTrip
- Repositório: `mayahtrip-app`
- Docs relacionados: `.docs/BUSINESS/05-inicio.md`, `.docs/BUSINESS/28-perfil.md`, `.docs/QA.md` §3 App, `.docs/ARCHITECTURE.md`
- Specs relacionadas: `inicio` (`007-…`); comentário 10217 menciona KAN-162 (capa padrão perfil) — **não** implementar 162 neste lote; irmãs: `kan-176-patch-trips-destinations`, `kan-178-credenciais-dom-pos-login`, `kan-182-maya-aviso-erro-409`, `kan-185-places-reviews-multipart`, `kan-158-display-name-generico`, `kan-160-capas-places-placeholder`, `kan-171-contraste-roxo-tema-escuro`, `kan-173-i18n-en-es-catalogo`, `kan-175-compartilhar-ui-convidado`
- ADRs relacionados: nenhum
- Issue: [KAN-169](https://mayahtripdev.atlassian.net/browse/KAN-169) · lote 03/12 · comentário 10217
- Dependência: nenhuma

## 1. Contexto

**Problema:** no arranque autenticado da Home, o app faz **23** pedidos à api-v2, com repetição: `/me/profile` ×4, `/me/preferences` ×3, `/feed?aba=para-voce` ×2, `/me/profile/cover` ×3 (um **401** e dois **404**).

**Quem sente:** utilizador na abertura da Home; rede móvel; QA de performance.

**Fatos:**

1. Rotas em escopo no arranque: as listadas acima.
2. Fora: latência do servidor (KAN-136/137).
3. Comentário 10217: KAN-162 (capa padrão do perfil) poderia eliminar covers — **não** implementar 162 se não estiver no lote; resolver AC-O2 **no app** (não pedir cover quando não houver, ou tratar 401/404 sem repetir).

## 2. Necessidade de negócio

Pedidos duplicados atrasam o primeiro paint do feed e gastam bateria/dados sem valor.

## 3. Objetivo e resultado observável

1. Após login, Home carregada → no máximo **1** GET de cada: `/me/profile`, `/me/preferences`, `/feed?aba=para-voce`.
2. **0** respostas 401 ou 404 de `/me/profile/cover`.
3. Total de pedidos à api-v2 no arranque da Home ≤ **14**.
4. (Desejável) Tempo até o carrossel/feed cair pelo menos **20%** vs baseline (3 execuções).

## 4. Usuários e permissões

| Persona/papel | O que pode fazer | Restrições |
| ------------- | ---------------- | ---------- |
| Conta autenticada | Abrir Home pós-login | Medição em staging |
| QA | Contar requests na network | DevTools / proxy |

## 5. Escopo

### 5.1 Dentro do escopo

- **App:** deduplicar / centralizar fetches de profile, preferences e feed `para-voce` no arranque autenticado da Home.
- AC-O2 no app: não pedir `/me/profile/cover` quando não há capa, **ou** tratar 401/404 sem repetir a chamada (cache negativo / flag).
- Contar o total de pedidos api-v2 até Home «carregada» (critério: feed/carrossel visível ou loading principal terminado — documentar no PR o marco usado).
- Medição AC-D1 com 3 corridas baseline vs depois.

### 5.2 Fora de escopo

- Latência/otimização de servidor — KAN-136 / KAN-137.
- Implementar **KAN-162** (capa padrão do perfil) neste lote.
- Specs irmãs.
- Outras rotas fora do arranque da Home.

## 6. Comportamento esperado

1. Login → Home: no máximo 1× cada GET `/me/profile`, `/me/preferences`, `/feed?aba=para-voce`.
2. Zero 401/404 de `/me/profile/cover` no arranque (não chamar, ou não repetir após falha conhecida).
3. Soma de requests à api-v2 nesse arranque ≤ 14.
4. Tempo até conteúdo do carrossel/feed: ≥ 20% mais rápido que baseline (média de 3 execuções), se AC-D for medido.

## 7. Critérios de aceite

### Obrigatórios (AC-O)

- [ ] **AC-O1** — Dado login bem-sucedido e Home carregada, quando se inspeciona a network, então há no máximo **1** GET de cada: `/me/profile`, `/me/preferences`, `/feed?aba=para-voce`; verificado por DevTools/HAR; ambiente: staging.

- [ ] **AC-O2** — Dado o mesmo arranque, quando se inspeciona `/me/profile/cover`, então há **0** respostas **401** ou **404**; verificado por network; ambiente: staging.

- [ ] **AC-O3** — Dado o mesmo arranque, quando se contam todos os pedidos à api-v2, então o total é **≤ 14**; verificado por network; ambiente: staging.

### Desejáveis (AC-D)

- [ ] **AC-D1** — Dado baseline de 3 execuções pré-fix, quando se mede 3 execuções pós-fix, então o tempo até o carrossel/feed é pelo menos **20%** menor (média); verificado por cronómetro/performance marks; ambiente: staging.

## 8. Premissas e decisões

| ID  | Tipo     | Descrição | Dono | Validação |
| --- | -------- | --------- | ---- | --------- |
| D-1 | decisão  | Deduplicar profile/preferences/feed no arranque. | Pedido KAN-169 | AC-O1 |
| D-2 | decisão  | AC-O2 resolvido no app sem implementar KAN-162. | Pedido + comentário 10217 | AC-O2 |
| D-3 | decisão  | Teto ≤ 14 pedidos api-v2 no arranque. | Pedido KAN-169 | AC-O3 |
| P-1 | premissa | «Home carregada» = primeiro estado estável com feed/carrossel (ou empty) após o loading inicial; o PR fixa o marco. | Developer | medições |
| P-2 | premissa | Baseline AC-D1 capturada no mesmo ambiente/dispositivo que o pós-fix. | QA | AC-D1 |

## 9. Impactos

| Área                   | Impacto |
| ---------------------- | ------- |
| Arquitetura/contratos  | Providers/repositórios de sessão e Home |
| Dados                  | Menos leituras; cache cliente |
| UI/UX e acessibilidade | Home mais rápida |
| Segurança              | Evitar 401 ruidosos de cover |
| Observabilidade        | Contagem de requests no arranque |

## 10. Plano de testes

- Manual/HAR: login → Home; contar GETs listados; total ≤ 14; zero 401/404 cover.
- Widget/integração: mock client que falha se profile for pedido >1× no bootstrap.
- Performance: 3× antes / 3× depois (AC-D1).
- Casos de borda: utilizador sem capa; refresh da Home; cold start vs warm.

## 11. Riscos e rollback

| Risco | Probabilidade | Impacto | Mitigação |
| ----- | ------------- | ------- | --------- |
| Deduplicação esconder update de perfil | média | média | Invalidação explícita após editar perfil |
| Outros GETs necessários empurrarem >14 | média | média | Inventariar lista no PR; cortar só duplicados |

- Rollback: reverter app.
- Critério para abortar: total ≤14 impossível sem remover feature necessária — documentar inventário e negociar teto (não inventar corte de feature).

## 12. Perguntas em aberto

| Pergunta | Bloqueante? | Dono | Prazo |
| -------- | ----------- | ---- | ----- |
| Lista exacta dos ≤14 pedidos aceites no arranque (além dos três deduplicados)? | não | Developer | inventário no PR |
| Marco de tempo exacto para AC-D1 (first contentful feed card)? | não | QA | alinhar medição |

## 13. Resultado

Arranque autenticado da Home com no máximo 1× profile/preferences/feed para-voce, sem 401/404 de cover, ≤14 pedidos api-v2, e meta de −20% no tempo até o feed.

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

## Retrabalho 05/12/2026 (QA flow stage, 03/12 20:56 — AC-O2)

- **Achado do QA:** AC-O1 e AC-O3 passam; AC-O2 falha: conta "sem capa" faz GET `/v1/me/profile/cover?t=…` → 404 no arranque.
- **Causa:** o cadastro sorteia uma capa padrão (`chaveCapaPadraoAleatoria`), então `GET /me/profile` devolve `temCapa: true` + `capaPadraoId`. O app tratava qualquer `temCapa` como capa enviada e pedia o ficheiro à API (404 quando o default não está no storage do ambiente).
- **Correção (app):** `PerfilCompletoApi.capaPadraoId`; ids conhecidos (roma_coliseu, rio_cristo_redentor, london_big_ben, new_york_statue_of_liberty, sydney_opera_house) usam `assets/photos/login_carousel/<id>.jpg` do bundle, sem rede. Escolher capa padrão idem. Capa enviada e id desconhecido continuam na API.
- **Teste:** `test/data/repositories/kan_169_capa_padrao_asset_test.dart`.
- **Branch / PR:** `fix/kan-169-capa-padrao-asset` → `stage` (mayahtrip-app PR #30).
- **Como testar AC-O2:** login com conta recém-criada (capa padrão), Home e Perfil por 8 s → 0 pedidos a `/me/profile/cover`; a capa do Perfil mostra a foto padrão. AC-O3: deve ficar ≤ 13 pedidos (um a menos que antes).
