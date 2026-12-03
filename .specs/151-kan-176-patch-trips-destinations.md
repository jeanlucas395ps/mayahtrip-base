# [Bug][api-v2+app] PATCH /v1/trips/{id} com destinations sem 500; app avisa em erro (KAN-176)

- Slug: `kan-176-patch-trips-destinations`
- Status: `rascunho`
- Data: 2026-12-03
- Última atualização: 2026-12-03
- Responsável: Developer MayahTrip
- Repositório: `mayahtrip-backend` + `mayahtrip-app`
- Docs relacionados: `.docs/BUSINESS/14-nova-viagem.md`, `.docs/BUSINESS/16-viagem-capa-e-abas.md`, `.docs/QA.md` §3 App/API, `.docs/ARCHITECTURE.md`
- Specs relacionadas: `kan-156-destino-idioma-interface` (`149-…`); irmãs deste lote: `kan-178-credenciais-dom-pos-login`, `kan-182-maya-aviso-erro-409`, `kan-185-places-reviews-multipart`, `kan-158-display-name-generico`, `kan-160-capas-places-placeholder`, `kan-169-home-arranque-pedidos`, `kan-171-contraste-roxo-tema-escuro`, `kan-173-i18n-en-es-catalogo`, `kan-175-compartilhar-ui-convidado`
- ADRs relacionados: nenhum
- Issue: [KAN-176](https://mayahtripdev.atlassian.net/browse/KAN-176) · lote 03/12
- Dependência: nenhuma

## 1. Contexto

**Problema:** o dono abre **Editar viagem** e toca «Salvar» sem alterar nada. O app envia um corpo com `destinations` e a api-v2 responde **500**. Os dados não mudam e o app **não avisa**.

**Quem sente:** dono da viagem; QA em HML.

**Fatos:**

1. Corpo observado: `{"title","destinations":[{"customName":"Lisbon"}],"startDate","endDate","durationDays":null}` → **500**.
2. Só título, ou título + datas (sem `destinations`) → **200**.
3. Qualquer corpo com `destinations` → **500**, inclusive com `cityId` da cidade já na viagem.
4. Fora desta fatia: tradução do nome do destino (**KAN-156**).

## 2. Necessidade de negócio

Editar e salvar a viagem é o caminho mínimo de correcção de título/destinos. 500 silencioso impede confiança no produto e bloqueia QA do fluxo de viagem.

## 3. Objetivo e resultado observável

1. `PATCH /v1/trips/{id}` aceita `destinations` com `cityId` e/ou `customName` (destino livre) e responde **200** quando o corpo é válido; corpo inválido → **400**, nunca **500**.
2. O app, ao editar destino já existente, envia o `cityId` (não só `customName`).
3. Em erro da API, o app mostra aviso e mantém a folha aberta com os dados digitados.

## 4. Usuários e permissões

| Persona/papel | O que pode fazer | Restrições |
| ------------- | ---------------- | ---------- |
| Dono da viagem | Editar e salvar título, datas e destinos | Só dono (regra actual de PATCH) |
| QA | Reproduzir AC-O em HML | api-v2 + app staging |

## 5. Escopo

### 5.1 Dentro do escopo

- **Backend (`mayahtrip-backend` / api-v2):** aceitar `destinations` no PATCH sem 500; mapear `cityId` e `customName` de destino livre; validação → 400 com mensagem estável; sucesso → 200 e persistência coerente.
- **App (`mayahtrip-app`):** ao salvar destino já na viagem, incluir `cityId` do destino existente (não enviar só `customName`); em erro HTTP (4xx/5xx), mostrar aviso e **não** fechar a folha; dados digitados permanecem.
- Testes unitários/integração no backend; teste de widget/ViewModel no app para o caminho de erro.

### 5.2 Fora de escopo

- Tradução / resolução do nome do destino no idioma da UI — **KAN-156** (`kan-156-destino-idioma-interface`).
- Redesign da folha Editar viagem.
- Specs irmãs deste lote (listadas no cabeçalho).
- Alterar regras de permissão de PATCH (só dono).

## 6. Comportamento esperado

1. Viagem com destino Lisboa; dono abre Editar viagem e salva sem mudanças → PATCH **200**; folha fecha; dados inalterados (ou semanticamente iguais).
2. Dono altera o título e acrescenta um destino válido → PATCH **200**; viagem reflecte novo título e lista de destinos.
3. Destino de catálogo/geografia existente: payload inclui `cityId` (UUID da cidade); destino livre: `customName` conforme contrato actual.
4. Corpo inválido (ex.: destination sem `cityId` nem `customName`, tipos errados) → **400**, nunca **500**.
5. Qualquer falha da API no save → aviso visível no app; folha permanece; campos mantêm o que o utilizador digitou.

## 7. Critérios de aceite

### Obrigatórios (AC-O)

- [ ] **AC-O1** — Dado viagem com destino Lisboa e dono autenticado, quando abre Editar viagem e toca «Salvar» sem mudar nada, então o `PATCH /v1/trips/{id}` responde **200** e a folha fecha; verificado por network + UI; ambiente: HML/staging, 390×844.

- [ ] **AC-O2** — Dado o mesmo dono, quando troca o título e acrescenta um destino válido, então PATCH **200** e a viagem mostra o novo título e os destinos actualizados; verificado por GET da viagem + UI; ambiente: HML/staging.

- [ ] **AC-O3** — Dado a API a devolver erro no save (4xx/5xx simulado ou corpo inválido forçado), quando o dono toca «Salvar», então o app mostra aviso de erro e os dados digitados continuam na folha (folha não fecha); verificado por teste de widget/ViewModel + inspeção; ambiente: staging / widget.

### Desejáveis (AC-D)

- não se aplica — o pedido não define AC-D para esta issue.

## 8. Premissas e decisões

| ID  | Tipo     | Descrição | Dono | Validação |
| --- | -------- | --------- | ---- | --------- |
| D-1 | decisão  | PATCH com `destinations` válidos → 200; inválidos → 400; nunca 500 por parsing/validação de destinations. | Pedido KAN-176 | AC-O1 / AC-O2 |
| D-2 | decisão  | App envia `cityId` do destino já existente; não só `customName`. | Pedido KAN-176 | AC-O1 |
| D-3 | decisão  | Erro no save → aviso + folha aberta com dados. | Pedido KAN-176 | AC-O3 |
| P-1 | premissa | O contrato exacto do item de destination (`cityId` vs `customName` vs ambos) segue o DTO actual da api-v2; a implementação alinha app e API sem inventar campos novos. | Developer | código + testes |
| P-2 | premissa | `durationDays: null` no corpo observado não deve, por si, causar 500 se o resto for válido. | Developer | AC-O1 |

## 9. Impactos

| Área                   | Impacto |
| ---------------------- | ------- |
| Arquitetura/contratos  | Contrato PATCH trips + payload do app |
| Dados                  | Persistência de destinations na viagem |
| UI/UX e acessibilidade | Aviso de erro na folha Editar viagem |
| Segurança              | Sem mudança de auth; só dono |
| Observabilidade        | Evitar 500; preferir 400 com correlation id |

## 10. Plano de testes

- Backend unitário/integração: PATCH só título → 200; PATCH com destinations `cityId` → 200; PATCH com `customName` livre → 200; corpo inválido → 400; nunca 500.
- App: payload de save inclui `cityId` quando o destino tem cidade; erro HTTP → toast/aviso e folha permanece.
- Manual 390×844: AC-O1 e AC-O2 em HML; AC-O3 com mock/proxy de erro.
- Casos de borda: destinations vazio vs omitido; misturar cityId + customName; durationDays null.

## 11. Riscos e rollback

| Risco | Probabilidade | Impacto | Mitigação |
| ----- | ------------- | ------- | --------- |
| App e API divergem no shape de destination | média | alta | Contratar um shape e cobrir com teste e2e |
| 200 com dados silenciosamente truncados | baixa | alta | Assert no GET pós-PATCH |

- Rollback: reverter commits de backend e app desta fatia.
- Critério para abortar: impossível mapear destinations sem migration destrutiva — documentar e escalar (não inventar schema).

## 12. Perguntas em aberto

| Pergunta | Bloqueante? | Dono | Prazo |
| -------- | ----------- | ---- | ----- |
| Shape exacto do item destination no PATCH (campos obrigatórios, ordem, se `name`/`cityName` são só leitura)? | não | Developer | alinhar ao DTO actual no PR de implementação |
| Mensagem exacta do aviso de erro no app (chave ARB)? | não | app / produto | reutilizar padrão de erro de rede se existir |

## 13. Resultado

`PATCH /v1/trips/{id}` aceita destinations sem 500; o app envia `cityId` quando existe e, em erro, avisa sem fechar a folha.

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
