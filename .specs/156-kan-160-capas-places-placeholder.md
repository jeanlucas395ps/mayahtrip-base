# [Bug][api-v2] Capas de lugares do seed: sem PNG placeholder partilhado; Champ de Mars < 3 s (KAN-160)

- Slug: `kan-160-capas-places-placeholder`
- Status: `rascunho`
- Data: 2026-12-03
- Última atualização: 2026-12-03
- Responsável: Developer MayahTrip
- Repositório: `mayahtrip-backend`
- Docs relacionados: `.docs/BUSINESS/07-busca.md`, `.docs/BUSINESS/08-pagina-do-lugar.md`, `.docs/DESIGN.md` (imagem genérica por categoria — fallback **no app**), `.docs/QA.md` §3
- Specs relacionadas: `kan-129-catalogo-lugares-hml` (`129-…`, Done — lugares sem capa); irmãs deste lote: `kan-176-patch-trips-destinations`, `kan-178-credenciais-dom-pos-login`, `kan-182-maya-aviso-erro-409`, `kan-185-places-reviews-multipart`, `kan-158-display-name-generico`, `kan-169-home-arranque-pedidos`, `kan-171-contraste-roxo-tema-escuro`, `kan-173-i18n-en-es-catalogo`, `kan-175-compartilhar-ui-convidado`
- ADRs relacionados: nenhum
- Issue: [KAN-160](https://mayahtripdev.atlassian.net/browse/KAN-160) · lote 03/12 · relacionada KAN-129
- Dependência: nenhuma (KAN-129 Done; esta fatia trata placeholder idêntico + latência Champ de Mars)

## 1. Contexto

**Problema:** `GET /v1/catalog/places/{id}/cover` devolve o **mesmo PNG placeholder** (800×1000, **39.752 bytes**, gradiente dourado) para **14 de 30** lugares da busca por SP. Champ de Mars teve **timeout de 20 s** numa chamada.

**Quem sente:** utilizadores da Home/busca; QA HML.

**Fatos:**

1. Placeholder PNG 39.752 bytes partilhado entre lugares diferentes.
2. Champ de Mars: timeout 20 s numa chamada.
3. Relacionada a KAN-129 (lugares sem capa) — Done.
4. Fora: capas de cidades e países.
5. Esperado: foto real (JPEG) **ou** **404** para o app usar o fallback visual; **nunca** o mesmo gradiente para lugares diferentes.
6. Sem credenciais/contas externas nem VPS. Se a correção exigir ingestão com chave de terceiros, a spec prescreve a opção **404** e **não** contas externas.

## 2. Necessidade de negócio

Cartões com a mesma imagem dourada quebram a descoberta e a confiança no catálogo. Timeout no cover bloqueia a UI.

## 3. Objetivo e resultado observável

1. Nos 30 lugares da busca por SP, nenhum `/cover` devolve o PNG de 39.752 bytes (ou devolve **404** explícito).
2. `/cover` do Champ de Mars, 10 vezes, todas **< 3 s**.
3. (Desejável) Cartões da Home e da busca mostram fotos reais desses lugares.

## 4. Usuários e permissões

| Persona/papel | O que pode fazer | Restrições |
| ------------- | ---------------- | ---------- |
| Anónimo / conta | Ver capas na busca/Home | Sem placeholder partilhado |
| QA | curl covers; medir latência | api-v2 HML; sem VPS / chaves externas |

## 5. Escopo

### 5.1 Dentro do escopo

- **Backend:** capas dos **lugares do seed** (e lugares da busca SP verificados no AC).
- Regra: **não** servir o mesmo PNG placeholder a lugares diferentes.
- Respostas válidas: JPEG (ou imagem real distinta) **200**, ou **404** explícito para o app usar fallback de categoria (DESIGN.md).
- Garantir latência do cover Champ de Mars < 3 s (p95 das 10 chamadas, cada uma < 3 s conforme AC).
- Se faltar foto real sem poder ingerir com chave terceira: preferir **404** (documentar); **não** prescrever criação de contas Google/etc.

### 5.2 Fora de escopo

- Capas de **cidades** e **países**.
- Credenciais / contas externas / acesso VPS.
- Implementar KAN-162 ou outras issues.
- Specs irmãs deste lote.
- Redesign do fallback visual no app (já existe por categoria).

## 6. Comportamento esperado

1. Inventário dos 30 places da busca SP: para cada id, `GET .../cover` → ou bytes ≠ 39.752 PNG dourado, ou status **404**.
2. Nenhum lugar distinto partilha o mesmo blob placeholder genérico como se fosse capa própria.
3. Champ de Mars cover: 10 pedidos sucessivos, cada um completa em **< 3 s** (sem timeout 20 s).
4. Quando 200: Content-Type de imagem real (tipicamente JPEG).
5. App (fora do repo desta implementação obrigatória, mas AC-D1): cartões usam a foto quando 200.

## 7. Critérios de aceite

### Obrigatórios (AC-O)

- [ ] **AC-O1** — Dado os 30 lugares da busca por SP, quando se pede `/cover` de cada um, então nenhum devolve o PNG de **39.752 bytes** (gradiente dourado); em alternativa devolve **404** explícito; verificado por script/curl com tamanho/status; ambiente: api-v2 HML.

- [ ] **AC-O2** — Dado o `/cover` do Champ de Mars, quando é pedido **10** vezes, então todas as respostas completam em **< 3 s**; verificado por medições curl; ambiente: api-v2 HML.

### Desejáveis (AC-D)

- [ ] **AC-D1** — Dado Home e busca após a correcção, quando se inspecionam os cartões desses lugares, então mostram fotos reais (não o gradiente dourado); verificado por UI staging; ambiente: app + api-v2.

## 8. Premissas e decisões

| ID  | Tipo     | Descrição | Dono | Validação |
| --- | -------- | --------- | ---- | --------- |
| D-1 | decisão  | Nunca o mesmo placeholder PNG para lugares diferentes; 404 é aceitável para fallback do app. | Pedido KAN-160 | AC-O1 |
| D-2 | decisão  | Sem contas externas / VPS; se ingestão exigir chave terceira, escolher 404. | Pedido KAN-160 | escopo |
| D-3 | decisão  | Fora: capas cidades/países. | Pedido KAN-160 | escopo |
| P-1 | premissa | O PNG 39.752 bytes é identificável por `Content-Length` (e/ou hash) nas amostras HML. | QA | AC-O1 |
| P-2 | premissa | Champ de Mars tem id conhecido no seed/HML; o PR de implementação regista o UUID usado no teste. | Developer | AC-O2 |

## 9. Impactos

| Área                   | Impacto |
| ---------------------- | ------- |
| Arquitetura/contratos  | Contrato cover: 200 imagem real ou 404 |
| Dados                  | Seed/mídia de lugares |
| UI/UX e acessibilidade | Fallback app em 404 |
| Segurança              | Sem novas chaves de terceiros nesta fatia |
| Observabilidade        | Latência cover; evitar hangs |

## 10. Plano de testes

- Script: listar 30 places busca SP → GET cover → assert status/tamanho ≠ 39752 placeholder.
- Benchmark: 10× Champ de Mars cover < 3 s cada.
- Regressão: lugares com JPEG real continuam 200.
- Casos de borda: cover em falta → 404 (não PNG genérico partilhado).

## 11. Riscos e rollback

| Risco | Probabilidade | Impacto | Mitigação |
| ----- | ------------- | ------- | --------- |
| Remover placeholder aumenta 404 e cartões «vazios» | média | média | Fallback DESIGN.md no app já previsto |
| Latência Champ de Mars por origem remota | média | alta | Cache local / não proxy lento; ou 404 rápido |

- Rollback: reverter mudança de cover no backend.
- Critério para abortar: única solução = chave Google Places nova — parar e entregar 404 + doc; não criar contas.

## 12. Perguntas em aberto

| Pergunta | Bloqueante? | Dono | Prazo |
| -------- | ----------- | ---- | ----- |
| UUID exacto do Champ de Mars em HML usado no AC-O2? | não | Developer / QA | registar no PR |
| Hash SHA do PNG 39.752 para assert mais forte que Content-Length? | não | QA | opcional |

## 13. Resultado

Covers de lugares do seed/busca SP não servem o PNG placeholder partilhado; Champ de Mars responde em < 3 s; 404 é válido para fallback do app.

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
