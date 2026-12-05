# [Bug][api-v2] POST /v1/places/{id}/reviews multipart com foto sem 500 (KAN-185)

- Slug: `kan-185-places-reviews-multipart`
- Status: `rascunho`
- Data: 2026-12-03
- Última atualização: 2026-12-05
- Responsável: Developer MayahTrip
- Repositório: `mayahtrip-backend`
- Docs relacionados: `.docs/BUSINESS/12-avaliar-parada.md`, `.docs/QA.md` §3 API, `.docs/ARCHITECTURE.md`
- Specs relacionadas: `avaliar-parada` (`014-…`); `kan-152-posts-placeid-uuid-v5` (`148-…`) — possível causa partilhada de UUID v5, mas **posts fora**; irmãs deste lote: `kan-176-patch-trips-destinations`, `kan-178-credenciais-dom-pos-login`, `kan-182-maya-aviso-erro-409`, `kan-158-display-name-generico`, `kan-160-capas-places-placeholder`, `kan-169-home-arranque-pedidos`, `kan-171-contraste-roxo-tema-escuro`, `kan-173-i18n-en-es-catalogo`, `kan-175-compartilhar-ui-convidado`
- ADRs relacionados: nenhum
- Issue: [KAN-185](https://mayahtripdev.atlassian.net/browse/KAN-185) · lote 03/12
- Dependência: nenhuma (KAN-152 já cobre posts; não reabrir)

## 1. Contexto

**Problema:** `POST /v1/places/{id}/reviews` em **multipart** com foto devolve **500**. Sem foto, a API responde **400** pedindo 1 a 10 mídias. Campo de ficheiro: **`arquivos`**. O lugar alvo é do **seed** (UUID **v5**), o mesmo tipo de id que bloqueava posts (KAN-152).

**Quem sente:** utilizador a avaliar parada; QA HML.

**Fatos:**

1. Multipart com JPG + campos de review → 500.
2. Sem ficheiro → 400 pedindo 1–10 mídias (validação de negócio alinhada a BUSINESS/12).
3. Campo de ficheiro: `arquivos`.
4. Lugar seed UUID v5 — hipótese de causa partilhada com KAN-152; **posts estão fora** (já cobertos).
5. Correlação HML: ver logs **só** se existirem no repo/pipeline; **não** aceder à VPS.

## 2. Necessidade de negócio

Publicar avaliação com foto é o núcleo de «Avaliar parada» (BUSINESS/12). 500 impede reviews reais no catálogo seed.

## 3. Objetivo e resultado observável

1. Lugar do seed + JPG válido no campo `arquivos` → **201** e a avaliação aparece.
2. Arquivo inválido → **400** com mensagem, nunca **500**.
3. Só backend.

## 4. Usuários e permissões

| Persona/papel | O que pode fazer | Restrições |
| ------------- | ---------------- | ---------- |
| Conta autenticada | Publicar review com 1–10 mídias | Autorização actual do endpoint |
| QA / CI | Testes com placeId seed v5 + JPG | api-v2 HML/CI; sem VPS |

## 5. Escopo

### 5.1 Dentro do escopo

- **Backend (`mayahtrip-backend`):** corrigir `POST /v1/places/{id}/reviews` multipart para aceitar placeId UUID **v5** do seed e ficheiros no campo **`arquivos`**.
- Sucesso com JPG válido → **201** (ou 2xx de criação já documentado no módulo — preferir **201** conforme AC) e review persistida/visível.
- Arquivo inválido (tipo/tamanho fora da política actual) → **400** com mensagem estável; **nunca 500**.
- Testes unitários + e2e/supertest com multipart.
- Se logs de pipeline/repo existirem para o 500, usá-los na análise; sem SSH/VPS.

### 5.2 Fora de escopo

- `POST /v1/posts` e placeIds — **KAN-152** (já especificado/fora desta fatia).
- UI do app «Avaliar parada».
- Aceder à VPS ou contas externas.
- Specs irmãs deste lote.
- Itens `A DEFINIR` de BUSINESS/12 (tamanho máximo vídeo, reordenar capas, moderação, substituir vs somar).

## 6. Comportamento esperado

1. `POST /v1/places/{placeIdSeed}/reviews` multipart autenticado: campos de nota/legenda + `arquivos` = JPG válido → **201**; review listável no lugar/perfil conforme contrato actual.
2. Mesmo endpoint com arquivo inválido → **400** + mensagem; sem stack no corpo; **não** 500.
3. Sem mídia → continua **400** pedindo 1–10 mídias (já observado).
4. placeId UUID v5 existente no seed aceite (não rejeitar só por versão UUID).

## 7. Critérios de aceite

### Obrigatórios (AC-O)

- [ ] **AC-O1** — Dado um lugar do seed (UUID v5) e um JPG válido no campo `arquivos`, quando se faz `POST /v1/places/{id}/reviews` multipart autenticado, então a resposta é **201** e a avaliação aparece; verificado por teste e2e/integração + GET/listagem; ambiente: api-v2 HML/CI.

- [ ] **AC-O2** — Dado um arquivo inválido no multipart, quando se faz o mesmo POST, então a API responde **400** com mensagem e **nunca 500**; verificado por teste unitário + e2e; ambiente: api-v2 HML/CI.

### Desejáveis (AC-D)

- não se aplica — o pedido não define AC-D para esta issue.

## 8. Premissas e decisões

| ID  | Tipo     | Descrição | Dono | Validação |
| --- | -------- | --------- | ---- | --------- |
| D-1 | decisão  | Repo alvo: só `mayahtrip-backend`. | Pedido KAN-185 | escopo |
| D-2 | decisão  | Campo de ficheiro: `arquivos`. | Pedido KAN-185 | AC-O1 |
| D-3 | decisão  | Inválido → 400, nunca 500. | Pedido KAN-185 | AC-O2 |
| D-4 | decisão  | Não aceder à VPS; logs só se no repo/pipeline. | Pedido KAN-185 | processo |
| P-1 | premissa | A causa pode ser validação UUID v4-only (como KAN-152) e/ou falha no pipeline multipart; investigar ambas sem alterar posts. | Developer | repro + testes |
| P-2 | premissa | Políticas de tipo/tamanho de ficheiro já existentes no módulo; não inventar limites novos além do que a API já documenta (BUSINESS/12 marca tamanhos como A DEFINIR). | Developer | código actual |

## 9. Impactos

| Área                   | Impacto |
| ---------------------- | ------- |
| Arquitetura/contratos  | Endpoint reviews multipart |
| Dados                  | Reviews + mídias ligadas a place seed |
| UI/UX e acessibilidade | Desbloqueia app; sem UI nesta fatia |
| Segurança              | Validar tipo/tamanho; sem path traversal |
| Observabilidade        | 400 estável com correlation id |

## 10. Plano de testes

- Unitário: DTO/pipe aceita placeId v5; rejeita arquivo inválido com 400.
- Integração/e2e multipart: seed place + JPG → 201; MIME/extensão inválida → 400; sem arquivo → 400 1–10 mídias.
- Manual curl HML (mascarado) se CI não tiver fixture de imagem.
- Casos de borda: 10 ficheiros OK; 11 → 400; placeId inexistente → 4xx (padrão do módulo).

## 11. Riscos e rollback

| Risco | Probabilidade | Impacto | Mitigação |
| ----- | ------------- | ------- | --------- |
| Storage de mídia falha só em HML | média | alta | Teste local com storage mock + fixture |
| Confundir com bug de posts | baixa | média | Escopo reviews-only |

- Rollback: reverter commit backend.
- Critério para abortar: storage/fornecedor de mídia indisponível em CI sem mock — adicionar mock antes de fechar AC.

## 12. Perguntas em aberto

| Pergunta | Bloqueante? | Dono | Prazo |
| -------- | ----------- | ---- | ----- |
| Código exacto para placeId inexistente neste endpoint (400 vs 404)? | não | Developer | padrão do módulo Places |
| Lista exacta de MIME aceites para foto nesta fatia? | não | Developer | código actual / QA |

## 13. Resultado

`POST /v1/places/{id}/reviews` multipart com JPG no campo `arquivos` e placeId seed v5 devolve 201; arquivo inválido devolve 400, nunca 500.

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

## Retrabalho 05/12/2026 (QA flow stage, 03/12 20:55)

- **Achado do QA:** AC-O1 ainda 500; log local com `uploadCause` "Cannot read properties of undefined (reading 'garantirNoBanco')". AC-O2 já passava (400).
- **Causa:** `ComunidadeUseCase` declarava `CatalogoUseCase` no construtor sem `@Inject`. O runtime (`tsx`/esbuild) não emite `design:paramtypes`, então o Nest injetava `undefined` e `avaliar()` falhava ao garantir o lugar no banco.
- **Correção:** `@Inject(CatalogoUseCase)` + teste de regressão que confere token explícito nas 4 dependências (`self:paramtypes`). Varredura nos demais `@Injectable`: nenhum outro parâmetro de construtor sem `@Inject`.
- **Branch / PR:** `fix/kan-185-review-catalogo-inject` → `stage` (mayahtrip-backend PR #29).
- **Como testar:** AC-O1 — POST `/v1/places/{id}/reviews` multipart com JPG válido em `arquivos`, `rating` e `reviewText` em lugar do seed → 201. AC-O2 — mesmo POST com `text/plain` → 400 com mensagem.
