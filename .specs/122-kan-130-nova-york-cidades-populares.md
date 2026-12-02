# [QA][api-v2] Devolver «Nova York» em pt-BR nas cidades populares (KAN-130)

- Slug: `kan-130-nova-york-cidades-populares`
- Status: `rascunho`
- Data: 2026-12-02
- Última atualização: 2026-12-02
- Responsável: Developer MayahTrip
- Repositório: `mayahtrip-backend`
- Docs relacionados: `.docs/PRD.md` (idiomas pt-BR, en, es na API), `.docs/BUSINESS/14-nova-viagem.md` (Passo 1), `.docs/BUSINESS/35-idioma-e-moeda.md`, `.docs/QA.md`
- Specs relacionadas: `nova-viagem` (`016-nova-viagem.md`), `busca-cidade-passo1` (`109-busca-cidade-passo1.md`); irmãs do lote 2: `kan-128-cartoes-resultado-busca`, `kan-120-circle-flags-destinos`, `kan-121-aba-carteira`, `kan-122-contador-adultos-criancas`, `kan-123-email-invalido-convidar`
- ADRs relacionados: nenhum
- Issue: [KAN-130](https://mayahtripdev.atlassian.net/browse/KAN-130) · épico [KAN-7](https://mayahtripdev.atlassian.net/browse/KAN-7)

## 1. Contexto

**Problema:** com `idioma=pt-BR`, `GET /v1/geography/cities/popular` devolve «Roma», «Madri», «Londres» traduzidos, mas «New York» sem tradução. O app mostra «New York» no passo 1 do assistente.

**Fato (staging, sem token):** resposta 200 (~1,1 s); item com `cityId=1ca337e4-2895-5e5c-b367-684b39b27047`: `{"cityName":"New York","countryName":"Estados Unidos"}`.

**Esperado:** `cityName` «Nova York» (pt-BR), «Nueva York» (es), «New York» (en).

**Hipótese (não bloqueante):** falta a tradução pt-BR/es do nome na tabela/seed de nomes localizados (módulo geografia NestJS).

**Quem sente:** quem abre o passo 1 e vê a grade de populares; inconsistência de idioma num ecrã de destaque.

Evidência QA: `03-wizard-step1.png`.

## 2. Necessidade de negócio

Garantir nomes de cidades populares coerentes com o `idioma` pedido (pt-BR, en, es), alinhados à regra de três idiomas da API (`PRD` / `35-idioma-e-moeda`).

## 3. Objetivo e resultado observável

Em `GET /v1/geography/cities/popular`, o item de New York (`cityId` acima) devolve `cityName` «Nova York» | «Nueva York» | «New York» conforme `idioma=pt-BR` | `es` | `en`. As demais cidades populares/relevantes passam por auditoria pt-BR e es (sem regressão de nomes já traduzidos).

## 4. Usuários e permissões

| Persona/papel | O que pode fazer | Restrições |
| ------------- | ---------------- | ---------- |
| Cliente sem token (público) | Chamar `cities/popular?idioma=` | Endpoint público como hoje |
| App (passo 1) | Exibir `cityName` localizado | Não altera UI nesta fatia (só API) |
| QA | curl mascarado em staging | api-v2 staging |

## 5. Escopo

### 5.1 Dentro do escopo

- **Só api-v2** (`mayahtrip-backend`): tradução / nomes localizados de «New York».
- Auditoria das demais cidades **populares/relevantes** em **pt-BR** e **es** (completar lacunas encontradas no mesmo mecanismo de seed/tradução).
- Manter «New York» em `idioma=en`.
- Teste automatizado que valide as cidades populares nos 3 idiomas (sugestão da issue).

### 5.2 Fora de escopo

- **Busca por cidade** (`GET` de search / filtro do campo «Buscar cidade») — issue exclui.
- Alterações no app Flutter (só consome o `cityName` da API).
- Renomear países ou outros campos além do necessário para esta correção.
- Specs irmãs do lote 2 de app; KAN-121 permanece sem implementação.

## 6. Comportamento esperado

1. `GET /v1/geography/cities/popular?idioma=pt-BR` → item `cityId=1ca337e4-2895-5e5c-b367-684b39b27047` com `cityName` **«Nova York»**.
2. Mesma chamada com `idioma=es` → **«Nueva York»**; com `idioma=en` → **«New York»**.
3. Demais itens da lista popular: nomes em pt-BR/es auditados; lacunas corrigidas no seed/tabela de nomes localizados.
4. Contrato do endpoint (campos, paginação, ordem) não muda além do valor localizado de `cityName` (e nomes corrigidos na auditoria).

## 7. Critérios de aceite

### Obrigatórios (AC-O)

- [ ] **AC-O1** — Dado `idioma=pt-BR`, quando `GET /v1/geography/cities/popular`, então o item de New York tem `cityName` «Nova York»; verificado por curl mascarado; ambiente: api-v2 (staging).

- [ ] **AC-O2** — Dado `idioma=es` e `idioma=en`, quando a mesma chamada, então `cityName` é «Nueva York» e «New York» respetivamente; verificado por curl; ambiente: api-v2 (staging).

### Desejáveis (AC-D)

- não se aplica — a issue não define AC-D.

### Como validar (issue)

- Percorrer cada AC-O (PASS/FAIL + evidência); AC-D N/A.
- Aprovação só se todos os AC-O passarem.
- Ambientes citados na issue para AC-O: api-v2 staging (curl); a menção a web/viewports na issue aplica-se ao efeito no app após o deploy da API, mas a superfície desta task é **api-v2**.

## 8. Premissas e decisões

| ID  | Tipo     | Descrição | Dono | Validação |
| --- | -------- | --------- | ---- | --------- |
| P-1 | premissa | O `cityId` `1ca337e4-2895-5e5c-b367-684b39b27047` é o New York estável em staging/produção para esta correção. | api | curl / seed |
| P-2 | premissa | Idiomas oficiais da API: `pt-BR`, `en`, `es` (`PRD` / `35`). | produto | contrato |
| D-1 | decisão | Nomes canónicos fechados pela issue: «Nova York» / «Nueva York» / «New York». | produto | AC-O1/O2 |
| D-2 | decisão | Escopo só backend; busca por cidade fora. | produto | issue |
| D-3 | decisão | Auditoria cobre as demais populares/relevantes em pt-BR e es (não só NY). | produto | issue escopo |

## 9. Impactos

| Área                   | Impacto |
| ---------------------- | ------- |
| Arquitetura/contratos  | Valor de `cityName` localizado; path estável |
| Dados                  | Seed / tabela de nomes localizados (geografia) |
| UI/UX e acessibilidade | Indireto no passo 1 do app após deploy da API |
| Segurança              | nenhum (endpoint público inalterado em auth) |
| Observabilidade        | nenhum |

## 10. Plano de testes

- Unitário/integração API: popular com pt-BR / es / en → assert NY; suite que percorre a lista popular nos 3 idiomas (sugestão da issue).
- Manual: curl staging AC-O1 e AC-O2; smoke visual no passo 1 do app (opcional, pós-deploy).
- Casos de borda: `idioma` omitido ou inválido (comportamento actual do endpoint — ver pergunta); regressão Roma/Madri/Londres em pt-BR.

## 11. Riscos e rollback

| Risco | Probabilidade | Impacto | Mitigação |
| ----- | ------------- | ------- | --------- |
| Auditoria alterar nomes já aceites pelo produto | baixa | médio | diff só em lacunas (inglês residual) |
| Seed de staging ≠ produção | média | médio | aplicar migração/seed nos dois ambientes |

- Rollback: reverter seed/migração de nomes localizados.
- Critério para abortar: regressão em massa dos nomes já traduzidos.

## 12. Perguntas em aberto

| Pergunta | Bloqueante? | Dono | Prazo |
| -------- | ----------- | ---- | ----- |
| Lista exacta de «cidades populares/relevantes» a auditar (só o payload actual de `/popular`, ou também um conjunto fixo no seed)? | não | produto / api | na implementação |
| `countryName` de NY em en/es já está correcto, ou a auditoria deve cobrir países também? | não | produto | se o curl mostrar lacuna |
| Fallback quando `idioma` falta ou é inválido: default pt-BR ou en? | não | api | alinhar ao contrato actual |
| Há outras grafias a aceitar no seed (ex. «Nova Iorque») ou só «Nova York»? | não | produto | D-1 fecha «Nova York» |

## 13. Resultado

`GET /v1/geography/cities/popular` devolve New York localizado («Nova York» / «Nueva York» / «New York») e as restantes populares auditadas em pt-BR e es, sem tocar na busca por cidade.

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
