# [Bug][app-v2+api-v2] Alinhar moeda de Gastos, Roteiro, Compras, Home e Carteira com a moeda da viagem/usuário (KAN-155)

- Slug: `kan-155-moeda-viagem-alinhada`
- Status: `rascunho`
- Data: 2026-12-02
- Última atualização: 2026-12-02
- Responsável: Developer MayahTrip
- Repositório: `mayahtrip-app` · `mayahtrip-backend`
- Docs relacionados: `.docs/BUSINESS/35-idioma-e-moeda.md`, `.docs/BUSINESS/14-nova-viagem.md`, `.docs/BUSINESS/21-gastos.md`, `.docs/BUSINESS/17-roteiro-lista.md`, `.docs/BUSINESS/24-lista-de-compras.md`, `.docs/BUSINESS/05-inicio.md`, `.docs/BUSINESS/15-carteira-de-viagens.md`, `.docs/BUSINESS/22-novo-gasto.md`, `.docs/QA.md`
- Specs relacionadas: `idioma-moeda` (`040-…`); irmãs deste lote: `kan-159-em-alta-home-feed`, `kan-152-posts-placeid-uuid-v5`, `kan-156-destino-idioma-interface`, `kan-157-convidado-vaga-adulto`
- ADRs relacionados: nenhum
- Issue: [KAN-155](https://mayahtripdev.atlassian.net/browse/KAN-155) · lote [KAN-151](https://mayahtripdev.atlassian.net/browse/KAN-151)
- Dependência: nenhuma

## 1. Contexto

**Problema:** utilizador com preferência de moeda **EUR** cria uma viagem e vê o orçamento padrão «Moderado» do wizard em **BRL** (ex.: 4000), depois «R$ 0 de R$ 4.000» em Gastos / Compras / cartão da Home, enquanto o Roteiro mostra «€ 0 aprox.». Na API, `GET /expenses` devolve `currency = EUR` e `budgetCurrency = BRL`.

**Quem sente:** viajante com moeda de exibição ≠ BRL; QA a validar consistência monetária após criar viagem.

**Fatos:**

1. A preferência de moeda do perfil (ou «Minha localização») deve prevalecer (`BUSINESS/35`).
2. O wizard mantém o seletor/faixas de orçamento (decisão fechada: «Orçamento no wizard fica»).
3. Conversão cambial entre moedas **não** entra nesta fatia.
4. Hoje a viagem nasce com orçamento em BRL mesmo quando a moeda do utilizador é EUR; o app formata algumas superfícies com uma moeda e outras com outra.

## 2. Necessidade de negócio

Valores da mesma viagem têm de falar a mesma moeda. Misturar R$ e € no mesmo fluxo quebra confiança no orçamento e na leitura de Gastos / Roteiro / Compras / Home / Carteira.

## 3. Objetivo e resultado observável

1. Viagem nova herda a moeda do utilizador (ou a escolhida na viagem) no orçamento padrão e nos campos de moeda da API.
2. Gastos, Roteiro, Compras e o cartão da viagem na Home (e indicadores equivalentes na Carteira) formatam valores nessa mesma moeda.
3. No passo 4 do wizard, a moeda aparece ao lado do seletor de orçamento (AC-D1).

## 4. Usuários e permissões

| Persona/papel | O que pode fazer | Restrições |
| ------------- | ---------------- | ---------- |
| Conta com moeda de exibição EUR / BRL / outra suportada | Criar viagem e ver valores alinhados | Só moedas de exibição do produto (`BUSINESS/35`) |
| QA | Criar viagem com preferência EUR e BRL; inspeccionar API + UI | HML/staging, 390×844 |

## 5. Escopo

### 5.1 Dentro do escopo

- **Backend (`mayahtrip-backend`):** ao criar viagem / aplicar orçamento padrão do wizard, gravar o orçamento na **moeda do utilizador** (ou a escolhida na viagem, se o contrato já a expuser), de modo que `budgetCurrency` (e campos equivalentes) coincidam com a moeda usada em expenses/currency da viagem.
- **App (`mayahtrip-app`):** formatar Gastos, Roteiro («… aprox.»), Compras, cartão da Home e indicadores da Carteira com a moeda da viagem (não hardcoded BRL / R$).
- Passo 4 do wizard: mostrar a **moeda** ao lado do seletor de orçamento (AC-D1).
- Manter o seletor/faixas de orçamento no wizard («Orçamento no wizard fica»).

### 5.2 Fora de escopo

- Conversão cambial / câmbio do dia (`api.frankfurter.dev`, nota de `BUSINESS/35`).
- Redesign do wizard além de exibir a moeda junto ao orçamento.
- Specs irmãs deste lote: `kan-159-em-alta-home-feed`, `kan-152-posts-placeid-uuid-v5`, `kan-156-destino-idioma-interface`, `kan-157-convidado-vaga-adulto`.
- Editar orçamento depois da criação (`A DEFINIR` em `BUSINESS/21`).

## 6. Comportamento esperado

1. Utilizador com preferência **EUR** cria viagem nova com orçamento padrão «Moderado» → a API grava o orçamento em **EUR** (mesmo valor numérico da faixa; sem conversão nesta fatia) e `currency` / `budgetCurrency` (ou equivalente) ficam coerentes em EUR.
2. Nas telas Gastos («R$ 0 de R$ …» deixa de aparecer em BRL), Roteiro («€ … aprox.»), Compras e cartão da Home / Carteira, os símbolos e códigos usam **EUR**.
3. Utilizador com preferência **BRL** → todas essas superfícies usam **R$** / BRL.
4. Passo 4 do wizard: junto ao seletor de orçamento, a UI mostra a moeda activa (ex.: EUR ou símbolo € / código), para o utilizador ver em que moeda o valor está.
5. O app **não** inventa moeda por ecrã: formata com a moeda devolvida/associada à viagem.

## 7. Critérios de aceite

### Obrigatórios (AC-O)

- [ ] **AC-O1** — Dado utilizador com preferência **EUR** e uma viagem nova (orçamento padrão do wizard), quando abre Gastos, Roteiro, Compras e o cartão da viagem na Home, então todas usam a **mesma** moeda (**EUR**) e o orçamento está nessa moeda (sem «R$ …» misturado com «€ …»); verificado por inspeção UI 390×844 + payload (`GET /expenses` / viagem: `currency` e `budgetCurrency` coerentes em EUR); ambiente: HML/staging.

- [ ] **AC-O2** — Dado utilizador com preferência **BRL**, quando cria viagem e percorre as mesmas superfícies, então os valores aparecem em **R$** / BRL em Gastos, Roteiro, Compras, Home (cartão) e Carteira; verificado por inspeção UI + payload; ambiente: HML/staging.

### Desejáveis (AC-D)

- [ ] **AC-D1** — Dado o passo 4 do wizard de nova viagem, quando o utilizador vê o seletor de orçamento, então a **moeda** activa aparece ao lado desse seletor; verificado por print/inspeção; ambiente: staging, 390×844.

## 8. Premissas e decisões

| ID  | Tipo     | Descrição | Dono | Validação |
| --- | -------- | --------- | ---- | --------- |
| D-1 | decisão  | «Orçamento no wizard fica» — o seletor/faixas de orçamento no assistente permanecem; esta fatia alinha a **moeda**, não remove o orçamento do wizard. | Produto / pedido KAN-155 | AC-D1; secção 5 |
| D-2 | decisão  | Sem conversão cambial neste ticket: o valor numérico da faixa padrão aplica-se na moeda do utilizador/viagem. | Pedido KAN-155 | Fora de escopo |
| P-1 | premissa | A moeda de exibição do perfil (ou a escolhida na viagem, se existir no contrato) é a fonte da verdade para o orçamento padrão na criação. | Developer | Contrato create trip + perfil |
| P-2 | premissa | Carteira usa a mesma regra de formatação do cartão da Home para gastos/orçamento. | Developer | AC-O1/O2 |

## 9. Impactos

| Área                   | Impacto |
| ---------------------- | ------- |
| Arquitetura/contratos  | Create/GET trip e expenses: `budgetCurrency` alinhado à moeda do utilizador/viagem |
| Dados                  | Viagens novas; viagens antigas com BRL residual ficam fora do AC obrigatório salvo regressão óbvia |
| UI/UX e acessibilidade | Símbolos de moeda consistentes; passo 4 mostra moeda junto ao orçamento |
| Segurança              | não se aplica |
| Observabilidade        | opcional: log de moeda na criação da viagem |

## 10. Plano de testes

- Widget/unitário (app): formatação com EUR e BRL nas superfícies inventariadas.
- Unitário/e2e (API): criação de viagem com preferência EUR → `budgetCurrency` EUR; BRL → BRL.
- Manual 390×844: criar viagem EUR e BRL; percorrer Gastos, Roteiro, Compras, Home, Carteira; passo 4 do wizard.
- Casos de borda: preferência USD (se disponível no perfil) — mesma coerência; sem misturar códigos.

## 11. Riscos e rollback

| Risco | Probabilidade | Impacto | Mitigação |
| ----- | ------------- | ------- | --------- |
| App formata EUR mas API ainda grava BRL | média | alta | Corrigir ambos os lados; AC exige payload coerente |
| Valor «Moderado» parecer «errado» sem FX | baixa | média | Documentar D-2; FX fora de escopo |

- Rollback: reverter commits app/API desta fatia; viagens criadas entretanto podem ficar com moeda corrigida (aceitável).
- Critério para abortar: impossível obter moeda do utilizador no create trip sem contrato novo não documentado — registar pergunta; não inventar FX.

## 12. Perguntas em aberto

| Pergunta | Bloqueante? | Dono | Prazo |
| -------- | ----------- | ---- | ----- |
| Viagens já criadas com `budgetCurrency=BRL` e perfil EUR devem ser migradas? | não | Produto | pós-merge |
| O passo 4 deve permitir **trocar** a moeda da viagem ou só **mostrar** a do perfil? | não | Produto | pós-merge (AC-D1 pede aparecer) |

## 13. Resultado

Utilizador EUR ou BRL cria viagem e vê a **mesma** moeda no orçamento e em Gastos, Roteiro, Compras, Home e Carteira, com a moeda visível no passo 4 do wizard.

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
