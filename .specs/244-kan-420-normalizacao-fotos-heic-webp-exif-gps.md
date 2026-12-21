# 244 — KAN-420: Normalização de uploads HEIC/WebP com remoção de EXIF GPS no pipeline de mídia

## Contexto
Originado da discovery KAN-413 (comentário Jira 11226, aprovada em 21/12/2026 — "Go em fases", épico KAN-415). Na Fase 1 da importação de fotos do iCloud (HEIC/Live Photos) e Google Fotos, a `api-v2` normaliza todas as imagens enviadas nos endpoints multipart de comunidade/mídia usando `sharp ^0.35`, removendo metadados EXIF sensíveis (GPS) por LGPD, gerando derivados WebP otimizados e aplicando limites rígidos de quantidade e tamanho.

## Contrato da API
Endpoints impactados (todos sob `AccessTokenGuard`, `multipart/form-data`):
1. **`POST /v1/media`** (campo `arquivo`, máx. 1 arquivo, máx. **15 MB** para foto / vídeo conforme teto)
   - Aceita fotos `image/jpeg`, `image/png`, `image/webp`, `image/heic`, `image/heif`, `image/heic-sequence` e vídeos `video/mp4`, `video/quicktime`, `video/webm`.
   - Para fotos: normaliza sempre via `sharp` (`.rotate()` preservando orientação, redimensionamento máximo **1920 px**, saída **`image/webp`** ≤ **1 MB**, **sem metadados EXIF/GPS**).
   - Resposta `201 Created`: `{ id, token, mime: "image/webp", width, height, byteSize, mediaType: "photo" }` (chave GCS `comunidade/pendentes/<userId>/<id>.webp`).
2. **`POST /v1/places/:id/reviews`** (campo `arquivos`, **1 a 10 arquivos**, foto máx. **15 MB** / vídeo máx. **50 MB**)
   - Valida quantidade (`<= 10`), MIME e tamanho de todos os arquivos e normaliza todas as fotos para `image/webp` sem EXIF GPS **antes** de gravar qualquer objeto no GCS (sem arquivos parciais em caso de rejeição).
3. **`POST /v1/posts/:id/media`** (campo `arquivo`, máx. 1 arquivo, máx. **15 MB**)
   - Passa a aplicar filtro Multer (`opcoesMulterReview`) e o mesmo pipeline de normalização WebP com `.rotate()` e remoção de EXIF GPS (incluindo suporte a HEIC/HEIF).
4. **`GET /v1/posts/:id/media/:mediaId?v=thumb|full`**
   - Derivados `thumb` (400 px) e `full` (1080 px) gerados em **`image/webp`** via `sharp(...).rotate().resize(...).webp({ quality: 80 })` sem EXIF residual, com `Cache-Control: public, max-age=86400`.

### Códigos de erro
- **`400 Bad Request`**: MIME/formato não suportado, imagem corrompida ou HEIC não decodificável, quantidade de arquivos > 10 (`LIMIT_FILE_COUNT` / `LIMIT_UNEXPECTED_FILE`), arquivo vazio ou dimensões/duração inválidas — sem gravar arquivos parciais no GCS.
- **`413 Payload Too Large`**: arquivo excede o teto do Multer (`LIMIT_FILE_SIZE`) — sem gravar no GCS.

## Arquitetura, Segurança e LGPD
- **Remoção obrigatória de EXIF GPS (AC-O1 / LGPD):** nenhum bypass de reencode para JPEG pequeno. Toda imagem passa por `sharp(bytes, { failOn: 'none' }).rotate().resize(...).webp(...)` sem `.keepExif()`, aplicando a rotação física da tag Orientation e descartando EXIF/GPS/XMP/IPTC.
- **Validação de formato real:** `sharp(...).metadata()` valida que `format` pertence a `{ jpeg, png, webp, heif }`. Arquivos com bytes falsificados (ex.: texto renomeado para `.jpg`) ou HEIC não suportado/corrompido são rejeitados com `400` controlado.
- **Atomicidade antes do GCS (AC-O2 / OWASP API4:2023):** validação de quantidade (`files: 10` no Multer e `MAX_MIDIAS_REVIEW = 10` no use-case), tamanho e normalização ocorrem antes de qualquer chamada a `armazenamento.guardar`.
- **Cache-Control no GCS (AC-D1):** `OpcoesDeArmazenamento` em `armazenamento.port.ts` ganha `cacheControl?: string`, repassado em `GcsArmazenamento.guardar` via `metadata: { cacheControl }`. Mídias imutáveis (UUID) de comunidade são gravadas com `public, max-age=31536000, immutable`, preservando documentos privados sem cache público.

## Testes
- `vitest` cobrindo: JPEG/PNG/WebP/HEIC com EXIF GPS -> saída WebP sem EXIF e orientação preservada (`sharp(buf).metadata()`); rejeição controlada (400) para formato inválido/corrompido/HEIC inválido sem gravar no GCS; limites de quantidade (>10) e tamanho (>15 MB / `LIMIT_FILE_SIZE` -> 413) sem arquivos parciais no GCS; derivados `thumb`/`full` em WebP; `metadata.cacheControl` no `GcsArmazenamento`.

