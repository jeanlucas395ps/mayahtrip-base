# 246 — KAN-421: Pickers nativos (iCloud/Google Fotos), conversão HEIC, fila com retry e opção Arquivos

## Contexto
Originado da discovery KAN-413 (comentário Jira 11226, aprovada em 21/12/2026 — "Go em fases", épico KAN-415) e dependente da KAN-420 (normalização HEIC/WebP + remoção de EXIF GPS no backend). Na Fase 1 do app (`mayahtrip-app`), o usuário escolhe fotos do iCloud Fotos (iOS via `PHPickerViewController`) e do Google Fotos (Android via Photo Picker com Cloud Media Provider) sem OAuth, sem permissões `READ_MEDIA_*` no Android, com indicador de preparo sob demanda, compressão/conversão HEIC->JPEG/WebP, fila de envio com progresso por item e retry individual, e opção secundária "Arquivos" (iCloud Drive / Google Drive).

## Escopo e Mudanças
1. **Permissões Android (AC-O1, alinhado a KAN-82):**
   - Remover `READ_MEDIA_IMAGES`, `READ_MEDIA_VIDEO` e `READ_EXTERNAL_STORAGE` de `android/app/src/main/AndroidManifest.xml` (o Android Photo Picker usado pelo `image_picker ^1.2.4` não requer essas permissões).
   - Manter `CAMERA` para captura direta.
2. **`GaleriaMidiaService` (AC-O1, AC-O2, AC-O3):**
   - `escolherFotosOuVideos`: usa `image_picker` (`pickMultipleMedia`, `maxWidth: 2048`, `maxHeight: 2048`, `imageQuality: 85`, `limit: limite`), com suporte a callback de progresso de leitura/preparo sob demanda (iCloud/Google Fotos nuvem), timeout amigável por item (ex.: 45 s) e tratamento de erro por item sem travar a UI.
   - `escolherDeArquivos`: nova opção secundária usando `file_picker ^11.0.3` (`FileType.custom` com extensões `jpg, jpeg, png, webp, heic, heif, mp4, mov, webm`, `allowMultiple: true`, `withData: true`), cobrindo iCloud Drive, Google Drive e arquivos locais (iOS/Android/Web) com o mesmo limite de quantidade, validação e compressão.
3. **Compressão e Fila de Upload com Progresso e Retry por Item (AC-O2):**
   - `comprimir_foto_envio_service.dart`: qualidade inicial `85`, `maxWidth/maxHeight <= 1920` (≤ 2048), alvo ≤ 1 MB; preserva fallback para enviar HEIC/WebP ao backend (KAN-420 normaliza com `sharp`) caso o decodificador Dart não suporte HEIC nativamente.
   - `FilaUploadMidiaService` / estado por item no `AvaliarParadaViewModel`: rastreia estado individual de cada mídia (`pendente`, `enviando`, `concluido`, `erro`), guarda `mediaId`/`token` já aceitos por `POST /v1/media` para **não reenviar** itens já concluídos e permite **retry individual** (ou reenvio apenas dos itens que falharam) em caso de falha de rede, `400` ou `413`.
4. **UX no Seletor e L10n (AC-O2, AC-O3, AC-D1):**
   - Na `TelaCapturaAoVivo` / `AvaliarParadaSheet`:
     - Botão secundário **"Arquivos"** (`MayahTripIconData.file`) ao lado de Galeria/Câmera.
     - Texto de ajuda curto: *"Suas fotos do iCloud e Google Fotos aparecem aqui"*.
     - Indicador **"Preparando fotos..."** durante o download sob demanda / leitura dos arquivos.
     - Na tela de publicação: progresso por item e botão **"Tentar novamente"** por item com falha.
   - Traduções nos 4 arquivos ARB (`app_pt.arb`, `app_pt_BR.arb`, `app_en.arb`, `app_es.arb`).

## Testes
- Unitários: `GaleriaMidiaService` (galeria nativa, opção Arquivos via `file_picker`, limite de 10, timeout amigável em download sob demanda), `comprimirFotoParaEnvio` (maxWidth ≤ 1920, ≤ 1 MB, fallback HEIC) e fila de upload com progresso por item e retry individual sem reenviar itens já enviados.
- Widget: `AvaliarParadaSheet` / `TelaCapturaAoVivo` exibindo botão Arquivos, texto de ajuda iCloud/Google Fotos, indicador "Preparando fotos...", progresso por item e retry individual.
- Verificação estática: `AndroidManifest.xml` sem `READ_MEDIA_IMAGES`/`READ_MEDIA_VIDEO`/`READ_EXTERNAL_STORAGE`, `flutter analyze` com 0 erros.

