# KAN-96: Webhook da Asaas idempotente por evento e transacional

**Status:** implementada (stage) · **Task:** KAN-96 · **Repo:** mayahtrip-backend · **Última atualização:** 05/12/2026

## Contexto
`POST /webhooks/asaas` já validava o token em tempo constante, mas tinha cinco problemas:
1. Não deduplicava pelo id do evento: `provider_event_id` guardava o id do pagamento.
2. Não havia UNIQUE na tabela de eventos.
3. O INSERT e os UPDATEs rodavam sem transação.
4. O fallback marcava como pago «o pending mais recente» da assinatura.
5. `PAYMENT_PARTIALLY_REFUNDED` era tratado como estorno total.

## Regras
- **Chave de idempotência** (`chaveDoEvento`): o `id` do topo do corpo da Asaas (ex.: `evt_…`). Sem ele, usa `«evento»:«payment.id»`; sem nenhum dos dois, fica nula (só registra).
- **Transação:** INSERT do evento com `ON CONFLICT (provider, provider_event_id) … DO NOTHING RETURNING id`, seguido dos UPDATEs, tudo em `dados.transaction`.
  - Conflito (reenvio): 200 sem efeito.
  - Qualquer erro: rollback e 503 «Não foi possível processar o evento agora.», para a Asaas reenviar.
- **Pago:** só o pagamento `pending` com `provider_payment_id` igual ao `payment.id` do evento. O fallback vale só quando nenhum pagamento tem esse id e a assinatura tem exatamente um `pending` sem id de provedor.
- **Estorno:** `PAYMENT_REFUNDED` → `refunded`. `PAYMENT_PARTIALLY_REFUNDED` → só registra (efeito `estornoParcial`), sem mudar o estado.
- **Autenticação sem mudança:** sem header ou com token errado → 401, sem transação e sem gravar nada.
- **Migration** `1794852431610-WebhookAsaasIdempotenteKan96` (em `src/modules/admin/infrastructure/persistence/migrations/`, carregada pelo glob do `data-source.ts`):
  - Cria a coluna `provider_payment_id`.
  - Nas linhas antigas de webhook, move o id do pagamento para `provider_payment_id` e zera `provider_event_id`, para os reenvios antigos não quebrarem o índice.
  - Cria o índice único parcial `ux_subscription_events_provider_event (provider, provider_event_id) WHERE provider_event_id IS NOT NULL AND event_type <> 'checkout.created'`. O `checkout.created` continua guardando o id do pagamento, que o histórico lê.

## Critérios de aceite
- AC-O1: evt_X entregue duas vezes → 1 linha e uma única mudança de estado; o 2.º envio devolve 200.
- AC-O2: falha no 2.º UPDATE → rollback e 5xx.
- AC-O3: dois pending → só o do `payment.id` do evento vira paid.
- AC-O4: sem token ou com token errado → 401 sem gravar nada.

## Testes
- Unitários (banco falso): `asaas-webhook.controller.spec.ts` (17) e a spec da migration (2).
- Integração (Postgres real): `asaas-webhook.controller.integration.spec.ts`, cobrindo AC-O1 a AC-O4.
  - Roda com `npm run test:integration` no CI, com as migrations aplicadas.
  - Não foi executado no ambiente do Dev2 (sem `.env` e sem banco migrado).
