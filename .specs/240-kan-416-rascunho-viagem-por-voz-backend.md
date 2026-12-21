# 240 — KAN-416: Endpoint de rascunho de viagem por voz (transcrição + extração JSON)

## Contexto
Originado da discovery KAN-412 (aprovada em 21/12/2026, "Go em fases", épico KAN-414). Na Fase 1 (MVP) da criação de viagem por voz, a `api-v2` recebe um áudio curto gravado no app, realiza a transcrição e extrai um rascunho estruturado em JSON para revisão/edição obrigatória no app — sem nunca criar a viagem diretamente no banco nem gravar o áudio em disco ou GCS.

## Contrato da API
- **Endpoint:** `POST /v1/viagens/rascunho-por-voz`
- **Autenticação:** `AccessTokenGuard` (Bearer JWT; `401` sem token válido)
- **Content-Type:** `multipart/form-data`
  - `audio` (arquivo obrigatório): `m4a`/`aac`, `webm`/`opus` ou `mp4`/`aac` (até **2 MB**, até **90 s**), armazenado exclusivamente em memória (`multer.memoryStorage()`).
  - `language` (opcional): hint de idioma da UI (`pt-BR`, `pt-PT`, `en`, `es`; padrão `pt-BR`).
  - `currentDate` (opcional): data atual do cliente (`YYYY-MM-DD`) para normalizar datas relativas.
  - `timezone` (opcional): fuso horário IANA (padrão `UTC`).
  - `durationSeconds` (opcional): duração informada pelo cliente em segundos (`<= 90`).
- **Resposta `200 OK`:**
  - `transcricao`: texto transcrito.
  - `idioma`: idioma usado/detectado.
  - `rascunho`: objeto validado por `class-validator` contendo `tituloSugerido`, `destinos` (reconciliados com `geografia`/`catalogo`: `nomeOriginal`, `nomeResolvido`, `cityId`, `countryId`, `countryName`, `countryIso2`, `reconciliado`, `arrivalDate`, `departureDate`), `dataInicio`, `dataFim`, `duracaoDias`, `numViajantes` (`adultos`, `criancas`), `tipoViagem`, `orcamento` (`valor`, `moeda`, `faixa`), `interesses`, `observacoes`, `camposFaltantes` e `confianca`.
  - `metricas`: `latenciaTotalMs`, `latenciaTranscricaoMs`, `latenciaExtracaoMs`, `custoEstimadoUsd`.
- **Códigos de erro:**
  - `400`: áudio ausente/vazio (`audio_required`), formato/MIME não suportado (`audio_format_unsupported`), duração > 90 s (`audio_duration_exceeded`), parâmetros inválidos.
  - `401`: não autenticado.
  - `413`: arquivo > 2 MB (`audio_too_large`).
  - `422`: áudio ininteligível / transcrição vazia (`audio_unintelligible`).
  - `429`: limite diário por usuário (20 requisições/dia) excedido (`voice_rate_limit_exceeded`).
  - `503`: falha/timeout/limite na OpenAI (`voice_transcription_unavailable` / `maya_unavailable`).

## Arquitetura e Segurança / LGPD
- **Memória apenas (AC-O2):** upload via `memoryStorage()`, sem gravar no GCS nem em disco; buffer zerado e descartado em `finally` imediatamente após a transcrição. Nenhuma dependência de `gcs-armazenamento.adapter`.
- **Logs limpos:** nenhum byte de áudio nem texto bruto de transcrição é logado.
- **Porta `TranscricaoPort` (`TRANSCRICAO`):** abstração no domínio do módulo `maya`, implementada por `OpenAiTranscricaoAdapter` (`gpt-4o-mini-transcribe`).
- **Extração estruturada:** reaproveita `OpenAiCliente` (`gpt-4o-mini`, `response_format: json_object`) e valida o payload via `class-validator`.
- **Reconciliação de destinos:** cruza nomes transcritos com `GeografiaRepositorio.buscarDestinos` e fallback em `CatalogoRepositorio.buscarEntidadesGeograficas`.
- **Rate limit (AC-O3):** porta `LimiteVozPort` (`20` requisições/dia por `contaId`) via Redis (`mayahtrip:voz:limite:<contaId>:<YYYY-MM-DD>`) com fallback em memória; verificado antes de invocar a OpenAI.
- **Métricas (AC-D1):** `MetricasMayaVozService` registra log estruturado de latência, tokens e custo estimado em USD.

## Testes
- Unitários e de controller/use-case com `vitest` cobrindo AC-O1, AC-O2, AC-O3 e AC-D1 (MIME/extensão, > 2 MB, > 90 s, 401, 429 sem chamar OpenAI, descarte de buffer sem GCS, extração JSON em pt/en/es, reconciliação de destinos, erros/timeout OpenAI e métricas).

