# [Bug][app-v2] Aba Roteiro mostra «0 paradas» depois da geração (KAN-170)

- Slug: `kan-170-roteiro-zero-paradas-apos-geracao`
- Status: `rascunho`
- Data: 2026-12-02
- Última atualização: 2026-12-02
- Responsável: Developer MayahTrip
- Repositório: `mayahtrip-app`
- Docs relacionados: `.docs/BUSINESS/14-nova-viagem.md`, `.docs/BUSINESS/16-viagem-capa-e-abas.md`, `.docs/BUSINESS/17-roteiro-lista.md`, `.docs/BUSINESS/15-carteira-de-viagens.md`, `.docs/BUSINESS/05-inicio.md`, `.docs/QA.md`
- Specs relacionadas: irmã `kan-153-distribuir-paradas-roteiro-sugerido` (API/distribuição — causa distinta); demais irmãs do lote: `kan-107-metadados-icones-robots-web`, `kan-154-mala-unsupported-clear`, `kan-149-i18n-residual-inicio-assistente`
- ADRs relacionados: nenhum
- Issue: [KAN-170](https://mayahtripdev.atlassian.net/browse/KAN-170) · lote [KAN-151](https://mayahtripdev.atlassian.net/browse/KAN-151)
- Dependência: nenhuma para o bug de estado no app; a distribuição correcta das paradas pelos dias é da KAN-153 (fora de escopo aqui)

## 1. Contexto

**Problema:** depois de criar uma viagem com «Roteiro sugerido», a aba Roteiro mostra «0 paradas» / estado de dia livre mesmo quando o `GET` de itinerário da API já devolve paradas.

**Quem sente:** o viajante que acabou de gerar o roteiro e vê a viagem «vazia»; QA ao validar o fluxo de nova viagem.

**Fatos:**

- A causa a tratar nesta fatia está **no app** (polling / estado / mapeamento), **distinta** da KAN-153 (distribuição no backend).
- Superfícies afectadas incluem a lista do dia na aba Roteiro e o contador «N paradas» na Home e na Carteira (`BUSINESS/15`: «{datas} · N dias · N paradas»).
- Paradas podem existir na API **sem** `placeId`; o app deve mesmo assim listá-las.

**Hipótese (não inventar implementação):** o cliente não actualiza o estado após a geração (polling incompleto, cache local a zero, ou filtro que descarta paradas sem `placeId`).

## 2. Necessidade de negócio

O resultado da geração tem de ser visível na UI assim que a API tiver paradas; senão o produto parece ter falhado a montar o roteiro mesmo com dados no servidor.

## 3. Objetivo e resultado observável

1. Com `GET` de itinerário a devolver paradas, a lista do dia na aba Roteiro mostra as mesmas paradas (incluindo sem `placeId`).
2. Enquanto a geração está em andamento, a UI mostra estado «gerando» (não «Dia livre»); ao concluir, a lista preenche sozinha.
3. Home e Carteira mostram «N paradas» igual ao total devolvido pela API.
4. F5 / reabrir a viagem mantém as paradas (AC-D1).

## 4. Usuários e permissões

| Persona/papel | O que pode fazer | Restrições |
| ------------- | ---------------- | ---------- |
| Dono / viajante com acesso à viagem | Ver paradas após geração | Só viagens a que tem acesso |
| QA | Reproduzir com viagem «Roteiro sugerido» e inspeccionar API vs UI | HML / staging, 390×844 |

## 5. Escopo

### 5.1 Dentro do escopo

- `mayahtrip-app`: correcção de polling/estado/mapeamento da aba Roteiro e dos contadores «N paradas» na Home e Carteira para reflectirem o total da API após geração «Roteiro sugerido».
- Estado intermédio «gerando» (não confundir com dia livre / 0 paradas).
- Actualização automática da lista quando a geração conclui.
- Aceitar paradas **sem** `placeId` na lista do dia.

Caminhos prováveis (a confirmar no repo): `lib/ui/features/roteiro_lista/`, `lib/data/api/roteiro_api.dart`, `lib/ui/features/inicio/`, `lib/ui/features/carteira/`, ViewModels associados à criação/polling da viagem.

### 5.2 Fora de escopo

- Distribuir paradas pelos dias, ritmos, `sortOrder`/`startTime`/`placeId` no backend — **KAN-153** (`kan-153-distribuir-paradas-roteiro-sugerido`).
- Alterar o algoritmo de geração na API.
- Specs irmãs: `kan-107-metadados-icones-robots-web`, `kan-154-mala-unsupported-clear`, `kan-149-i18n-residual-inicio-assistente`.
- Redesign da aba Roteiro (`BUSINESS/17` além do necessário para mostrar as paradas / estado gerando).

## 6. Comportamento esperado

1. Viagem criada com «Roteiro sugerido» cujo `GET` de itinerário (contrato actual do app, referido na issue como `GET /itinerary`) devolve paradas → na aba Roteiro, a lista do dia mostra **as mesmas** paradas (mesma quantidade e identidade observável), mesmo sem `placeId`.
2. Enquanto a geração está em andamento → UI em estado «gerando» (copy/indicador existente ou localizado); **não** apresentar «Dia livre por enquanto» / «0 paradas» como se o dia estivesse vazio definitivo.
3. Quando a geração conclui e a API passa a devolver paradas → a lista preenche-se **sem** o utilizador ter de sair e voltar manualmente (polling/refresh automático).
4. Cartão da viagem na Home e na Carteira: texto «N paradas» com N = total de paradas da API para essa viagem.
5. Recarregar (F5 no web) ou fechar e reabrir a viagem → as paradas continuam visíveis (AC-D1).

## 7. Critérios de aceite

### Obrigatórios (AC-O)

- [ ] **AC-O1** — Dado uma viagem com «Roteiro sugerido» cujo `GET /itinerary` (contrato do app) devolve paradas, quando se abre a aba Roteiro, então a lista do dia mostra as mesmas paradas que a API (incluindo itens sem `placeId`); verificado por comparação API vs UI (print + payload); ambiente: HML/staging, 390×844.

- [ ] **AC-O2** — Dado uma geração de roteiro em andamento, quando o utilizador está na viagem/aba Roteiro, então a UI mostra estado «gerando» (não «Dia livre» / vazio definitivo) e, ao concluir a geração com paradas na API, a lista preenche-se sozinha; verificado por teste de ViewModel/widget de polling + observação manual; ambiente: HML/staging.

- [ ] **AC-O3** — Dado a mesma viagem com total T de paradas na API, quando se observa o cartão na Home e na Carteira, então ambos mostram «T paradas» (não «0 paradas»); verificado por inspeção UI vs API; ambiente: HML/staging, 390×844.

### Desejáveis (AC-D)

- [ ] **AC-D1** — Dado a viagem já com paradas visíveis, quando se faz F5 (web) ou se reabre a viagem, então as paradas mantêm-se na lista; verificado manualmente; ambiente: HML/staging.

## 8. Premissas e decisões

| ID  | Tipo     | Descrição | Dono | Validação |
| --- | -------- | --------- | ---- | --------- |
| P-1 | premissa | A causa a corrigir está no app (estado/polling/mapeamento), não na distribuição da API | issue KAN-170 | repro antes/depois no app |
| P-2 | premissa | O endpoint de leitura usado pelo app é o contrato actual de itinerário (`GET /itinerary` na linguagem da issue); path versionado exacto (`/v1/...`) confirma-se no código | Developer | `roteiro_api.dart` |
| D-1 | decisão | Paradas sem `placeId` entram na lista (não filtrar para zero) | pedido | AC-O1 |
| D-2 | decisão | Distribuição por dia / ritmo / horários ficam na KAN-153 | breakdown | fora de escopo |
| D-3 | decisão | Ordem do lote: após `kan-107-…`; antes de `kan-153-…` | Orquestrador | breakdown-specs |

## 9. Impactos

| Área                   | Impacto |
| ---------------------- | ------- |
| Arquitetura/contratos  | Cliente alinha estado ao contrato de itinerário já existente; sem mudar contrato da API nesta fatia |
| Dados                  | Só leitura/exibição; sem persistência nova no app |
| UI/UX e acessibilidade | Estado «gerando» vs dia livre; contadores Home/Carteira |
| Segurança              | Sem mudança de auth |
| Observabilidade        | Útil logar falhas de poll sem PII |

## 10. Plano de testes

- Widget/unitário: ViewModel de roteiro — mock API com paradas (com e sem `placeId`) → lista não vazia; estado «gerando» → depois «com paradas» sem acção do utilizador; contador Home/Carteira = total.
- Integração: não obrigatória se o repo não tiver harness HTTP para isto.
- Manual 390×844: criar viagem «Roteiro sugerido» → acompanhar geração → aba Roteiro + Home + Carteira.
- Casos de borda: paradas sem `placeId`; F5; reabrir viagem; geração lenta.

## 11. Riscos e rollback

| Risco | Probabilidade | Impacto | Mitigação |
| ----- | ------------- | ------- | --------- |
| Confundir com bug de distribuição (KAN-153) e «corrigir» API nesta fatia | média | médio | fora de escopo explícito |
| Polling agressivo | baixa | médio | intervalo alinhado ao padrão do app |
| Filtrar `placeId` null por engano | alta (causa actual?) | alto | AC-O1 |

- Rollback: reverter PR do app.
- Critério para abortar: regressão que esconde paradas válidas ou loop infinito de poll.

## 12. Perguntas em aberto

| Pergunta | Bloqueante? | Dono | Prazo |
| -------- | ----------- | ---- | ----- |
| Copy exacta do estado «gerando» (chave ARB existente vs nova)? | não | copy / Developer | na implementação |
| Path HTTP exacto versionado do itinerário no backend (`/v1/...`)? | não | Developer | ao abrir o cliente API |

## 13. Resultado

Após gerar «Roteiro sugerido», o app mostra estado «gerando» e depois as paradas devolvidas pela API na aba Roteiro e nos contadores da Home/Carteira — sem fingir «0 paradas» / dia livre quando há dados.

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

## Retrabalho 05/12/2026 (QA 10401)

- **AC-O1 (contagem app ≠ API):** a causa era a duplicação no backend (KAN-153, spec 143): um 2º POST generate com o app aberto arrancava outra geração no mesmo job. Corrigido no backend PR #32. O app não muda para este AC.
- **AC-O2 («Gerando…» não aparece):** contrato novo, aditivo:
  - `GET /v1/trips/{id}/itinerary` passa a trazer `generation: { jobId: string, status: 'running' } | null`.
  - Só conta um job `pending`/`processing` iniciado há menos de 20 minutos; um job preso não fica «Gerando» para sempre.
  - O app (`RoteiroApiLido.jobEmCurso`) guarda o `jobGeracaoId` no `carregarRoteiro` quando ainda não conhece job nem erro. A tela segue o SSE e mostra «Gerando…» em vez de «Dia livre», também com reload, POST externo ou outro dispositivo.
- **AC-O3:** sem mudança (passou no QA 10401).
