# 0002 — Decisões de engenharia production-ready

- Status: aceito
- Data: 2026-11-30

## Contexto

Vários itens `A DEFINIR` em `TECH.md` e `BUSINESS/` bloqueavam implementação sem precisar de nova decisão de produto. O responsável aprovou fechar o que for decisão de engenharia, e três decisões de produto: histórico Maya por viagem (com várias sessões), contexto da viagem no prompt, e “Para você” baseado em buscas + viagens + gostos (atuais e próximas).

## Decisão

### Busca de lugar
1. POIs vêm do **Google Places** (nearby sem `q`, text search com `q`, bias de lat/lng). Sem key/billing: fallback OSM (digitação) ou catálogo local.
2. Cidades e países continuam em `geography` (Postgres).

### Kafka — nomes e contrato mínimo
| Tópico | Uso |
| --- | --- |
| `notification.trip_invite` | Convite de viagem (já em uso) |
| `catalog.place_upsert` | Ingestão/upsert de lugar (já em uso) |
| `itinerary.generation_requested` | Job de geração de roteiro (outbox → worker) |
| `notification.delivery_push` | Entrega push FCM |

Contrato mínimo do envelope: `{ "eventType": string, "entityId": string, "occurredAt": ISO-8601, "payload": object }`. Retentativa: 5 tentativas, backoff exponencial 1s→60s. Concorrência padrão do consumidor: 1 partição/grupo até escala exigir mais.

### Geração de roteiro
Caminho feliz preenche paradas do catálogo da cidade (`filledBy: catalog`) de forma síncrona na API. Worker Kafka dedicado consome a outbox quando existir; não inventa paradas.

### Maya
1. Modelo padrão: `gpt-4o-mini` (drawer) / `gpt-4o` (agente secundário), configuráveis no painel.
2. Cotas diárias: Free `MAYA_FREE_DAILY_LIMIT` (default 20), PRO `MAYA_PRO_DAILY_LIMIT` (default 1000). Estouro → HTTP 429.
3. Histórico: conversas gravadas com `trip_id` opcional; **várias sessões por viagem** são permitidas.
4. Contexto: ao conversar com `tripId`, o system prompt inclui título, datas, destinos e paradas resumidas da viagem (somente leitura).

### Feed “Para você”
Ranking por sinais do usuário (últimos 18 meses quando aplicável):
1. Cidades de viagens **atuais e próximas** (peso alto).
2. Cidades de viagens passadas e `user_visited_cities` (peso médio).
3. Lugares/categorias curtidos, salvos e paradas de roteiro (gostos).
4. Termos de busca recentes (`catalog.user_search_events`).
5. Desempate por engajamento recente do post.

Sem sinais suficientes: ordem cronológica (comportamento anterior).

### Push
Provedor: **Firebase Cloud Messaging (FCM)**. Credenciais: `FCM_PROJECT_ID`, `FCM_CLIENT_EMAIL`, `FCM_PRIVATE_KEY` (ou arquivo de service account). Sem credencial, entrega push permanece `pending` (ADR 0035).

### Storage
Dev: `UPLOADS_DIR`. Produção: GCS (`GCS_*`). Health distingue os dois.

### Mapa
App abre destino/rota no app de mapas do SO via `url_launcher` (Google Maps URL). Sem coords: toast/edge state, sem crash.

### Rate limit
Já em `RATE_LIMIT_*` / Throttler: por IP, janelas minuto/hora/dia. Contador no processo (Throttler in-memory); Redis para rate limit compartilhado fica para escala multi-réplica.

### Web
Framework: Angular (`mayahtrip-web`). Endereço público: `A DEFINIR` por ambiente.

## Alternativas consideradas

- Só cronológico no “Para você” até ML. Descartado: o produto pediu relevância com sinais já no Postgres.
- Uma conversa Maya por viagem. Descartado: produto pediu várias sessões.
- Worker Kafka obrigatório para geração. Descartado para o caminho feliz: API síncrona cobre; Kafka fica para escala/reprocessamento.

## Consequências

**Positivas**: TECH/BUSINESS deixam de bloquear Places, Maya, feed, Kafka, FCM, mapa e rate limit. App e backend podem fechar as fases 2.1, 3.6 e 5.1.

**Negativas**: ranking “Para você” é heurístico (não ML). Push ainda depende de credencial FCM no ambiente. Worker de geração Kafka continua opcional até o compose subir o consumidor.

## Referências

- `.docs/TECH/TECH.md` §10
- `.docs/BUSINESS/09-explorar-feed.md`, `27-maya.md`
- `mayahtrip-backend/adrs/0035-notificacao.md`, `0036-maya.md`, `0023-geracao.md`
- `mayahtrip-backend/.env.example`
