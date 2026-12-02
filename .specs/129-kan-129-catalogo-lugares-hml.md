# [QA][api-v2] Corrigir lugares do catálogo sem cidade, sem capa e com dados de teste (KAN-129)

- Slug: `kan-129-catalogo-lugares-hml`
- Status: `rascunho`
- Data: 2026-12-02
- Última atualização: 2026-12-02 (decisão Jean: limpeza HML aprovada por critério explícito + backup/log)
- Responsável: Developer MayahTrip
- Repositório: `mayahtrip-backend`
- Docs relacionados: `.docs/BUSINESS/07-busca.md` (miniatura, «{categoria} · {cidade}», imagem genérica), `.docs/BUSINESS/08-pagina-do-lugar.md` (capa), `.docs/QA.md` §3 Dados e integração, `.docs/DESIGN.md` (imagem genérica por categoria)
- Specs relacionadas: app de cartões `kan-128-cartoes-resultado-busca` (KAN-128, formatação UI); irmãs desta fila: `kan-127-maya-convidado`, `kan-119-feed-publico-convidado`, `kan-132-feed-em-alta-convidado`
- ADRs relacionados: nenhum
- Issue: [KAN-129](https://mayahtripdev.atlassian.net/browse/KAN-129) · épico [KAN-7](https://mayahtripdev.atlassian.net/browse/KAN-7)
- Dependência: nenhuma (KAN-128 no app depende da qualidade dos dados, mas implementa-se noutro repo)

## 1. Contexto

**Problema:** `GET /v1/catalog/places` devolve itens com `cityId`/`cityName` nulos, `coverMediaId` nulo e `googlePhotoReference` enorme; `GET /v1/catalog/places/{id}/cover` responde 404 «Mídia não encontrada.» para vários. Aparecem registos de teste («Meu Estabelecimento», «sococo da ema», «D’Salgados» com nota 0.0).

**Impacto:** busca pública com resultados incompletos e lixo de HML visível a qualquer visitante.

**Fatos observados (api-v2 staging):**

1. `GET /v1/catalog/places?page=1&pageSize=3&idioma=pt-BR&lat=-23.5505&lng=-46.6333` → 200; primeiros itens com `cityName: null`.
2. Cover ex.: `GET .../places/d6ae9210-acdc-5f95-8ca3-6be71e694db8/cover` → 404, `correlationId=164983b3-34c3-4c23-b9be-483a290e057f`.
3. Print busca: `63-busca.png`.

**Hipótese (não bloqueante):** import Google Places sem resolver cidade/foto; skeletons/teste não limpos.

## 2. Necessidade de negócio

Lista pública de lugares com **cidade** utilizável e **capa** resolvível (ou fallback documentado), sem registos de teste no HML. Jean (02/12/2026 10:58) aprovou a limpeza dos dados de teste em HML sob critérios explícitos.

## 3. Objetivo e resultado observável

Nas primeiras páginas de `GET /v1/catalog/places` em staging: itens com `cityName` preenchido (ou excluídos da lista pública); capa com **200** ou contrato explícito de capa nula/fallback; pesquisa por «Meu Estabelecimento» (e demais critérios de teste) **não** devolve registos de teste.

## 4. Usuários e permissões

| Persona/papel | O que pode fazer | Restrições |
| ------------- | ---------------- | ---------- |
| Anónimo / convidado | Ler catálogo público limpo | Sem ver lixo de teste; sem PII |
| Operação / Developer | Correr migration/script idempotente em HML | Só critérios listados; backup/log; sem dados reais de utilizadores |
| QA | curl mascarado | api-v2 staging |

## 5. Escopo

### 5.1 Dentro do escopo

- **Somente API / dados HML** (`mayahtrip-backend`):
  1. **Completude na listagem pública:** itens sem cidade → **excluir da lista pública** **ou** preencher `cityName` (geografia na importação / backfill). Itens sem capa → capa resolvível (**200**) via proxy `googlePhotoReference` **ou** fallback documentado por categoria (alinhado a BUSINESS/07); se o contrato aceitar capa nula explícita, documentar no PR — AC-O1 da issue aceita «200 ou capa nula explícita aceita pelo contrato».
  2. **Limpeza de dados de teste em HML (aprovada):** migration **ou** script **idempotente**, só nos registos identificados pelos **critérios explícitos** abaixo; **backup ou log** do que for removido; **não** tocar em dados de utilizadores reais.
  3. Endpoint `GET /v1/catalog/places/:id/cover`: 200 com imagem ou fallback documentado (deixar de 404 opaco sem alternativa quando a listagem promete capa).

### Critérios explícitos de registos de teste a remover (HML)

Remover (ou despublicar de forma permanente) lugares que casem **qualquer** um dos critérios abaixo. Expandir a lista no log da execução se forem descobertos clones exactos:

| # | Critério | Exemplos observados na issue |
| - | -------- | ---------------------------- |
| T1 | `name` exacto (case-insensitive, trim) ∈ {`Meu Estabelecimento`, `sococo da ema`, `D'Salgados`, `D’Salgados`} | «Meu Estabelecimento», «sococo da ema», «D’Salgados» |
| T2 | `name` exacto ∈ T1 **ou** nota `0.0` / `totalReviews=0` **e** nome que contenha «Salgados» com padrão de seed de teste (só se também bater noutro marcador de seed documentado no script — ver pergunta) | «D’Salgados» com nota 0.0 |
| T3 | Flag/`source`/tag de seed de teste se existir no schema (ex.: `isTest`, `seed=true`) — listar no script os valores exactos usados | a confirmar no código |
| T4 | IDs UUID concretos observados como lixo/capa quebrada de teste, **só** se confirmados como não-produção no inventário pré-delete: incluir no log; exemplo citado na issue para capa 404: `d6ae9210-acdc-5f95-8ca3-6be71e694db8` (**não** apagar só por 404 — só se o inventário o classificar como teste) | cover 404 |

O script/migration **imprime ou grava** (backup JSON/CSV ou log estruturado) `id`, `name`, `cityName`, `source` de cada linha removida **antes** do delete.

### 5.2 Fora de escopo

- Formatação dos cartões no app (KAN-128 / `kan-128-cartoes-resultado-busca`).
- Origem da localização default `lat=-23.5505,lng=-46.6333` no cliente (pergunta ao orquestrador na issue — não bloqueia esta fatia).
- Produção: limpeza só **HML/staging** nesta spec, salvo o mesmo script ser reutilizável com dry-run.
- Specs irmãs desta fila de specs.

## 6. Comportamento esperado

1. Inventário (dry-run): listar candidatos T1–T4; gerar backup/log.
2. Aplicar delete/despublicação idempotente só aos IDs do inventário aprovado.
3. Backfill ou filtro: listagem pública não devolve `cityName` nulo nos primeiros resultados verificáveis (AC-O1).
4. Capa: resolver foto Google via proxy **ou** servir fallback de categoria (contrato documentado); evitar 404 sem alternativa quando o cliente espera miniatura.
5. `GET /v1/catalog/places?…&q=Meu%20Estabelecimento` (ou busca por nome equivalente) → **sem** registos de teste.

## 7. Critérios de aceite

### Obrigatórios (AC-O)

- [ ] **AC-O1** — Dado `GET /v1/catalog/places` (3 primeiras), quando é chamado, então todos os itens têm `cityName` preenchido e capa com 200 ou capa nula explícita aceita pelo contrato; verificado por curl mascarado; ambiente: api-v2 (staging).

- [ ] **AC-O2** — Dado o ambiente de staging, quando é pesquisado por «Meu Estabelecimento», então não retorna registos de teste; verificado por curl mascarado; ambiente: api-v2 (staging).

### Desejáveis (AC-D)

- não se aplica — a issue não define AC-D.

### Como validar (issue)

- Percorrer cada AC-O (PASS/FAIL + evidência); AC-D N/A.
- Aprovação só se todos os AC-O passarem.
- Ambientes: api-v2 staging; evidência de app em `web.mayahtrip.com` quando o QA quiser regressão visual (não bloqueia API).

## 8. Premissas e decisões

| ID  | Tipo     | Descrição | Dono | Validação |
| --- | -------- | --------- | ---- | --------- |
| D-1 | decisão | Limpeza dos dados de teste no HML **aprovada**. Por migration ou script **idempotente**, só registos com critério **explícito** listado nesta spec; **backup ou log** do removido; sem tocar em dados de utilizadores reais. | Jean (produto), 02/12/2026 10:58 | AC-O2 + artefacto de log |
| D-2 | decisão | Itens sem cidade: excluir da lista pública **ou** preencher; sem capa: fallback documentado (BUSINESS/07) ou 200 via proxy — alinhado ao AC-O1. | issue + Jean | AC-O1 |
| P-1 | premissa | Ambiente alvo da limpeza = staging/HML da api-v2; não é produção. | ops | env do script |
| P-2 | premissa | Fallback visual de categoria no **app** já está em KAN-128; esta fatia garante dados/contrato de capa no **backend**. | app/api | KAN-128 |

## 9. Impactos

| Área                   | Impacto |
| ---------------------- | ------- |
| Arquitetura/contratos  | filtro de completude; contrato de cover/fallback; possível campo `cityName` sempre presente na lista pública |
| Dados                  | delete/despublicação em HML; backfill cidade; log/backup |
| UI/UX e acessibilidade | nenhum directo (API); melhora busca no app |
| Segurança              | script restrito a HML; sem credenciais no repo |
| Observabilidade        | log da limpeza; correlation id nos covers |

## 10. Plano de testes

- Unitário: filtro «sem cityName» / mapper de capa.
- Integração: curl AC-O1/AC-O2; cover 200 ou contrato nulo; reexecução do script = no-op (idempotente).
- Manual: dry-run → review do log → apply em HML.
- Casos de borda: lugar real sem foto mas com cidade (deve permanecer + fallback); nome parecido mas não exacto a T1 (não apagar).

## 11. Riscos e rollback

| Risco | Probabilidade | Impacto | Mitigação |
| ----- | ------------- | ------- | --------- |
| Apagar lugar real por critério largo | média | alto | só T1 exact match + inventário; backup |
| Cover proxy falhar (quota Google) | média | médio | fallback categoria documentado |
| AC-O1 falhar se «3 primeiras» ainda forem incompletas pós-filtro | baixa | médio | ordenação/filtro na query pública |

- Rollback: restaurar do backup/log; reverter migration.
- Critério para abortar: script a apontar para produção ou a apagar fora dos critérios.

## 12. Perguntas em aberto

| Pergunta | Bloqueante? | Dono | Prazo |
| -------- | ----------- | ---- | ----- |
| Preferir **excluir** da lista pública vs **backfill** de cidade quando geocode for barato? | não | Developer / produto | no PR |
| Existe coluna `isTest` / seed flag no schema, ou só match por nome? | não | Developer | inventário |
| T2 alargado (nota 0.0 + nome) deve apagar além dos nomes exactos T1? | não | produto | se o QA achar mais lixo |
| Cover: sempre proxy Google, sempre fallback categoria, ou híbrido (proxy → fallback)? | não | api | documentar no PR |
| Origem do lat/lng default no app (issue)? | não | orquestrador | fora desta fatia |

## 13. Resultado

Em HML, a listagem pública de lugares tem cidade e capa utilizáveis (ou contrato explícito) e já não devolve os registos de teste listados, com log/backup da limpeza.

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
