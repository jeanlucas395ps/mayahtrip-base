# 180 — KAN-163: cartão de destino popular sem «5,8 mil vídeos» fixo

**Repo:** mayahtrip-app (nova_viagem, l10n)
**Branch:** feat/kan-163-popular-sem-videos

## Problema
No passo 1 do wizard («Para onde você vai?» → POPULARES AGORA) o primeiro cartão mostrava «Itália · 5,8 mil vídeos». O número vinha do protótipo; não existe feature de vídeos e `GET /v1/geography/cities/popular` não traz contagem.

## Decisão
O AC-O1 aceita omitir ou usar contagem da API. Não há contagem por destino na API, então o cartão mostra só o país (como os outros cartões). A contagem volta quando existir um número real.

## Mudanças
- `_CartaoPopular`: o subtítulo é sempre `cidade.pais`.
- Removida a chave `novaViagemMilVideos` (pt, pt_BR, en, es).
- Teste `kan_163_popular_sem_videos_test.dart`: sem «vídeos» nem «5,8» no passo 1.
- Alinhar o BUSINESS/14 (que cita «5,8 mil vídeos» como valor do protótipo) fica com a KAN-150.

## AC-O1
Passo 1 aberto → o cartão de Roma não mostra «5,8 mil vídeos».
