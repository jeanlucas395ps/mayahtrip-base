# 241 — KAN-417: Gravação de voz, confirmação e pré-preenchimento na criação de viagem (App V2)

## Contexto
Originado da discovery KAN-412 (aprovada em 21/12/2026, "Go em fases", épico KAN-414). Complementa o backend KAN-416 (`POST /v1/viagens/rascunho-por-voz`) implementando a experiência de Fase 1 (MVP) no `mayahtrip-app` (Flutter iOS, Android e Web): o usuário toca em **"Contar por voz"** no passo 1 da criação de viagem, grava até 90 s, vê "Entendendo sua viagem...", revisa/edita o rascunho extraído na tela de confirmação obrigatória e pré-preenche o fluxo guiado de 4 passos — nunca criando a viagem automaticamente.

## Arquitetura e Fluxo de UX
- **Entrada no Passo 1 (`NovaViagemWizard` / `_Passo1Destinos`):**
  - Botão **"Contar por voz"** com ícone Hugeicons `mic` ao lado do preenchimento manual de destinos.
- **Consentimento LGPD (1º uso):**
  - Persistido via `SharedPreferences` (`voz_consentimento_lgpd_v1`). Informa que o áudio é enviado para transcrição e descartado imediatamente, sem armazenamento permanente.
- **Gravação de áudio multiplataforma (`GravadorVozService` + pacote `record`):**
  - Abstração injetável (`GravadorVozPort`) para widget tests determinísticos e implementação real com `record` (M4A/AAC 16 kHz mono no mobile; WebM/Opus ou MP4/AAC na Web) e `permission_handler` (mobile).
  - Limite rígido de **90 s** (parada automática ao atingir 90 s), indicador de tempo + onda animada, dica com exemplo traduzido, botão parar e proteção contra áudio muito curto (< 1,5 s) ou vazio.
  - **AC-D1 (ciclo de vida):** `WidgetsBindingObserver` encerra a gravação com segurança ao pausar/minimizar/bloquear o app (`AppLifecycleState.paused` / `inactive`), sem exigir foreground service.
- **Envio ao backend (`ViagensApi.rascunhoPorVoz`):**
  - `POST /v1/viagens/rascunho-por-voz` via `ClienteHttpAutenticado.enviarMultipart` enviando `audio`, `language` (idioma atual da UI), `currentDate` (`YYYY-MM-DD`), `timezone` (IANA / offset) e `durationSeconds`.
  - Estado de carregamento **"Entendendo sua viagem..."**.
- **Tela obrigatória de confirmação e edição (`ConfirmacaoVozSheet`):**
  - Exibe a transcrição (editável/visível), cartão com os campos extraídos (destinos reconciliados, datas/duração, viajantes, orçamento, interesses) e **lacunas destacadas** (`camposFaltantes`).
  - Permite editar/remover destinos, ajustar datas/duração, adultos/crianças, orçamento e interesses antes de confirmar.
  - Ao confirmar, aplica o rascunho em `NovaViagemViewModel.aplicarRascunhoPorVoz(...)` e devolve o controle ao fluxo guiado de 4 passos pré-preenchido (usuário ainda revisa e salva normalmente).
- **Fallbacks amigáveis (AC-O3):**
  - Permissão negada, áudio muito curto/ruído, erro 413/422/429/503/rede ou baixa confiança (`< 0.5`): exibe mensagem amigável e botões para **Tentar novamente** ou **Preencher manualmente**, sem travar a tela.

## Permissões e Localização (AC-O4)
- **Android (`AndroidManifest.xml`):** adiciona `android.permission.RECORD_AUDIO` (sem foreground service).
- **iOS (`Info.plist` + `InfoPlist.strings` em `pt.lproj`, `pt-BR.lproj`, `en.lproj`, `es.lproj`):** atualiza `NSMicrophoneUsageDescription` com texto específico para criação de viagem por voz. **Não** adiciona `NSSpeechRecognitionUsageDescription`.
- **ARB / l10n:** todas as strings em `app_pt.arb`, `app_pt_BR.arb`, `app_en.arb` e `app_es.arb`.

## Testes
- Widget tests e unit tests em `test/ui/features/nova_viagem/kan_417_viagem_por_voz_test.dart` cobrindo AC-O1, AC-O2, AC-O3, AC-O4 e AC-D1, mais suíte existente de `nova_viagem` e `flutter analyze`.

