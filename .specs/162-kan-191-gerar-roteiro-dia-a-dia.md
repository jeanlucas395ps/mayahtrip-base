# [Roteiro IA][api-v2] Gerar as atividades do roteiro dia a dia em dias corridos (KAN-191)

- Slug: `kan-191-gerar-roteiro-dia-a-dia`
- Status: `rascunho`
- Data: 2026-12-03
- Última atualização: 2026-12-03
- Responsável: Developer MayahTrip
- Repositório: `mayahtrip-backend`
- Docs relacionados: `.docs/BUSINESS/14-nova-viagem.md`, `.docs/BUSINESS/17-roteiro-lista.md`, `.docs/QA.md` §3 API
- Specs relacionadas: `kan-190-cliente-openai-itinerary-day` (`161-…`); irmãs ainda não gravadas: `kan-192-resolver-lugar-redis-bd-places`, `kan-193-sse-progresso-geracao`, `kan-194-app-geracao-dias-corridos`; relacionadas: `kan-153-distribuir-paradas-roteiro-sugerido` (`143-…`), `kan-170-roteiro-zero-paradas-apos-geracao` (`142-…`)
- ADRs relacionados: `mayahtrip-backend/adrs/0023-geracao.md`
- Issue: [KAN-191](https://mayahtripdev.atlassian.net/browse/KAN-191) · story [KAN-189](https://mayahtripdev.atlassian.net/browse/KAN-189) · épico [KAN-187](https://mayahtripdev.atlassian.net/browse/KAN-187)
- Dependência: `161-kan-190-cliente-openai-itinerary-day` (cliente `OpenAiCliente` e agente `itinerary_day`)

## 1. Contexto

**Problema:** a api-v2 ainda pede à OpenAI só uma lista de títulos (`sugerirTitulosComOpenAi`), sem horário, e paradas com `dayNumber` inválido caíam no dia 1 (causa provável do KAN-153). O PHP gera **um pedido por dia**, com `previous_days_summary` para não repetir lugares.

**Quem sente:** viajante PRO a gerar o roteiro; QA no mayahtrip-hml.

**Fatos:**

1. A regra do Jean é dias corridos (dia 1..N pelas datas); o modelo escolhe cidade e transição. **Não** se envia `day_distribution_hint` / `suggested_primary_destination` (PHP L428-450).
2. O cliente e o agente `itinerary_day` já existem (KAN-190).
3. Free = roteiro manual / catálogo; PRO = geração com IA.

## 2. Necessidade de negócio

P0 do Jean: o roteiro com IA em dias corridos é o núcleo do PRO. Sem geração dia a dia, as fatias de Places, SSE e UI não fecham.

## 3. Objetivo e resultado observável

1. `POST /v1/trips/:id/itinerary/generate` (PRO) cria N dias com datas consecutivas a partir de `start_date` e, para cada dia, chama o `OpenAiCliente` com o agente `itinerary_day`.
2. Cada dia válido fica com paradas com horário `HH:mm`, cidade e (quando o modelo decidir) transição entre cidades.
3. JSON em cerca ````json```` é aceite; JSON inválido marca **esse** dia com erro e a geração segue; o dia não fica vazio («Dia livre» ou catálogo).
4. O payload do dia N traz `previous_days_summary` com os títulos dos dias 1..N-1 e não repete esses títulos.

## 4. Usuários e permissões

| Persona/papel | O que pode fazer | Restrições |
| ------------- | ---------------- | ---------- |
| Conta PRO com permissão de editar a viagem | Gerar roteiro com IA | Viagem ≤ 14 dias (já existente) |
| Conta Free | Não usa o caminho de IA; permanece o fallback de catálogo/manual | — |
| QA | Testes unitários e, no hml, POST generate + GET | Sem imprimir segredos |

## 5. Escopo

### 5.1 Dentro do escopo

- Geração iterativa dia a dia no job já existente de `POST /v1/trips/:id/itinerary/generate`.
- Payload por dia (destinos ordenados, preferências, `previous_days_summary`, hints) **sem** dica fixa de distribuição por cidade.
- Schema da resposta com `city` por atividade e atividades de transição; validação (time, title, coordenadas, custo); persistência em `itinerary_stops` (`enrichment_status = skeleton`).
- GET do roteiro passa a expor `city` (e dados de transição/estilo) em cada parada.
- Fallback por dia: «Dia livre» (ou catálogo) para nenhum dia vazio; resumo do dia (mesmo em erro) entra no `previous_days_summary`.
- Hint desejável de «dia inteiro na Disneyland» (paridade com `buildDedicatedDisneylandDayHint`).
- Migration retrocompatível só com colunas anuláveis novas, se faltarem (cidade, estilo, dicas, localização da IA, erro do dia).

### 5.2 Fora de escopo

- Cliente OpenAI / seed do agente (KAN-190, já feito).
- Resolução Redis → BD → Google Places (KAN-192).
- Contrato SSE de progresso / `agent_missing` / stats no `done` (KAN-193).
- UI do app (KAN-194).
- Chat Maya (KAN-188).
- Streaming de tokens.
- Abrir `.env`, `Keys/`, tokens; merge na `main`; VPS; campo Priority.

## 6. Comportamento esperado

1. Dias: `day_number` 1..N e `date = start_date + (n-1)` quando há `start_date`.
2. Um pedido OpenAI por dia, via `OpenAiCliente` / `itinerary_day`. O utilizador traz JSON do dia e reforços (dia 1 / último dia); o system prompt vem do agente.
3. O modelo devolve cidade por atividade e, ao mudar de cidade, uma parada de transição (`style` transporte ou `type` transition, com origem, destino, modo e duração).
4. Itens inválidos são descartados e contabilizados. `place_id` enviado pela IA é ignorado.
5. Falha do dia após retries: o dia é marcado com erro, recebe fallback para não ficar vazio, e a geração continua.
6. Títulos já usados nos dias anteriores não são gravados de novo no dia corrente.

## 7. Critérios de aceite

### Obrigatórios (AC-O)

- [ ] **AC-O1** — Dado uma viagem PRO de 5 dias (2 destinos), quando chamo `POST /v1/trips/:id/itinerary/generate` e o job termina, então o GET tem 5 dias com datas consecutivas a partir de `start_date` e ≥ 3 paradas em **cada** dia, todas com horário `HH:mm`; verificado por JSON do GET (mascarado) + `SELECT count(*)` por `day_number`; ambiente: mayahtrip-hml local (stage).

- [ ] **AC-O2** — Dado a mesma viagem, quando olho as paradas, então cada uma tem `city` preenchida e há pelo menos 1 parada de transição entre as 2 cidades, escolhida pelo modelo (o prompt **não** contém `day_distribution_hint`); verificado por JSON do GET + log/teste do payload; ambiente: mayahtrip-hml local (stage).

- [ ] **AC-O3** — Dado um mock da OpenAI que devolve JSON dentro de ````json```` e outro que devolve texto inválido, quando a geração roda, então o 1.º é aceite e o 2.º marca aquele dia com erro sem derrubar os outros; verificado por teste unitário; ambiente: api-v2 / mayahtrip-hml local (stage).

- [ ] **AC-O4** — Dado o dia 2 já gerado, quando gero o dia 3, então o payload do dia 3 traz `previous_days_summary` com os títulos dos dias 1-2 e nenhuma parada do dia 3 repete título dos anteriores; verificado por teste unitário do payload; ambiente: api-v2 / mayahtrip-hml local (stage).

- [ ] **AC-O5** — Dado regressão KAN-153, quando gero uma viagem de 3 dias, então nenhum dia fica com todas as paradas e os outros vazios; verificado por GET / teste unitário; ambiente: mayahtrip-hml local (stage).

### Desejáveis (AC-D)

- [ ] **AC-D1** — Dado notes com «dia inteiro na Disneyland», quando gero 4 dias, então um dia inteiro é montado em torno dela (paridade com `buildDedicatedDisneylandDayHint`); verificado por GET / teste do hint no payload do dia alvo; ambiente: mayahtrip-hml local (stage).

## 8. Premissas e decisões

| ID  | Tipo     | Descrição | Dono | Validação |
| --- | -------- | --------- | ---- | --------- |
| D-1 | decisão  | Dias corridos; o ChatGPT define cidade e transição. Sem `day_distribution_hint`. | Jean / KAN-187 | Teste do payload |
| D-2 | decisão  | Fallback por dia: «Dia livre» (ou catálogo) para não haver dia vazio (espírito KAN-153/170). | KAN-191 | Teste AC-O3/O5 |
| P-1 | premissa | Notas do viajante, na api-v2, vêm de `travel.trips.description` e do `input_data` do job (interests/pace); não há ainda campo `roteiro_tipo` dedicado. | Developer | Revisão do payload |
| P-2 | premissa | Enrich Google (foto/endereço/place_id) é a KAN-192; aqui as paradas nascem `skeleton`. | KAN-191 | Fora de escopo |

## 9. Impactos

| Área                   | Impacto |
| ---------------------- | ------- |
| Arquitetura/contratos  | GET do roteiro ganha `city` (aditivo). Job PRO+IA fica `running` e preenche dia a dia |
| Dados                  | Colunas anuláveis novas em stops/days; migration compatível com a versão anterior |
| UI/UX e acessibilidade | nenhum nesta fatia (KAN-194) |
| Segurança              | Não logar o texto completo das notes nem a chave (só tamanhos / flags) |
| Observabilidade        | Log por dia (tentativa já no cliente); flag `temDayDistributionHint: false` |

## 10. Plano de testes

- Widget/unitário: parse ````json```` vs inválido (AC-O3); payload do dia 3 e títulos sem repetição (AC-O4); 3 dias sem concentrar paradas no dia 1 (AC-O5); hint Disneyland (AC-D1); payload sem `day_distribution_hint`.
- Integração/manual no hml: AC-O1 e AC-O2 com OpenAI real (cota).
- Casos de borda: Free continua no catálogo; dia com 0 itens válidos recebe «Dia livre»; viagem sem `start_date` cria dias sem data (já existia).

## 11. Riscos e rollback

| Risco | Probabilidade | Impacto | Mitigação |
| ----- | ------------- | ------- | --------- |
| O modelo ignora transições | média | AC-O2 falha no hml | Prompt reforça transição; teste unitário cobre o contrato do payload |
| Custo/latência de N chamadas | média | job mais longo | Um dia por vez, já no job de 90 s (timeout fino fica para KAN-193) |

- Rollback: reverter o PR na `stage` (não na `main`). `down` da migration só remove colunas novas se existirem e estiverem vazias o suficiente; preferir manter colunas anuláveis.
- Critério para abortar: credencial ou decisão do Jean; ambiguidade que mude AC.

## 12. Perguntas em aberto

| Pergunta | Bloqueante? | Dono | Prazo |
| -------- | ----------- | ---- | ----- |
| Campo dedicado de `roteiro_tipo` / horários de chegada na viagem? | não | Jean / orquestrador | ciclo seguinte |

## 13. Resultado

A geração PRO preenche os dias corridos, um pedido ChatGPT por dia, com cidade, transições escolhidas pelo modelo, fallback sem dias vazios e sem a distribuição fixa do PHP.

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
