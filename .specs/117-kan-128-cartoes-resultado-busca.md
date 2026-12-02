# [QA][app-v2] Corrigir os cartões de resultado da busca (KAN-128)

- Slug: `kan-128-cartoes-resultado-busca`
- Status: `rascunho`
- Data: 2026-12-02
- Última atualização: 2026-12-02 (decisão Jean: texto «Sem avaliações»)
- Responsável: Developer MayahTrip
- Repositório: `mayahtrip-app`
- Docs relacionados: `.docs/BUSINESS/07-busca.md`, `.docs/QA.md` (§3 estados vazio/erro/carregando), `.docs/DESIGN_SYSTEM.md`, `.docs/DESIGN.md` (imagem genérica por categoria)
- Specs relacionadas: `busca` (`009-busca.md`), `layout-busca` (`071-layout-busca.md`); irmãs desta fila: `kan-120-circle-flags-destinos`, `kan-121-aba-carteira`, `kan-122-contador-adultos-criancas`, `kan-123-email-invalido-convidar`
- ADRs relacionados: nenhum
- Issue: [KAN-128](https://mayahtripdev.atlassian.net/browse/KAN-128) · épico [KAN-7](https://mayahtripdev.atlassian.net/browse/KAN-7)
- Dependência: [KAN-129](https://mayahtripdev.atlassian.net/browse/KAN-129) (api-v2 — qualidade/completude dos dados do catálogo; **fora deste lote**)

## 1. Contexto

**Problema:** na tela de busca (toque em «Qual a curiosidade do momento?»), os cartões de resultado mostram dados incoerentes e blocos vazios.

**Fatos observados (staging, convidado, pt-BR, viewport 390×844):**

1. Notas com ponto decimal («5.0», «4.5», «0.0») enquanto outros contadores da UI usam vírgula e sufixo pt-BR («8,5 mil»).
2. Lugares sem avaliações mostram «0.0 (0)» em vez de «Sem avaliações».
3. Miniatura em branco quando `GET /v1/catalog/places/{id}/cover` devolve 404 (ex.: «Monumento ao Apóstolo São Paulo», «Lanchonete Central da Copa»), embora outros itens mostrem o ícone de categoria.
4. Linha secundária «Restaurante · —» quando a cidade vem vazia.
5. (Observado, **fora do Esperado/AC desta issue**) título truncado sem tooltip.

**Hipótese (não bloqueante):** formatação com `toStringAsFixed` sem `NumberFormat` da locale; fallback de imagem só quando `coverMediaId` é nulo, não quando o cover responde 404.

**Quem sente:** qualquer pessoa na busca (incl. convidado); primeira impressão dos resultados.

Evidências QA: `63-busca.png`; rede: `GET /v1/catalog/places` 200; covers 404 com `{"message":"Mídia não encontrada."}`.

## 2. Necessidade de negócio

Restaurar confiança na busca: cartões com nota legível na locale, estado claro sem avaliações, miniatura nunca vazia e linha secundária sem «· —» solto. Correção só no app; dados incompletos do catálogo ficam na KAN-129.

## 3. Objetivo e resultado observável

Nos cartões de resultado da busca em pt-BR: notas com vírgula (ex.: 4,5); lugares com `totalReviews=0` mostram «Sem avaliações»; capa 404 mostra ícone de categoria no bloco colorido; sem cidade, só a categoria (sem «·» nem «—»).

## 4. Usuários e permissões

| Persona/papel | O que pode fazer | Restrições |
| ------------- | ---------------- | ---------- |
| Convidado | Ver cartões da busca com formatação e fallback corretos | Mesmas restrições de `modo-convidado`; esta fatia não libera ações |
| Conta autenticada | Idem | Sem mudança de permissão |
| QA / Playwright | Validar AC-O com print em staging | Viewport 390×844 e desktop 1366×768 |

## 5. Escopo

### 5.1 Dentro do escopo

- **Somente app** (`mayahtrip-app`): formatação dos cartões de resultado da busca.
- Formatação numérica da **nota** pela locale da interface (pt-BR → vírgula).
- Estado **sem avaliações** quando `totalReviews=0` (texto «Sem avaliações» em pt-BR; equivalentes em en/es via `gen_l10n`).
- Fallback visual de miniatura quando a capa falha (404 / erro de carga): imagem genérica por categoria (`BUSINESS/07`, DESIGN — degradê + ícone), nunca bloco vazio.
- Linha «{categoria} · {cidade}»: omitir separador e placeholder quando a cidade estiver ausente/vazia → só «{categoria}».

### 5.2 Fora de escopo

- Qualidade/completude dos **dados do catálogo** (api-v2) — **KAN-129** (dependência; fora deste lote).
- Origem da localização (`lat`/`lng`) da busca.
- Tooltip / overflow do título truncado (citado no problema QA, **não** no Esperado nem nos AC-O).
- Alterar o contrato de `GET /v1/catalog/places` ou do endpoint de cover.
- Specs irmãs: `kan-120-circle-flags-destinos`, `kan-121-aba-carteira`, `kan-122-contador-adultos-criancas`, `kan-123-email-invalido-convidar`.

## 6. Comportamento esperado

1. Utilizador abre a busca e vê a lista de lugares (`GET /v1/catalog/places`).
2. Em cada cartão:
   - **Nota:** formatada com o separador decimal da locale ativa (pt-BR: `4,5`; não `4.5`).
   - **Sem avaliações:** se `totalReviews=0` (ou equivalente sem avaliações), exibe «Sem avaliações» em vez de «0.0 (0)» / «0,0 (0)».
   - **Miniatura:** se a imagem de capa carregar, mostra a capa; se a URL/cover falhar (incl. HTTP 404) ou não houver mídia, mostra o bloco colorido da categoria com o ícone (mesmo padrão de «lugar sem foto» em `07-busca.md`).
   - **Linha secundária:** se houver cidade, «{categoria} · {cidade}»; se cidade vazia/nula, só «{categoria}» (sem « · », sem «—»).
3. Demais elementos do cartão (nome, vídeos, seta) seguem `009-busca` / `07-busca.md` sem mudança nesta fatia.

## 7. Critérios de aceite

### Obrigatórios (AC-O)

- [ ] **AC-O1** — Dado a busca aberta em pt-BR, quando se observam os cartões, então as notas aparecem com vírgula (ex.: 4,5) e lugares sem avaliações mostram «Sem avaliações»; verificado por print; ambiente: staging `web.mayahtrip.com`, viewport 390×844, pt-BR.

- [ ] **AC-O2** — Dado um item cuja capa devolve 404, quando se observa a miniatura, então é mostrado o ícone de categoria sobre o bloco colorido, nunca um bloco vazio; verificado por print; ambiente: staging `web.mayahtrip.com`, viewport 390×844, pt-BR.

- [ ] **AC-O3** — Dado um item sem cidade, quando se observa a linha secundária, então só a categoria é mostrada (sem «·» solto nem «—»); verificado por print; ambiente: staging `web.mayahtrip.com`, viewport 390×844, pt-BR.

### Desejáveis (AC-D)

- não se aplica — a issue não define AC-D.

### Como validar (issue)

- Percorrer cada AC-O (PASS/FAIL + evidência); AC-D N/A.
- Aprovação só se todos os AC-O passarem.
- Ambientes: `web.mayahtrip.com` (390×844 e desktop 1366×768) e, quando houver build de loja, iOS/Android.

## 8. Premissas e decisões

| ID  | Tipo     | Descrição | Dono | Validação |
| --- | -------- | --------- | ---- | --------- |
| P-1 | premissa | O campo/contador de avaliações zero é detectável no payload do app (ex.: `totalReviews=0`); a UI não inventa nota quando não há avaliações. | api/app | contrato places + inspeção |
| P-2 | premissa | A imagem genérica por categoria já está descrita em `07-busca.md` / DESIGN; esta fatia reutiliza esse padrão no `errorBuilder`/falha de carga, não só quando o id de capa é nulo. | design | inspeção visual |
| D-1 | decisão | Escopo **só app**; correção de dados do catálogo é KAN-129 (dependência, fora do lote 2). | produto | issue KAN-128 / KAN-129 |
| D-2 | decisão | Tooltip do título truncado fica fora (não está no Esperado nem nos AC-O). | produto | issue |
| D-3 | decisão | Strings de UI via `gen_l10n` (pt-BR, en, es); sem emoji. | design system | ARB |
| D-4 | decisão | Texto pt-BR do estado sem avaliações: **«Sem avaliações»** (fechado). Equivalentes en/es via `gen_l10n` na implementação. | Jean (produto), 02/12/2026 | AC-O1 / ARB |

## 9. Impactos

| Área                   | Impacto |
| ---------------------- | ------- |
| Arquitetura/contratos  | nenhum no contrato da API; só consumo/UI |
| Dados                  | nenhum neste repo; dados ruins continuam até KAN-129 |
| UI/UX e acessibilidade | Formatação, texto sem avaliações, fallback de miniatura, linha secundária |
| Segurança              | nenhum |
| Observabilidade        | nenhum (404 de cover já ocorre; UI deixa de mostrar vazio) |

## 10. Plano de testes

- Widget/unitário: formatação de nota por locale; ramo `totalReviews=0` → «Sem avaliações»; linha secundária sem cidade; `errorBuilder`/falha de imagem → placeholder de categoria.
- Integração: não se aplica (API real permanece).
- Manual no frame 390×844: busca como convidado; itens com nota, sem avaliações, cover 404 e cidade vazia (AC-O1–O3). Desktop 1366×768: regressão conforme «Como validar».
- Casos de borda: coverMediaId presente mas 404; cidade string só espaços; locale en/es (separador decimal e string localizada).

## 11. Riscos e rollback

| Risco | Probabilidade | Impacto | Mitigação |
| ----- | ------------- | ------- | --------- |
| KAN-129 atrasar e QA ainda ver cidade/capa “erradas” nos dados | média | médio | AC desta fatia medem só UI; documentar dependência |
| Fallback só no nulo e não no 404 (regressão da causa atual) | média | alto | AC-O2 com item conhecido 404 |
| Locale errada no NumberFormat | baixa | médio | teste pt-BR + smoke en/es |

- Rollback: reverter o widget/formatador dos cartões da busca.
- Critério para abortar: regressão que esconde miniaturas válidas ou quebra a lista de resultados.

## 12. Perguntas em aberto

| Pergunta | Bloqueante? | Dono | Prazo |
| -------- | ----------- | ---- | ----- |
| Equivalentes en/es exactos para «Sem avaliações» (pt-BR já fechado por Jean)? | não | copy / produto | na implementação ARB |
| Com `totalReviews>0`, o sufixo «(n)» mantém o formato actual ou também passa por NumberFormat da locale? | não | produto | se o print QA pedir consistência |
| Título truncado precisa de tooltip numa task própria, ou fica aceitável? | não | QA / produto | fora desta issue |
| Placeholder de categoria: reutilizar o mesmo asset/widget das outras superfícies (página do lugar, etc.) ou só no cartão da busca? | não | Developer | na implementação |

## 13. Resultado

Na busca, os cartões mostram nota pela locale, «Sem avaliações» quando não há reviews, miniatura com fallback de categoria em 404 e categoria sem « · —» quando falta cidade — sem depender da KAN-129 para estes AC-O de UI.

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
