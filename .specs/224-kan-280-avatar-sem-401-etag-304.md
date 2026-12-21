# Spec 224 — KAN-280 (rodada 2): Avatar sem 401 pós-login e ETag/304 em avatar e capa

## Contexto
Na 1ª validação do QA (comentário 11181), dois critérios falharam:
- **AC-O1:** o primeiro \`GET /v1/me/profile/avatar\` após login saía sem \`Authorization\` e retornava \`401\`. No \`PerfilView\`, \`_Avatar\`, \`_PreviewFotoPerfilDialog\` e \`_AvatarEdicao\` chamavam \`Image.network\` antes do \`_tokenCapa\` assíncrono resolver.
- **AC-O8:** \`/me/profile/avatar\`, \`/me/profile/cover\`, \`/profiles/:username/avatar\`, \`/profiles/:username/cover\` e \`/profiles/covers/defaults/:id\` devolviam \`Cache-Control\`, mas não enviavam \`ETag\` nem respondiam \`304 Not Modified\` em \`If-None-Match\`.

## Alterações
1. **App (\`mayahtrip-app\`):**
   - \`_Avatar\`, \`_PreviewFotoPerfilDialog\` (\`perfil_view.dart\`) e \`_AvatarEdicao\` (\`editar_perfil_sheet.dart\`) só instanciam \`Image.network\` para URLs autenticadas quando \`authToken\` está disponível; antes disso exibem o placeholder SVG, eliminando o 401 no 1º frame pós-login.
   - Cobertura de widget test em \`test/ui/core/kan_280_foto_capa_perfil_test.dart\`.
2. **Backend (\`mayahtrip-backend\`):**
   - \`MeuPerfilController\` e \`PerfilPublicoController\` (\`perfil.controller.ts\`) passam a usar \`responderCapa\` (\`src/common/http/capa-http.ts\`), enviando \`ETag\` forte (SHA-256 dos bytes), mantendo \`Cache-Control\` (\`private, max-age=300\` e \`public, max-age=3600\`) e respondendo \`304 Not Modified\` quando \`If-None-Match\` coincide.
   - Cobertura em \`perfil.controller.spec.ts\`.
