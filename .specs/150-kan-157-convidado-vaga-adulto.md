# [Bug][api-v2] Convidado do wizard ocupa uma vaga de adulto (KAN-157)

- Slug: `kan-157-convidado-vaga-adulto`
- Status: `rascunho`
- Data: 2026-12-02
- Última atualização: 2026-12-02
- Responsável: Developer MayahTrip
- Repositório: `mayahtrip-backend` (app só se a contagem vier do cliente)
- Docs relacionados: `.docs/BUSINESS/14-nova-viagem.md`, `.docs/BUSINESS/21-gastos.md`, `.docs/BUSINESS/26-compartilhar-viagem-e-papeis.md`, `.docs/QA.md`
- Specs relacionadas: irmãs deste lote: `kan-155-moeda-viagem-alinhada`, `kan-159-em-alta-home-feed`, `kan-152-posts-placeid-uuid-v5`, `kan-156-destino-idioma-interface`; residual de nome/papel do convite → **KAN-158** (fora de escopo)
- ADRs relacionados: nenhum
- Issue: [KAN-157](https://mayahtripdev.atlassian.net/browse/KAN-157) · lote [KAN-151](https://mayahtripdev.atlassian.net/browse/KAN-151) · residual [KAN-158](https://mayahtripdev.atlassian.net/browse/KAN-158)
- Dependência: nenhuma

## 1. Contexto

**Problema:** no wizard, atalho **«Casal»** (2 adultos) + 1 e-mail de convidado → a viagem fica com `adultCount = 2` mas **3** participantes (dono, «Viajante 1», convidado). Gastos mostra «3 pessoas». O convite por e-mail é criado correctamente; o defeito é o **provisório extra**.

**Quem sente:** dono da viagem que convida no passo 3; quem vê a divisão de gastos.

**Fatos:**

1. `BUSINESS/14`: participantes = criador como Dono; demais adultos como Viajante supremo (nomes provisórios).
2. Passo 3: contadores Adultos / Crianças + campo opcional «E-mail de quem vai junto».
3. Comportamento esperado nesta fatia: o convidado **substitui** uma vaga de adulto provisória; não nasce «Viajante 1» a mais.
4. Fora de escopo: papel padrão do convite e o nome provisório derivado do e-mail (**KAN-158**).

## 2. Necessidade de negócio

«N pessoas» em Gastos e a lista de participantes têm de bater com o tamanho do grupo que a pessoa configurou. Um adulto fantasma distorce divisão e orçamento per capita.

## 3. Objetivo e resultado observável

1. 2 adultos + 1 convidado → `participants.length = 2` (+ crianças se houver), `adultCount = 2`; Gastos mostra «2 pessoas»; o convidado ocupa a vaga que seria do provisório.
2. 1 adulto + 2 convidados → `participants = 3` (dono + 2 convidados) e `adultCount` coerente.
3. App só altera se a contagem for enviada pelo cliente de forma incorrecta; a correcção principal é no backend ao materializar participantes.

## 4. Usuários e permissões

| Persona/papel | O que pode fazer | Restrições |
| ------------- | ---------------- | ---------- |
| Dono (cria viagem) | Definir adultos/crianças e e-mails no wizard | Contadores 1–10 adultos / 0–10 crianças |
| Convidado (e-mail) | Recebe convite (fluxo actual) | Papel/nome provisório = KAN-158 |
| QA | Criar viagem Casal+1 e-mail e 1 adulto+2 e-mails | HML/staging |

## 5. Escopo

### 5.1 Dentro do escopo

- **Backend:** ao criar a viagem a partir do wizard, materializar participantes adultos assim: **dono + convidados por e-mail preenchem as vagas de `adultCount`**; só criar nomes provisórios («Viajante N») para as vagas de adulto **ainda sem** convidado/e-mail.
- Garantir `participants.length` (adultos + crianças persistidas como participantes, se o modelo as tiver) coerente com `adultCount` (+ crianças).
- Gastos / resumo do grupo: «N pessoas» reflecte a contagem correcta (via API que a UI já usa).
- **App:** apenas se estiver a enviar `adultCount` / lista de participantes inconsistente — corrigir o payload; sem redesign do passo 3.

### 5.2 Fora de escopo

- Papel padrão do convite e nome provisório derivado do e-mail — **KAN-158**.
- A DEFINIR de `BUSINESS/14` sobre papel do convite e nomes dos participantes dos contadores (excepto a regra de contagem desta fatia).
- Specs irmãs: `kan-155-moeda-viagem-alinhada`, `kan-159-em-alta-home-feed`, `kan-152-posts-placeid-uuid-v5`, `kan-156-destino-idioma-interface`.
- Fluxo de aceitar/recusar convite além do necessário para existir o participante convidado.

## 6. Comportamento esperado

1. Wizard: **Casal** (2 adultos) + **1** e-mail → após criar: participantes adultos = **dono** + **convidado** (2); **não** existe «Viajante 1» extra; `adultCount = 2`; Gastos «**2** pessoas».
2. Wizard: **1 adulto** + **2** e-mails de convidado → participantes = **3** (dono + 2 convidados); `adultCount` coerente com 3 (ou com a regra: adultCount pedido ≥ número de pessoas adultas materializadas — ver P-1); sem provisórios fantasma.
3. Crianças: se `childCount > 0`, continuam a ser criadas conforme o modelo actual; não consomem vaga de adulto nem e-mail de convidado nesta fatia.
4. O convite por e-mail continua a ser criado (já funciona); só a contagem/provisórios mudam.

## 7. Critérios de aceite

### Obrigatórios (AC-O)

- [ ] **AC-O1** — Dado wizard com **2 adultos** + **1** convidado (e-mail), quando a viagem é criada, então `participants.length = 2` (+ crianças se houver), `adultCount = 2`, Gastos mostra «**2** pessoas», e o convidado **substitui** o provisório (não nasce «Viajante 1» extra); verificado por payload da viagem + UI Gastos; ambiente: HML/staging, 390×844.

- [ ] **AC-O2** — Dado wizard com **1 adulto** + **2** convidados (e-mails), quando a viagem é criada, então `participants` tem **3** entradas (dono + 2 convidados) e `adultCount` é coerente com essas 3 pessoas adultas; verificado por payload + testes API; ambiente: api-v2 HML/CI.

### Desejáveis (AC-D)

- não se aplica — o pedido não define AC-D para esta issue.

## 8. Premissas e decisões

| ID  | Tipo     | Descrição | Dono | Validação |
| --- | -------- | --------- | ---- | --------- |
| D-1 | decisão  | Convidado ocupa vaga de adulto; não cria provisório extra. | Pedido KAN-157 | AC-O1 |
| D-2 | decisão  | Papel padrão e nome derivado do e-mail ficam na KAN-158. | Pedido KAN-157 | fora de escopo |
| P-1 | premissa | Se o cliente enviar mais e-mails do que `adultCount`, a API alinha `adultCount` ao número real de adultos materializados (dono + convidados) **ou** rejeita com 4xx — preferir alinhar para não bloquear o AC-O2; documentar a escolha no PR. | Developer | AC-O2 |
| P-2 | premissa | App só muda se o bug estiver no payload enviado; senão, só backend. | Pedido KAN-157 | diff mínimo |

## 9. Impactos

| Área                   | Impacto |
| ---------------------- | ------- |
| Arquitetura/contratos  | Create trip: regra de materialização de participantes vs invites |
| Dados                  | Menos linhas de participante provisório; convites inalterados na criação |
| UI/UX e acessibilidade | «N pessoas» em Gastos correcto |
| Segurança              | não se aplica (mesma auth de create trip) |
| Observabilidade        | opcional: log adultCount vs participants.length na criação |

## 10. Plano de testes

- Unitário: factory/serviço de create trip — Casal+1 e-mail → 2 participantes; 1 adulto+2 e-mails → 3.
- E2e: POST create trip com invites; GET trip/participants; Gastos summary «N pessoas».
- Manual: wizard Casal + e-mail; abrir Gastos.
- Casos de borda: 2 adultos + 0 e-mails → dono + 1 provisório; crianças > 0 não alteram a regra de adultos.

## 11. Riscos e rollback

| Risco | Probabilidade | Impacto | Mitigação |
| ----- | ------------- | ------- | --------- |
| Convite criado sem slot de participante até aceitar | média | alta | AC exige convidado na lista (como hoje) **sem** provisório duplicado |
| App envia adultCount=2 e ainda monta 3 slots localmente | baixa | média | Verificar payload; corrigir app se necessário |

- Rollback: reverter commits backend/app desta fatia.
- Critério para abortar: modelo de dados impedir convidado pré-aceitação como participante — aí documentar estado «pending» sem provisório extra e alinhar AC com produto (não inventar papel KAN-158).

## 12. Perguntas em aberto

| Pergunta | Bloqueante? | Dono | Prazo |
| -------- | ----------- | ---- | ----- |
| Convidado pré-aceitação aparece na lista com e-mail ou label genérica? | não | Produto / KAN-158 | pós-merge |
| Mais e-mails que adultCount: expandir adultCount ou 4xx? | não | Developer | P-1 no PR |

## 13. Resultado

O convidado do wizard ocupa uma vaga de adulto: sem «Viajante N» fantasma; `participants` e «N pessoas» em Gastos batem com o grupo configurado.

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
