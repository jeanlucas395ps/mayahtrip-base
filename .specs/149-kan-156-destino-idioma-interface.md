# [Bug][api-v2] Nome do destino da viagem no idioma da interface (KAN-156)

- Slug: `kan-156-destino-idioma-interface`
- Status: `rascunho`
- Data: 2026-12-02
- Última atualização: 2026-12-05
- Responsável: Developer MayahTrip
- Repositório: `mayahtrip-backend` (app só se precisar enviar o idioma)
- Docs relacionados: `.docs/BUSINESS/35-idioma-e-moeda.md`, `.docs/BUSINESS/14-nova-viagem.md`, `.docs/BUSINESS/05-inicio.md`, `.docs/BUSINESS/15-carteira-de-viagens.md`, `.docs/BUSINESS/16-viagem-capa-e-abas.md`, `.docs/QA.md`
- Specs relacionadas: `kan-130-nova-york-cidades-populares` (`122-…`); busca cidades / geografia; irmãs deste lote: `kan-155-moeda-viagem-alinhada`, `kan-159-em-alta-home-feed`, `kan-152-posts-placeid-uuid-v5`, `kan-157-convidado-vaga-adulto`
- ADRs relacionados: nenhum
- Issue: [KAN-156](https://mayahtripdev.atlassian.net/browse/KAN-156) · lote [KAN-151](https://mayahtripdev.atlassian.net/browse/KAN-151) · geografia [KAN-130](https://mayahtripdev.atlassian.net/browse/KAN-130)
- Dependência: resolução de nome por idioma em geografia (`GET /v1/geography/cities?idioma=`) já devolve «Lisboa» em pt-BR (KAN-130)

## 1. Contexto

**Problema:** com a interface em **pt-BR**, o utilizador escolhe «Lisboa» no wizard, mas `GET /v1/trips/:id` devolve `destinations[0].cityName` / `name` = **«Lisbon»**. Home, Carteira e cabeçalho da viagem mostram o nome em inglês.

**Quem sente:** utilizador pt-BR (e es); QA a validar i18n de destinos.

**Fatos:**

1. `GET /v1/geography/cities?idioma=pt-BR` já devolve «Lisboa» (KAN-130).
2. O DTO de viagem não reutiliza (ou não aplica) a mesma resolução de nome por idioma.
3. Idiomas da interface: `pt-BR`, `en`, `es` (`BUSINESS/35` / `AGENTS.md`).
4. Fora de escopo: tradução de nomes de lugares do catálogo.

## 2. Necessidade de negócio

O destino tem de aparecer no mesmo idioma em que a pessoa escolheu a cidade. Ver «Lisbon» depois de escolher «Lisboa» parece bug de produto e quebra a confiança no i18n.

## 3. Objetivo e resultado observável

1. `GET /v1/trips/:id` (e respostas de viagem usadas por Home / Carteira / cabeçalho) devolvem o nome da cidade no idioma pedido.
2. pt-BR → «Lisboa»; en → «Lisbon»; es → «Lisboa».
3. Documentar se o app deve enviar `?idioma=` ou um header; o app só muda se for necessário para enviar o idioma.

## 4. Usuários e permissões

| Persona/papel | O que pode fazer | Restrições |
| ------------- | ---------------- | ---------- |
| Dono / participante da viagem | Ver nome do destino no idioma da UI | Acesso à viagem |
| QA | Criar/abrir viagem Lisboa com locale pt-BR / en / es | api-v2 + app staging |

## 5. Escopo

### 5.1 Dentro do escopo

- **Backend:** reutilizar a resolução de nome por idioma da geografia nos DTOs de viagem (`cityName` / `name` / campos equivalentes em `destinations`).
- Aplicar o idioma em `GET /v1/trips/:id` e nos endpoints de listagem/cartão de viagem que a Home e a Carteira já consomem (mesmo critério de nome).
- Documentar o contrato: query `?idioma=` e/ou header (ex. `Accept-Language` / header interno já usado pela geografia) — escolher o alinhado ao módulo geography e registar na spec de implementação / README do endpoint.
- **App:** apenas se for preciso passar o idioma na chamada (sem redesign).

### 5.2 Fora de escopo

- Tradução de nomes de **lugares** do catálogo (POIs).
- Alterar a busca de cidades (já correcta via KAN-130).
- Specs irmãs: `kan-155-moeda-viagem-alinhada`, `kan-159-em-alta-home-feed`, `kan-152-posts-placeid-uuid-v5`, `kan-157-convidado-vaga-adulto`.
- Persistência de um único nome «canónico» sem resolução (se hoje grava inglês, a resolução na leitura é aceitável).

## 6. Comportamento esperado

1. Interface / pedido com idioma **pt-BR**, viagem cujo destino é Lisboa → `destinations[0].cityName` (ou `name`) = **«Lisboa»**; Home, Carteira e cabeçalho da viagem mostram «Lisboa».
2. Idioma **en** → **«Lisbon»**.
3. Idioma **es** → **«Lisboa»** (forma espanhola já usada pela geografia para Lisboa).
4. A resolução usa a mesma fonte/regras que `GET /v1/geography/cities` (não inventar tabela paralela nesta fatia).
5. Se o app ainda não envia idioma no GET de trips, passa a enviar o parâmetro/header documentado.

## 7. Critérios de aceite

### Obrigatórios (AC-O)

- [ ] **AC-O1** — Dado interface **pt-BR** e viagem com destino Lisboa, quando se faz `GET /v1/trips/:id` (e se abre Home, Carteira e cabeçalho da viagem), então o nome mostrado/devolvido é **«Lisboa»**; verificado por curl/payload + inspeção UI; ambiente: HML/staging, 390×844.

- [ ] **AC-O2** — Dado o mesmo destino, quando o idioma do pedido é **en**, então o nome é **«Lisbon»**; quando é **es**, então é **«Lisboa»**; verificado por curl/payload (e UI se o app enviar o idioma); ambiente: api-v2 HML/CI.

### Desejáveis (AC-D)

- não se aplica — o pedido não define AC-D para esta issue.

## 8. Premissas e decisões

| ID  | Tipo     | Descrição | Dono | Validação |
| --- | -------- | --------- | ---- | --------- |
| D-1 | decisão  | Reusar a resolução de nome por idioma da geografia nos DTOs de viagem. | Pedido KAN-156 | AC-O1/O2 |
| D-2 | decisão  | Documentar `?idioma=` **ou** header — alinhar ao contrato geography existente. | Pedido KAN-156 | secção 6; PR backend |
| P-1 | premissa | «Lisboa» em es é o nome já devolvido pela geografia para Lisboa; não inventar variante. | Developer | geography cities |
| P-2 | premissa | O app só muda se precisar enviar o idioma; copy/layout das telas não é alvo. | Pedido KAN-156 | diff app mínimo |

## 9. Impactos

| Área                   | Impacto |
| ---------------------- | ------- |
| Arquitetura/contratos  | DTOs de trip passam a resolver nome com idioma; query/header documentado |
| Dados                  | Sem migração obrigatória se a resolução for na leitura |
| UI/UX e acessibilidade | Nomes correctos em Home, Carteira, cabeçalho |
| Segurança              | não se aplica |
| Observabilidade        | não se aplica |

## 10. Plano de testes

- Unitário: mapper/DTO de trip com idioma pt-BR / en / es para cityId de Lisboa.
- E2e/HTTP: `GET /v1/trips/:id?idioma=pt-BR` (ou header) → Lisboa; en → Lisbon; es → Lisboa.
- Manual: criar viagem escolhendo Lisboa em pt-BR; conferir Home, Carteira, cabeçalho.
- Casos de borda: idioma omitido → default documentado (pt-BR ou locale do utilizador, alinhado à geografia).

## 11. Riscos e rollback

| Risco | Probabilidade | Impacto | Mitigação |
| ----- | ------------- | ------- | --------- |
| Nome gravado em inglês na criação e listagens sem idioma | média | média | Resolver na leitura; garantir listagens usadas pela Home passam idioma |
| Divergência header vs query | baixa | média | Um contrato só, igual à geography |

- Rollback: reverter commits backend (e app se houver).
- Critério para abortar: geography sem nome localizado para a cidade de teste — usar Lisboa, já coberta pela KAN-130.

## 12. Perguntas em aberto

| Pergunta | Bloqueante? | Dono | Prazo |
| -------- | ----------- | ---- | ----- |
| Default exacto quando o cliente omite idioma no GET trips? | não | Developer | alinhar ao geography |
| Nome multi-cidade da viagem («Lisboa e Porto») resolve cada segmento? | não | Developer | mesmo resolver por destination |

## 13. Resultado

`GET /trips/:id` e as telas Home, Carteira e cabeçalho mostram o destino no idioma da interface (Lisboa / Lisbon / Lisboa), reutilizando a geografia.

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

## Retrabalho 05/12/2026 (QA flow stage, 05/12 13:00 — AC-O2)

- **Achado do QA:** API ok (pt-BR «Lisboa», en «Lisbon», es «Lisboa»). Em en, a Home mostrava «Lisboa»: a 1ª GET `/v1/trips` saía com `idioma=pt-BR` e alimentava «Sua próxima viagem»; só depois vinha `idioma=en`.
- **Causa:** `InicioView.initState` disparava `InicioViewModel.atualizar()` antes de `didChangeDependencies` ligar o idioma da UI (`definirIdioma`) ao `ViagensRepositoryApi`, cujo padrão é `pt-BR`.
- **Correção (app):** a 1ª carga sai em `didChangeDependencies`, logo depois de `definirIdioma` (com guarda para rodar uma vez). `viagens_*` não foi tocado (lock do Dev1).
- **Teste:** `test/ui/features/inicio/kan_156_idioma_primeira_carga_test.dart` (en/es: nenhuma GET /trips com pt-BR).
- **Branch / PR:** `fix/kan-156-idioma-ui-primeira-carga` → `stage` (mayahtrip-app).
- **Como testar:** com a tradução pt-BR/es de Lisboa no DB local: AC-O1 pt-BR → «Lisboa» em Home, Carteira e viagem. AC-O2 `?lang=en` → «Lisbon» nas 3 telas e todas as GET /trips com idioma=en; `?lang=es` → «Lisboa» e idioma=es.
