# [QA][app-v2] Renomear a aba «Viagens» da barra inferior para «Carteira» (KAN-121)

- Slug: `kan-121-aba-carteira`
- Status: `Em revisão: sem escopo de implementação`
- Data: 2026-12-02
- Última atualização: 2026-12-02
- Responsável: Developer MayahTrip
- Repositório: `mayahtrip-app`
- Docs relacionados: `.docs/PRD.md` (§Identidade / barra inferior), `.docs/BUSINESS/BUSINESS.md` (§Barra inferior), `.docs/BUSINESS/15-carteira-de-viagens.md`, `.docs/DESIGN_SYSTEM.md`, `.docs/QA.md`
- Specs relacionadas: `carteira` (`017-carteira.md`), `layout-carteira` (`079-layout-carteira.md`); irmãs desta fila: `kan-128-cartoes-resultado-busca`, `kan-120-circle-flags-destinos`, `kan-122-contador-adultos-criancas`, `kan-123-email-invalido-convidar`
- ADRs relacionados: nenhum
- Issue: [KAN-121](https://mayahtripdev.atlassian.net/browse/KAN-121) · épico [KAN-7](https://mayahtripdev.atlassian.net/browse/KAN-7)

## 0. Decisão de produto (02/12/2026, 10:45 — Jean)

A 4ª aba da barra inferior **continua** com o rótulo «Viagens» em **pt-BR**, **en** e **es**. O efeito visual / ecrã é de carteira («Carteira de viagens»), mas o **nome da aba não muda**.

Consequência: esta spec fica **sem escopo de implementação**. A [KAN-121](https://mayahtripdev.atlassian.net/browse/KAN-121) **volta ao orquestrador** para revisão (alinhamento docs vs. produto, ou fecho da issue).

## 1. Contexto

**Problema original (QA):** a barra inferior mostra Início · Explorar · + · **Viagens** · Perfil, enquanto PRD §Identidade, `BUSINESS.md` §Barra inferior e DESIGN definem Início · Explorar · + · **Carteira** · Perfil. O título do ecrã já é «Carteira de viagens».

**Decisão (Jean, 02/12/2026 10:45):** o rótulo da aba permanece «Viagens»; não há troca de nomenclatura na navegação. A divergência com BUSINESS/PRD fica para o orquestrador rever a documentação ou a issue — **não** para implementação neste lote.

Evidências QA (histórico): `31-guest-viagens.png`, `02-guest-after-click.png`.

## 2. Necessidade de negócio

não se aplica — decisão de produto remove a necessidade de implementar a troca de rótulo neste ciclo. A issue regressa ao orquestrador.

## 3. Objetivo e resultado observável

não se aplica à implementação. Estado desejado pós-decisão: a 4ª aba continua «Viagens» (pt-BR / en / es); nenhum commit de app é esperado desta spec.

## 4. Usuários e permissões

não se aplica — sem mudança de comportamento.

## 5. Escopo

### 5.1 Dentro do escopo

- nenhum item de implementação no `mayahtrip-app`.
- Registo da decisão: rótulo da 4ª aba = «Viagens» (pt-BR, en, es).
- Devolver a KAN-121 ao orquestrador para revisão.

### 5.2 Fora de escopo

- Troca do rótulo da 4ª aba para «Carteira» (ou equivalentes en/es).
- Qualquer alteração de ARB / `gen_l10n` da barra inferior.
- Mudar o título do ecrã («Carteira de viagens»).
- Ícone, ordem ou comportamento de navegação da barra.
- Specs irmãs: `kan-128-cartoes-resultado-busca`, `kan-120-circle-flags-destinos`, `kan-122-contador-adultos-criancas`, `kan-123-email-invalido-convidar`.

## 6. Comportamento esperado

não se aplica — sem implementação. Comportamento actual mantido: Início · Explorar · + · **Viagens** · Perfil.

## 7. Critérios de aceite

### Obrigatórios (AC-O)

- não se aplica — a troca de rótulo foi retirada do escopo pela decisão de produto; não há AC-O de implementação nesta spec.

### Desejáveis (AC-D)

- não se aplica.

### Como validar

- não se aplica a build de app. Validação desta fatia = decisão registada + KAN-121 devolvida ao orquestrador.

## 8. Premissas e decisões

| ID  | Tipo     | Descrição | Dono | Validação |
| --- | -------- | --------- | ---- | --------- |
| D-1 | decisão | O nome da 4ª aba **continua «Viagens»** em pt-BR, en e es; o efeito visual é de carteira, mas o nome não muda. | Jean (produto), 02/12/2026 10:45 | inspeção da barra / ARB actual |
| D-2 | decisão | Esta spec fica **sem escopo de implementação**; KAN-121 volta ao orquestrador para revisão. | Jean / orquestrador | status desta spec + Jira |
| D-3 | decisão | Título do ecrã («Carteira de viagens») não era alvo desta issue e permanece. | produto | issue original |

## 9. Impactos

| Área                   | Impacto |
| ---------------------- | ------- |
| Arquitetura/contratos  | nenhum |
| Dados                  | nenhum |
| UI/UX e acessibilidade | nenhum (rótulo inalterado) |
| Segurança              | nenhum |
| Observabilidade        | nenhum |
| Processo               | KAN-121 devolvida ao orquestrador; possível alinhamento futuro de BUSINESS/PRD |

## 10. Plano de testes

- não se aplica (sem implementação).

## 11. Riscos e rollback

| Risco | Probabilidade | Impacto | Mitigação |
| ----- | ------------- | ------- | --------- |
| Docs (BUSINESS/PRD) continuam a dizer «Carteira» na barra | alta | baixo–médio | orquestrador revê docs ou reabre issue com novo critério |
| QA reabre o achado sem ver a decisão | média | baixo | status e §0 desta spec |

- Rollback: não se aplica (nada implementado).
- Critério para abortar: não se aplica.

## 12. Perguntas em aberto

| Pergunta | Bloqueante? | Dono | Prazo |
| -------- | ----------- | ---- | ----- |
| Orquestrador atualiza BUSINESS/PRD para «Viagens» na barra, ou reabre a issue com outro critério? | não | orquestrador | na revisão da KAN-121 |
| Equivalentes en/es oficiais do rótulo actual «Viagens» precisam de glossário explícito? | não | copy / produto | se o orquestrador pedir |

## 13. Resultado

Spec sem implementação: a 4ª aba permanece «Viagens»; a KAN-121 volta ao orquestrador para revisão da divergência com a documentação.

## 14. Definition of Ready

- [x] Problema, usuário e valor claros
- [x] Escopo e fora de escopo explícitos (vazio de implementação)
- [x] Critérios de aceite: N/A por decisão de produto
- [x] Premissas com dono e validação
- [x] Impactos mapeados
- [x] Plano de testes: N/A
- [x] Riscos e rollback definidos
- [x] Sem pergunta bloqueante em aberto
- [ ] Spec revisada com `refine-spec`
- [ ] Aprovada pelo responsável
