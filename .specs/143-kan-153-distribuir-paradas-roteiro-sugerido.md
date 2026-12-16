# [API][roteiro] Distribuir paradas do roteiro sugerido pelos dias e preencher horário/catálogo (KAN-153)

- Slug: `kan-153-distribuir-paradas-roteiro-sugerido`
- Status: `rascunho`
- Data: 2026-12-02
- Última atualização: 2026-12-02
- Responsável: Developer MayahTrip
- Repositório: `mayahtrip-backend` (módulo de geração de roteiro)
- Docs relacionados: `.docs/BUSINESS/14-nova-viagem.md`, `.docs/BUSINESS/17-roteiro-lista.md`, `.docs/ARCHITECTURE.md`, `.docs/QA.md`
- Specs relacionadas: irmã de exibição no app `kan-170-roteiro-zero-paradas-apos-geracao` (fora de escopo aqui); demais irmãs do lote: `kan-107-metadados-icones-robots-web`, `kan-154-mala-unsupported-clear`, `kan-149-i18n-residual-inicio-assistente`
- ADRs relacionados: nenhum
- Issue: [KAN-153](https://mayahtripdev.atlassian.net/browse/KAN-153) · lote [KAN-151](https://mayahtripdev.atlassian.net/browse/KAN-151)
- Dependência: nenhuma para a geração na API; a UI que consome o resultado é a KAN-170

## 1. Contexto

**Problema:** a geração de «Roteiro sugerido» na API não distribui correctamente as paradas pelos dias do período nem preenche de forma consistente vínculo ao catálogo (`placeId`) e horário (`startTime` ou `durationMinutes`) / ordem (`sortOrder`), desalinhada de `BUSINESS/14-nova-viagem.md`.

**Quem sente:** viajante que recebe dias vazios ou amontoados; app/QA que vê dados incompletos mesmo quando a geração «termina».

**Fatos (negócio — `BUSINESS/14`):**

- Resultado esperado: viagem com **1 dia por dia do período**, cidades distribuídas proporcionalmente entre os dias.
- Ritmo **Tranquilo** limita a **3** paradas por dia.
- Ritmo **Equilibrado** (padrão): ~4–5 paradas/dia (orientação de produto).
- Ritmo **Intenso**: ~6 paradas/dia (orientação de produto).
- Esta fatia é **backend**; a correcção de «0 paradas» por estado/polling no app é a KAN-170.

## 2. Necessidade de negócio

O «Roteiro sugerido» só cumpre a promessa do assistente se cada dia do período tiver paradas no ritmo escolhido, com ordem/horário e ligação ao catálogo quando a parada vem do catálogo.

## 3. Objetivo e resultado observável

1. Viagem de 4 dias, ritmo Equilibrado → cada dia 1–4 tem ≥ 1 parada, nenhum dia tem mais de 6, total ≤ 24.
2. Paradas do catálogo vêm com `placeId`; todas as paradas têm `sortOrder` e `startTime` **ou** `durationMinutes`.
3. Ritmo Tranquilo → nenhum dia passa de 3 paradas.
4. Paradas de outra cidade (ex. Cascais) em dia próprio ou como passeio de dia inteiro (AC-D1).

## 4. Usuários e permissões

| Persona/papel | O que pode fazer | Restrições |
| ------------- | ---------------- | ---------- |
| Dono que cria viagem com «Roteiro sugerido» | Receber itinerário persistido conforme ritmo/período | Viagens > 14 dias não geram roteiro automático (`BUSINESS/14`) — fora desta fatia se já bloqueado |
| App (cliente) | Ler itinerário gerado | Não altera distribuição nesta fatia |
| QA / Developer | Inspeccionar payload do itinerário pós-geração | Ambiente API HML/local com Vitest |

## 5. Escopo

### 5.1 Dentro do escopo

- `mayahtrip-backend`, módulo de geração de roteiro sugerido:
  - Criar/preencher **1 dia por dia do período**.
  - Distribuir cidades pelos dias (proporcionalmente, conforme `BUSINESS/14`).
  - Respeitar limites de ritmo: Tranquilo ≤ 3/dia; Equilibrado conforme AC-O1 (nenhum dia > 6; total ≤ 24 em 4 dias; cada dia ≥ 1); Intenso alinhado à orientação ~6 sem ultrapassar o que os AC fecharem (ver premissas).
  - Preencher `placeId` quando a parada vem do catálogo; `sortOrder` em todas; `startTime` ou `durationMinutes` em todas.
  - Tratar cidade secundária (ex. Cascais) como dia próprio ou passeio de dia inteiro (AC-D1).

### 5.2 Fora de escopo

- Exibição, polling ou contadores no app — **KAN-170** (`kan-170-roteiro-zero-paradas-apos-geracao`).
- Alterar o assistente de UI / passos 1–4.
- Conteúdo editorial das sugestões da Maya / mala (KAN-150 e afins).
- Specs irmãs: `kan-107-metadados-icones-robots-web`, `kan-154-mala-unsupported-clear`, `kan-149-i18n-residual-inicio-assistente`.
- Geração por «Roteiro da comunidade» ou «Começar do zero» (excepto se partilharem o mesmo pipeline de dias vazios — não expandir sem necessidade).

## 6. Comportamento esperado

1. Após «Criar viagem» com «Roteiro sugerido» e período de N dias, a API materializa N dias e distribui paradas conforme o ritmo.
2. **Equilibrado**, 4 dias: cada dia 1..4 tem pelo menos 1 parada; nenhum dia tem mais de 6; total de paradas ≤ 24.
3. **Tranquilo**: nenhum dia tem mais de 3 paradas.
4. Toda parada persistida tem `sortOrder` e (`startTime` **ou** `durationMinutes`).
5. Paradas provenientes do catálogo incluem `placeId` não nulo.
6. Destino extra (ex. Cascais numa viagem Lisboa+Cascais): as paradas dessa cidade ficam num dia próprio **ou** como passeio de dia inteiro (não misturadas de forma que viole a distribuição por cidade do negócio), conforme AC-D1.
7. O cliente pode ler o itinerário e obter esses campos sem pós-processamento de distribuição.

## 7. Critérios de aceite

### Obrigatórios (AC-O)

- [ ] **AC-O1** — Dado uma viagem de 4 dias com ritmo Equilibrado e geração de roteiro sugerido concluída, quando se lê o itinerário na API, então cada um dos dias 1–4 tem ≥ 1 parada, nenhum dia tem mais de 6 paradas e o total de paradas é ≤ 24; verificado por teste de domínio/integração + inspeção do payload; ambiente: API local/HML.

- [ ] **AC-O2** — Dado o itinerário gerado, quando se inspeccionam as paradas, então as do catálogo têm `placeId` e **todas** as paradas têm `sortOrder` e (`startTime` ou `durationMinutes`); verificado por asserções no teste de geração; ambiente: API local/HML.

- [ ] **AC-O3** — Dado ritmo Tranquilo, quando a geração conclui, então nenhum dia tem mais de 3 paradas; verificado por teste de geração; ambiente: API local/HML.

### Desejáveis (AC-D)

- [ ] **AC-D1** — Dado destinos que incluem outra cidade (ex. Cascais além da cidade principal), quando a geração conclui, então as paradas dessa cidade ficam em dia próprio ou como passeio de dia inteiro; verificado por fixture multi-cidade; ambiente: API local/HML.

## 8. Premissas e decisões

| ID  | Tipo     | Descrição | Dono | Validação |
| --- | -------- | --------- | ---- | --------- |
| P-1 | premissa | `BUSINESS/14` manda 1 dia/dia do período e cidades distribuídas; ritmos Tranquilo ≤ 3, Equilibrado ~4–5, Intenso ~6 | produto | doc + AC |
| P-2 | premissa | Os AC-O1/O3 do pedido prevalecem como métrica verificável do Equilibrado/Tranquilo nesta fatia (Equilibrado: ≥1 e ≤6/dia, total ≤24 em 4 dias) | pedido | AC-O1/O3 |
| P-3 | premissa | Nomes exactos dos campos no JSON seguem o contrato actual da API de itinerário (`placeId`, `sortOrder`, `startTime`, `durationMinutes`) | Developer | OpenAPI/código |
| D-1 | decisão | Exibição no app fora de escopo (KAN-170) | breakdown | specs irmãs |
| D-2 | decisão | Ordem do lote: após KAN-170 na fila de specs; implementação API independente da UI | Orquestrador | breakdown-specs |
| D-3 | decisão | Intenso ~6/dia permanece orientação de `BUSINESS/14`; sem AC-O dedicado no pedido — cobrir com teste de não regressão se o módulo já ramificar por ritmo, sem inventar teto extra | pedido + BUSINESS | testes do módulo |

## 9. Impactos

| Área                   | Impacto |
| ---------------------- | ------- |
| Arquitetura/contratos  | Saída do gerador de roteiro mais completa; contrato de leitura do app consome os mesmos campos |
| Dados                  | Dias/paradas persistidos com ordem, horário e `placeId` de catálogo |
| UI/UX e acessibilidade | Indireto (app KAN-170); esta fatia não altera Flutter |
| Segurança              | Geração só para viagem autorizada do utilizador |
| Observabilidade        | Logs de geração sem PII excessivo; falhas de catálogo rastreáveis |

## 10. Plano de testes

- Unitário / domínio (Vitest): fixtures 4 dias Equilibrado; Tranquilo; multi-cidade Cascais; asserts AC-O1–O3 e AC-D1.
- Integração: gerar viagem → `GET` itinerário → mesmos asserts.
- Manual no app: não bloqueia esta fatia (KAN-170); opcional smoke após ambas.
- Casos de borda: 1 dia; várias cidades; catálogo sem match (sem inventar `placeId` falso — ver perguntas).

## 11. Riscos e rollback

| Risco | Probabilidade | Impacto | Mitigação |
| ----- | ------------- | ------- | --------- |
| Geração lenta / timeout | média | médio | limites por ritmo já reduzem volume |
| Catálogo sem `placeId` para sugestão | média | médio | pergunta não bloqueante; não inventar ID |
| Conflito com jobs assíncronos existentes | média | alto | testes no módulo actual de geração |

- Rollback: reverter PR do backend / migration se houver.
- Critério para abortar: geração a criar dias a mais/a menos que o período ou a violar Tranquilo ≤ 3.

## 12. Perguntas em aberto

| Pergunta | Bloqueante? | Dono | Prazo |
| -------- | ----------- | ---- | ----- |
| Se o catálogo não tiver match, a parada entra sem `placeId` ou é omitida? (AC-O2 fala das do catálogo) | não | produto | na implementação |
| Equilibrado deve visar ~4–5/dia além do teto ≤ 6 do AC-O1? | não | produto | refine-spec |
| Critério exacto «passeio de dia inteiro» vs «dia próprio» para Cascais | não | produto | AC-D1 |

## 13. Resultado

A geração de roteiro sugerido na API distribui paradas pelos dias do período conforme o ritmo, com `sortOrder`, horário (`startTime` ou `durationMinutes`) e `placeId` quando a parada é do catálogo — verificável pelos AC-O1–O3.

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

## Retrabalho 05/12/2026 (QA 10400)

- **Bug:** com o app aberto as paradas eram gravadas em dobro.
- **Causa:** o POST generate com job ativo devolvia o mesmo `jobId`, mas o use case arrancava outra geração para esse job.
- **Regra:**
  - Resposta reaproveitada (job ativo ou mesma `Idempotency-Key`) nunca arranca nova geração.
  - Uma única geração por `jobId` por processo.
  - Backend PR #32, squash 63722f9.
