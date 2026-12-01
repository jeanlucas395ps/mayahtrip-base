# 0003 — Decisões do grill production-ready

- Status: aceito
- Data: 2026-11-30
- Registro vivo: `checklist-prod-ready/decisoes-grill-prod-ready.md`

## Decisão (resumo executável)

1. **Docs da viagem**: upload por qualquer participante; máx. 10/usuário/viagem; `is_shared` padrão false; privado = só autor vê/apaga; compartilhado = todos veem, apagam autor+dono+supremo.
2. **Avaliar parada**: nota + ≥1 mídia (foto/vídeo), ≤10 mídias, UX tipo Instagram; sempre pública; pergunta “marcar feita?” só se ainda não estiver (padrão sim).
3. **Geração**: ChatGPT → enriquecimento catálogo/Google progressivo via **SSE**; parcial vale; timeout 90s → `done_partial`; worker Kafka dedicado não bloqueia go-live.
4. **Comunidade (ciclo)**: posts + review + comentários/curtidas + bloquear/silenciar; menções/álbum/perfil privado fora.
5. **Storage**: GCS primário; Unsplash só 404; sem fotoAsset no logado.
6. **Asaas**: sandbox completo web→webhook→PRO→app→painel.
7. **Push**: FCM mínimo (token + convite/roteiro/gasto); preferências/web push fora.
8. **Offline**: leitura + fila de escrita (gasto/feito/mala); web = aviso claro.
9. **Painel**: saúde + filas + Maya sandbox + denúncias + Asaas; papéis granulares fora.
10. **Wiring**: logado sem mock; convidado mock explícito ok.

## Premissas (sem resposta explícita; contestáveis)

11. **Ingest/geografia**: capas manuais + GCS; sem ingest automático neste ciclo.
12. **Auth**: sem `codigoDev` em prod; Google por flag; forgot com e-mail real.
13. **Ops**: Swagger protegido/off em prod; backup Postgres+GCS; alertas health; TLS no edge.
