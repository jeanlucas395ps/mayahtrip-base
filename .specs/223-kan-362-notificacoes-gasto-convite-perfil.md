# 223 — KAN-362 (rodada 2): gasto (AC-O3), contagem de pessoas no convite (AC-O5) e perfil de participante (AC-O6)

## Contexto
Na validação QA (comentário 11185):
- AC-O3: notificação `expense.shared` exibia texto duplicado, `R$ 0 · você deve R$ 0` e não abria a aba Gastos.
- AC-O5: convite exibia `1 pessoa` apesar da viagem ter 3 adultos.
- AC-O6: tocar num participante em «Quem planeja junto» não abria o perfil.

## Correções
- **Backend (PR #108):**
  - `NotificacaoUseCase.resumoDaViagem`: conta todos os `trip_participants` com `removed_at IS NULL` excluindo apenas convites pendentes em `trip_invitations`, preservando a regra da KAN-174 e contando os adultos da viagem.
  - `ViagemPgRepositorio`: inclui `username` (via `LEFT JOIN identity.user_profiles`) em `participants[]`.
- **App:**
  - `NotificacaoGasto` / `NotificacoesRepository._deApi` / `_CartaoGasto`: lê `amount`, `currency` e `message` da API, formata com `formatarMoeda`, oculta «você deve» quando 0 e navega para `ViagemCapaView` com `abaInicial: AbaViagem.gastos`.
  - `CompartilharViagemSheet`: envolve avatar+nome do participante em `InkWell` para abrir `PerfilPublicoView` usando `participante.username`.
