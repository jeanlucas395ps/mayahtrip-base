# KAN-174: Datas e pessoas no cartão de convite das Notificações

**Status:** implementada (stage) · **Task:** KAN-174 · **Repos:** mayahtrip-backend, mayahtrip-app · **Última atualização:** 05/12/2026

## Contexto
O cartão de convite mostrava « · 0 pessoas»: o payload de `trip.invite` só tinha `inviteId`, `tripId` e `tripTitle`, e o app preenchia `datas: ''` e `numPessoas: 0`.

## Regras
- Backend: `NotificacaoUseCase.publicarConviteViagem` lê da viagem `start_date`/`end_date` (YYYY-MM-DD) e conta os participantes ativos (`removed_at IS NULL`).
  - Grava no payload `startDate` e `endDate` (só quando a viagem tem as duas datas) e `participantCount` (quando > 0).
  - Vale para o consumer Kafka e para o backfill de convites pendentes.
  - É um retrato do momento do convite.
- App:
  - `formatarDatasConvite` → «15/01 – 18/01/2027» (ano nas duas pontas quando muda de ano).
  - `NotificacaoConvite.detalhe` junta só as partes presentes: «datas · N pessoas», «1 pessoa», só as datas, ou vazio.
  - A linha some quando o detalhe fica vazio, como nas notificações antigas sem esses campos.

## Critérios de aceite
- AC-O1: convite de viagem com datas e 3 participantes → datas + «3 pessoas».
- AC-O2: viagem sem datas → só «N pessoas», sem separador solto.

## Observação
As notificações já gravadas antes do deploy não têm os campos novos e mostram a linha vazia, sem «· 0 pessoas».

## Testes
- Backend: `notificacao.use-case.spec.ts` (3 novos).
- App: `test/data/repositories/kan_174_convite_datas_pessoas_test.dart` (5).
