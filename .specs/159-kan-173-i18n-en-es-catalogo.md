# [QA][app-v2] i18n en/es: barra, Carteira, viagem, Perfil, Configurações + idioma do catálogo (KAN-173)

- Slug: `kan-173-i18n-en-es-catalogo`
- Status: `rascunho`
- Data: 2026-12-03
- Última atualização: 2026-12-05
- Responsável: Developer MayahTrip
- Repositório: `mayahtrip-app`
- Docs relacionados: `.docs/BUSINESS/35-idioma-e-moeda.md`, `.docs/BUSINESS/15-carteira-de-viagens.md`, `.docs/BUSINESS/16-viagem-capa-e-abas.md`, `.docs/BUSINESS/28-perfil.md`, `.docs/BUSINESS/27-maya.md`, `.docs/DESIGN_SYSTEM.md`, `.docs/QA.md` §3 App (textos em pt-BR/en/es)
- Specs relacionadas: `kan-149-i18n-residual-inicio-assistente` (`145-…` — Início/sheet/wizard **fora**); `kan-145-strings-hardcoded-gen-l10n` (`131-…`); `idioma-moeda` (`040-…`); irmãs deste lote: `kan-176-patch-trips-destinations`, `kan-178-credenciais-dom-pos-login`, `kan-182-maya-aviso-erro-409`, `kan-185-places-reviews-multipart`, `kan-158-display-name-generico`, `kan-160-capas-places-placeholder`, `kan-169-home-arranque-pedidos`, `kan-171-contraste-roxo-tema-escuro`, `kan-175-compartilhar-ui-convidado`
- ADRs relacionados: nenhum
- Issue: [KAN-173](https://mayahtripdev.atlassian.net/browse/KAN-173) · lote 03/12 · residual pós KAN-149
- Dependência: KAN-149 cobriu Início / sheet / wizard — **não** refazer; confirmar balão Maya

## 1. Contexto

**Problema:** com UI em **en** / **es**, a barra inferior, Carteira, tela da viagem (todas as abas), Perfil e Configurações ainda expõem literais em português (lista na issue). As chamadas de **catálogo** vão com `idioma=pt-BR`, daí nomes como «NOVA YORK» com UI em inglês.

**Quem sente:** utilizadores en/es; QA i18n.

**Fatos:**

1. Superfícies desta fatia: barra inferior, Carteira, viagem (todas as abas), Perfil, Configurações.
2. Passar o idioma da interface às chamadas de catálogo (`idioma=en` / `es` / `pt-BR`).
3. Español com **tú**.
4. 4 ARB (`pt`, `pt_BR`, `en`, `es`) via `gen_l10n`, incluindo plurais.
5. Balão «Dúvidas? Maya» já corrigido no retrabalho KAN-149 (`mayaBalaoTexto`) — **não** refazer; só **confirmar** na spec se ainda falta algum literal.
6. Fora: Início, sheet e wizard (KAN-149).

## 2. Necessidade de negócio

Fechar i18n nas superfícies diárias restantes e alinhar nomes de catálogo ao idioma da UI.

## 3. Objetivo e resultado observável

1. en — Home/barra, Carteira, viagem e Perfil sem os literais pt listados na issue.
2. es — o mesmo, com tratamento **tú**.
3. Em en, chamadas de catálogo usam `idioma=en` e os nomes vêm em inglês.
4. Confirmar balão Maya (`mayaBalaoTexto`); inventariar só leftovers reais nessa área.

## 4. Usuários e permissões

| Persona/papel | O que pode fazer | Restrições |
| ------------- | ---------------- | ---------- |
| Conta com UI en/es | Navegar barras, Carteira, viagem, Perfil, Configurações | Locales ARB do projecto |
| QA | `?lang=en` / `?lang=es` + network catálogo | staging 390×844 |

## 5. Escopo

### 5.1 Dentro do escopo

- Migrar literais pt das superfícies listadas (e os da issue) para ARB **pt / pt_BR / en / es**, com plurais onde existirem contagens.
- Español com **tú**.
- Propagar locale da UI para query/header `idioma=` nas chamadas de **catálogo** (places e correlatos usados nessas telas).
- Confirmar chave `mayaBalaoTexto` do balão; se ainda houver literal solto no balão, corrigir **só** esse leftover (sem reabrir KAN-149).
- Testes i18n (widget/harness) nas superfícies desta fatia.

### 5.2 Fora de escopo

- Início, sheet «O que vamos fazer?», assistente/wizard — **KAN-149**.
- Refazer o balão Maya se `mayaBalaoTexto` já estiver correcto.
- Traduzir conteúdo gerado por utilizadores / Maya IA.
- Specs irmãs.
- Backend de geografia (só o parâmetro enviado pelo app).

## 6. Comportamento esperado

1. `?lang=en`: barra, Carteira, todas as abas da viagem, Perfil e Configurações sem os literais pt da issue.
2. `?lang=es`: o mesmo; copy em **tú**.
3. Com UI en, requests de catálogo incluem `idioma=en` (não `pt-BR`); nomes de lugares/cidades do catálogo reflectem inglês quando a API os tiver.
4. Plurais correctos nos quatro ARB para strings com quantidade nestas telas.
5. Balão Maya: se a chave `mayaBalaoTexto` já cobre «Dúvidas? Maya», marcar como confirmado; só corrigir se inspeção achar literal pt residual.

## 7. Critérios de aceite

### Obrigatórios (AC-O)

- [ ] **AC-O1** — Dado UI **en**, quando se percorrem Home/barra, Carteira, viagem (todas as abas) e Perfil, então não aparecem os literais **pt** listados na issue KAN-173; verificado por inspeção UI + checklist da issue; ambiente: staging, 390×844.

- [ ] **AC-O2** — Dado UI **es**, quando se percorrem as mesmas superfícies, então o mesmo critério de AC-O1 se aplica e a copy usa **tú**; verificado por inspeção; ambiente: staging.

- [ ] **AC-O3** — Dado UI **en**, quando o app faz chamadas de catálogo, então usa `idioma=en` e os nomes devolvidos/exibidos vêm em inglês (ex. sem «NOVA YORK» forçado por `pt-BR`); verificado por network + UI; ambiente: staging.

### Desejáveis (AC-D)

- não se aplica — o pedido não define AC-D para esta issue.

## 8. Premissas e decisões

| ID  | Tipo     | Descrição | Dono | Validação |
| --- | -------- | --------- | ---- | --------- |
| D-1 | decisão  | Superfícies: barra, Carteira, viagem (todas abas), Perfil, Configurações. | Pedido KAN-173 | AC-O1 / O2 |
| D-2 | decisão  | 4 ARB via gen_l10n; es com tú; plurais. | Pedido KAN-173 | ARB + testes |
| D-3 | decisão  | Catálogo recebe o idioma da UI. | Pedido KAN-173 | AC-O3 |
| D-4 | decisão  | Não refazer KAN-149; confirmar `mayaBalaoTexto`. | Pedido KAN-173 | inspeção |
| P-1 | premissa | A lista exacta de literais pt está no corpo da issue KAN-173; o PR de implementação anexa o inventário ficheiro→chave. | QA / Developer | AC-O1 |
| P-2 | premissa | «Home/barra» no AC-O1 refere-se à barra inferior visível na shell da Home (rótulos), não ao conteúdo do Início já coberto por KAN-149. | Pedido | escopo |

## 9. Impactos

| Área                   | Impacto |
| ---------------------- | ------- |
| Arquitetura/contratos  | Query `idioma=` nas APIs de catálogo |
| Dados                  | Nenhum em escrita |
| UI/UX e acessibilidade | Copy en/es completa nestas telas |
| Segurança              | Nenhum |
| Observabilidade        | Nenhum |

## 10. Plano de testes

- Widget i18n: pump das superfícies em en/es; assert ausência dos literais pt da issue.
- Network: locale en → `idioma=en` no catálogo.
- Manual: checklist issue em en e es; confirmar balão Maya.
- Casos de borda: plurais 0/1/n; Configurações → mudar idioma em runtime.

## 11. Riscos e rollback

| Risco | Probabilidade | Impacto | Mitigação |
| ----- | ------------- | ------- | --------- |
| Issue lista incompleta de literais | média | média | Inventário por grep nas pastas das features |
| Catálogo sem tradução en para alguns nomes | média | baixa | AC-O3 exige parâmetro correcto; nomes em falta = pergunta API |

- Rollback: reverter ARB/código app.
- Critério para abortar: nenhum para i18n UI; se API ignorar `idioma=`, documentar e manter envio correcto no app.

## 12. Perguntas em aberto

| Pergunta | Bloqueante? | Dono | Prazo |
| -------- | ----------- | ---- | ----- |
| Lista completa e actualizada dos literais pt da issue (anexar no PR)? | não | QA | checklist AC-O1 |
| Ainda há literal pt no balão Maya além de `mayaBalaoTexto`? | não | Developer | confirmação no PR |

## 13. Resultado

Barra, Carteira, viagem, Perfil e Configurações passam por gen_l10n en/es (tú); catálogo usa o idioma da UI; balão Maya confirmado sem refazer KAN-149.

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

## Retrabalho 05/12/2026 (QA flow stage, 03/12 21:05 — AC-O1/AC-O2 parcial e AC-O3)

- **Achados do QA:** (1) cartão de viagem com 2 cidades mostra «Lisbon e Porto» em en/es; (2) com a UI em en/es, GET `/v1/trips`, `/v1/me/visits` e `/v1/catalog/places/{id}` saíam com `idioma=pt-BR`.
- **Causas:** `Viagem.tituloCurto` juntava destinos com « e » fixo; a 1ª carga da Home rodava antes de ligar o idioma da UI (corrigido na KAN-156); o `PerfilViewModel` criava o `OndeJaEstiveViewModel` sem idioma (padrão pt-BR) para `/me/visits`.
- **Correção (app):** `Viagem.tituloCurtoCom(junta)` com `AppLocalizations.novaViagemJuntaE` (« e » / « and » / « y », chave já existente) no cartão, capa, Carteira e Compartilhar; `PerfilViewModel(idioma:)` repassado ao `OndeJaEstiveViewModel`, com a Home passando o locale da UI. A ordem da 1ª carga vem da KAN-156.
- **Teste:** `test/ui/features/carteira/kan_173_conector_idioma_test.dart`.
- **Branch / PR:** `fix/kan-173-conector-idioma-ui` → `stage` (mayahtrip-app).
- **Como testar:** AC-O1 `?lang=en` → barra, Carteira, viagem, Perfil e balão da Maya em en; cartão de 2 cidades «Lisbon and Porto». AC-O2 `?lang=es` → idem em es, «… y …». AC-O3 com a UI em en/es → GET /trips, /me/visits e /catalog/places/{id} com idioma=en/es.

## Retrabalho 05/12 (feed Em alta e resíduos)

O QA reprovou de novo o AC-O3 e apontou resíduos de pt: em `?lang=en`, a Home chamava `GET /v1/feed?aba=em-alta` sem `idioma`, e os cartões mostravam «LISBOA · 1 LIKE». No perfil e nas publicações, «Viajante curioso» e «Salvo por 0» continuavam em português. O título do dia «Dia livre» também aparecia na aba Roteiro («Dia livre 0 stops»).

Correção:
- `GET /v1/feed` passa a enviar `idioma=` com o locale da UI (Home «Em alta» e o feed do Explorar).
- «Viajante curioso» e «Salvo por N» saíram dos literais e foram para l10n (en: «Curious traveler» / «Saved by N»; es: «Viajero curioso» / «Guardado por N»).

«Dia livre» no título do dia da aba Roteiro **não foi alterado**: está na tela de roteiro em que o Dev1 trabalha (KAN-170 / KAN-194). O texto «Free day for now» (`roteiroDiaLivre`) já estava traduzido.

Testes: `kan_159_em_alta_feed_test.dart` (idioma=en no feed) e `kan_173_residuos_i18n_test.dart`.
PR app #55 (squash 66331cb).

## Retrabalho 05/12 (2) — AC-O1 textos ainda em pt (QA 10532)
- **Achado do QA:** com a UI em en continuavam em pt, no Perfil, «Publicações em breve», «Plano PRO» e «Seu plano PRO está ativo»; no Itinerary, o título do dia «Dia 1» (e «Dia livre»); no Explorar, os nomes acessíveis dos botões do post («Curtir, 0», «Comentários, 0», «Salvar», «Seguir», «Enviar», «Roteiro»). Menores: nota das paradas «4,4»/«0,0» em en e `GET /me/visits?idioma=pt-BR` no arranque com a UI em en.
- **Causa:** textos fixos em pt nas views (e «Dia N»/«Dia livre» guardados em pt no modelo/API), fora das chaves de l10n.
- **Correção (app):** varredura de Perfil, sheet de capa, Explorar e Roteiro (lista); cerca de 65 chaves novas nos 4 ARB (pt, pt_BR, en, es). No Roteiro só troca texto por chave: `textos_dia.dart` mostra «Dia N»/«Dia livre» no idioma da UI sem mexer nos dados ou na lógica. A nota das paradas e a do cartão do lugar usam o locale. O primeiro `GET /me/visits` espera um microtask, para sair com o idioma da UI.
- **Só na stage:** os rótulos «Curtir, N» e «Comentários, N» (KAN-186) não existem na main; ficaram num commit extra da `-stage` (chaves `explorarCurtirRotulo` e `explorarComentariosRotulo`).
- **Testes:** `test/ui/features/inicio/kan_173_telas_en_test.dart` (Perfil en/es, Roteiro en, Explorar en/es). Suíte completa verde. `explorar_view_test.dart` agora fixa o locale pt-BR.
- **Fora de escopo:** «Dia N» nas folhas de inserir no roteiro, detalhe da parada e adicionar parada.

## Retrabalho 05/12 (3) — AC-O1 resíduos de texto e formato (QA 10572)
- **Achado do QA:** (a) com a UI em en e es, o cartão do lugar do post no Explorar mostrava «Comunidade» (pt) em lugares sem categoria de catálogo (`lugares_repository_api.dart`, `categoria: 'Comunidade'` fixo); (b) a distância entre paradas do Itinerary em en saía «4 min · 1,1 km» (vírgula); (c) observação: ao abrir o Perfil, `GET /feed?aba=para-voce` saía sem `idioma`.
- **Causa:** (a) string de UI dentro do repositório; (b) `formatarDistanciaKm` trocava o ponto por vírgula à mão, sem locale; (c) `PublicacoesRepositoryApi` chamava `feed()` sem idioma.
- **Correção (app):**
  - (a) o repositório deixa `categoria` vazia e marca `Lugar.source = kFonteFeedComunidade`; o cartão do Explorar (`ResumoLugarCard`), a página do lugar e a folha de escolher lugar mostram `lugarCategoriaComunidade` (l10n: «Comunidade» / «Community» / «Comunidad») via `Lugar.categoriaExibida`. Categoria do post ou do catálogo continua tendo prioridade.
  - (b) `formatarDistanciaKm` / `formatarDistanciaComEspaco` / `formatarTrechoCarro` recebem `locale` e usam `NumberFormat('0.0', locale)`; o conector do Roteiro (lista) passa o locale da UI: en «1.1 km», es/pt «1,1 km».
  - (c) `PublicacoesRepositoryApi` aceita `idioma` e `inicio_view.dart` passa o idioma da UI (mesmo padrão do `/me/visits`).
- **Testes (en e es, vermelhos antes):** `test/ui/features/inicio/kan_173_retrabalho3_test.dart` (11): repositório sem texto de UI, rótulo l10n, cartão do Explorar em en/es, distância em en/es/pt e no conector do Roteiro, `idioma=en|es|pt-BR` no feed do Perfil. Suíte completa verde (1107 na stage, 1013 na main).
- **Branch para a stage:** `fix/kan-173-retrabalho3-stage` → mayahtrip-app PR #73 (squash 469b571).
- **Branch para a main:** `fix/kan-173-conector-idioma-ui-main-v3` (commit d91b506 acrescentado ao PR #71, sem merge).
- **Fora de escopo / observado:** em es, a linha «N consejos · ★ nota · Ver más» do cartão da parada estoura 18 px a 390 px de largura (problema de layout anterior, não tocado); «Lisbon» em es é dado (tradução só em en no banco local); o texto das paradas gerado pela IA não é texto de UI.
