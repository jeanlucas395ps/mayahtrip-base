# [Bug][api-v2] POST /v1/posts aceitar placeIds UUID v5 do catálogo seed (KAN-152)

- Slug: `kan-152-posts-placeid-uuid-v5`
- Status: `rascunho`
- Data: 2026-12-02
- Última atualização: 2026-12-02
- Responsável: Developer MayahTrip
- Repositório: `mayahtrip-backend`
- Docs relacionados: `.docs/BUSINESS/29-publicacoes-midias-mencoes.md`, `.docs/BUSINESS/08-pagina-do-lugar.md`, `.docs/BUSINESS/13-acoes-rapidas.md`, `.docs/QA.md`, `.docs/ARCHITECTURE.md`
- Specs relacionadas: `kan-129-catalogo-lugares-hml` (`129-…`); irmãs deste lote: `kan-155-moeda-viagem-alinhada`, `kan-159-em-alta-home-feed`, `kan-156-destino-idioma-interface`, `kan-157-convidado-vaga-adulto`
- ADRs relacionados: nenhum
- Issue: [KAN-152](https://mayahtripdev.atlassian.net/browse/KAN-152) · lote [KAN-151](https://mayahtripdev.atlassian.net/browse/KAN-151)
- Dependência: nenhuma

## 1. Contexto

**Problema:** `POST /v1/posts` rejeita `placeIds` / `placeId` no formato UUID **v5** dos lugares do seed. A validação actual aceita só UUID **v4**. Nenhum lugar do seed tem id v4, logo ninguém consegue marcar o catálogo ao criar publicação.

**Quem sente:** utilizador que tenta publicar e marcar um lugar do catálogo (ex. «Cervejaria do Valente»); QA / HML.

**Fatos:**

1. IDs do seed de lugares são UUID v5 (determinísticos).
2. Validação DTO/pipe actual restringe a v4.
3. Correção pedida: aceitar UUID válido (**v4 e v5**, ex. `IsUUID('all')` ou versões 4 e 5) e/ou validar existência do lugar no catálogo.
4. Fora de escopo: mudar os ids do seed.

## 2. Necessidade de negócio

Publicações ligadas a lugares reais do catálogo são o núcleo do feed e do «Em alta». Sem aceitar os ids do seed, o fluxo de marcar lugar está quebrado em HML/produção com essa massa.

## 3. Objetivo e resultado observável

1. `POST /v1/posts` com `placeId` v5 de um lugar existente no seed → **2xx** e o post fica ligado a esse lugar.
2. `placeId` UUID válido que **não** existe no catálogo → **4xx** claro (não 500).
3. Testes unitários e e2e cobrem os dois caminhos.

## 4. Usuários e permissões

| Persona/papel | O que pode fazer | Restrições |
| ------------- | ---------------- | ---------- |
| Conta autenticada | Criar post marcando lugar do catálogo | Autorização actual de `POST /v1/posts` |
| QA / CI | Testes unitários + e2e com placeId v5 seed e UUID inexistente | api-v2 HML/CI |

## 5. Escopo

### 5.1 Dentro do escopo

- `mayahtrip-backend`: relaxar validação de `placeId`/`placeIds` para UUID válido **v4 e v5** (ex. `IsUUID('all')` ou lista de versões 4 e 5).
- Validar existência do lugar no catálogo quando o id for aceite pelo formato; inexistente → 4xx com mensagem clara.
- Ligar o post ao lugar quando o id existir.
- Testes **unitários** e **e2e**.

### 5.2 Fora de escopo

- Alterar / regenerar ids do seed.
- Mudar o algoritmo de geração de UUID de lugares novos (desde que v4 e v5 continuem aceites).
- Specs irmãs: `kan-155-moeda-viagem-alinhada`, `kan-159-em-alta-home-feed`, `kan-156-destino-idioma-interface`, `kan-157-convidado-vaga-adulto`.
- Capas / UI de escolha de lugar no app (só o contrato da API nesta fatia).

## 6. Comportamento esperado

1. Body de `POST /v1/posts` com `placeId` (ou item em `placeIds`) = UUID v5 de «Cervejaria do Valente» (ou outro lugar seed documentado em HML) → resposta 2xx; persistência com referência ao lugar; GET do post (ou listagem) mostra a ligação.
2. Mesmo endpoint com UUID bem formado (v4 ou v5) que **não** está na tabela/catálogo de lugares → 4xx (ex. 400/404 conforme padrão do módulo) com corpo de erro legível; **nunca** 500 por validação de versão UUID.
3. UUID malformado continua rejeitado (4xx de validação), como hoje para strings inválidas.

## 7. Critérios de aceite

### Obrigatórios (AC-O)

- [ ] **AC-O1** — Dado um `placeId` UUID **v5** de um lugar do seed (ex. «Cervejaria do Valente»), quando se faz `POST /v1/posts` autenticado com esse id, então a resposta é **2xx** e o post fica ligado a esse lugar; verificado por teste e2e + unitário e inspeção do recurso criado; ambiente: api-v2 HML/CI.

- [ ] **AC-O2** — Dado um `placeId` UUID válido que **não** existe no catálogo, quando se faz `POST /v1/posts`, então a API responde **4xx** claro (não 500); verificado por teste unitário + e2e; ambiente: api-v2 HML/CI.

### Desejáveis (AC-D)

- não se aplica — o pedido não define AC-D para esta issue.

## 8. Premissas e decisões

| ID  | Tipo     | Descrição | Dono | Validação |
| --- | -------- | --------- | ---- | --------- |
| D-1 | decisão  | Aceitar UUID v4 e v5 (UUID válido) em `placeId`/`placeIds`; não mudar ids do seed. | Pedido KAN-152 | AC-O1 |
| D-2 | decisão  | placeId inexistente → 4xx claro, não 500. | Pedido KAN-152 | AC-O2 |
| P-1 | premissa | O nome do campo no DTO actual (`placeId` vs `placeIds`) segue o contrato já usado pelo app; a correção aplica-se ao(s) campo(s) que a validação v4 bloqueia hoje. | Developer | código actual + testes |

## 9. Impactos

| Área                   | Impacto |
| ---------------------- | ------- |
| Arquitetura/contratos  | Validação DTO/pipe de posts; possível check de existência no catálogo |
| Dados                  | Posts passam a referenciar lugares seed; seed intacto |
| UI/UX e acessibilidade | Desbloqueia o fluxo no app; sem mudança de UI nesta fatia |
| Segurança              | Rejeitar ids inexistentes evita ligações órfãs |
| Observabilidade        | Erro 4xx com código/mensagem estável ajuda QA |

## 10. Plano de testes

- Unitário: validator/DTO aceita v5; rejeita string inválida; serviço rejeita id inexistente com 4xx.
- E2e: POST com placeId seed conhecido → 2xx + ligação; POST com UUID random inexistente → 4xx.
- Casos de borda: lista `placeIds` mista (um válido, um inexistente) — comportamento alinhado ao padrão actual do módulo (documentar no PR de implementação se for all-or-nothing).

## 11. Riscos e rollback

| Risco | Probabilidade | Impacto | Mitigação |
| ----- | ------------- | ------- | --------- |
| Aceitar «all» UUID versions abrir versões não usadas | baixa | baixa | Restringir a 4 e 5 se preferível |
| Lookup de existência adicionar latência | baixa | baixa | Índice por id de lugar já esperado |

- Rollback: reverter o commit da validação no backend.
- Critério para abortar: seed HML sem nenhum placeId v5 utilizável — inventariar id real antes dos e2e.

## 12. Perguntas em aberto

| Pergunta | Bloqueante? | Dono | Prazo |
| -------- | ----------- | ---- | ----- |
| Código HTTP exacto para lugar inexistente (400 vs 404)? | não | Developer | alinhar ao padrão do módulo Posts |
| Posts com vários `placeIds`: falha parcial ou total? | não | Developer | padrão actual do endpoint |

## 13. Resultado

`POST /v1/posts` aceita placeIds UUID v5 do seed, liga o post ao lugar existente e rejeita com 4xx ids desconhecidos, coberto por testes unitários e e2e.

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
