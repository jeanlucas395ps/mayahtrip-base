# 226 — KAN-405: Correção do login social (Google e Apple)

- **Task Jira:** KAN-405 (épico KAN-404; relacionadas: KAN-261, KAN-53)
- **Repos:** `mayahtrip-backend` (`api-v2`), `mayahtrip-app` (`app-v2`)
- **Data:** 21/12/2026

## Causas raiz diagnosticadas

1. **Google Sign-In na Web (`web.mayahtrip.com`):**
   - `GoogleAuthConfig.criarGoogleSignIn()` passava `serverClientId` também na Web, o que dispara `AssertionError` no `google_sign_in_web`.
   - `SignInViewModel.entrarComGoogle()` chamava `google.signIn()` (fluxo OAuth2 implicit no `google_sign_in_web`), que tenta acessar `people.googleapis.com` (bloqueado pelo CSP de `web.mayahtrip.com`) e não retorna `idToken`, resultando em `ErroSignIn.googleTokenIndisponivel`.
2. **Google Sign-In no iOS (`com.techmayahtrip.app`):**
   - `GoogleAuthConfig.iosClientId` usava o client ID legado (`...ipqudj67v7ne7216p94nb2luvm8incnc`), divergente de `GIDClientID` e `CFBundleURLSchemes` em `ios/Runner/Info.plist` (`...gc1soapptjm6mmv95rn7h2ahde1ncfqc`, bundle TestFlight `com.techmayahtrip.app`).
3. **Backend (`api-v2`):**
   - `GoogleValidadorTokenAdapter` não aceitava `GOOGLE_WEB_CLIENT_ID` nem listas separadas por vírgula, aceitava tokens mesmo com audiência vazia (falha OWASP ASVS V2/V3), não validava `iss`, não aceitava fallback de `access_token` e `POST /v1/auth/google` não vinculava convites pendentes.
   - `AppleValidadorTokenAdapter` não recarregava o JWKS em cache miss de `kid` (rotação de chaves Apple).
   - Em produção (`https://api-v2.mayahtrip.com/v1/auth/apple`), a API retorna hoje `403 SIGN_IN_DISABLED` por ausência de `APPLE_CLIENT_ID`/`APPLE_SIGN_IN_ENABLED` no ambiente da VPS.
4. **Tratamento de erros e cancelamento no App:**
   - `AuthApi._json` não preservava `code` em `AuthApiException`, fazendo `403 SIGN_IN_DISABLED` cair em «Confirme sua conta pelo e-mail».
   - Cancelamento de popup Google na Web disparava erro em vez de retorno silencioso, e `googleGenerico` exibia exceções técnicas cruas.

## Mudanças implementadas

### `mayahtrip-backend`
- `GoogleValidadorTokenAdapter`: exige ao menos uma audiência configurada (`GOOGLE_CLIENT_ID`, `GOOGLE_WEB_CLIENT_ID`, `GOOGLE_IOS_CLIENT_ID`, `GOOGLE_ANDROID_CLIENT_ID`, com suporte a listas separadas por vírgula), valida `iss` em `id_token`, suporta fallback seguro `tipoToken: 'access_token'` (via `tokeninfo?access_token=...` + `userinfo`) e emite logs estruturados `reason=...` sem vazar tokens.
- `EntrarComGoogleUseCase` + `AuthController.google`: aceita `GOOGLE_WEB_CLIENT_ID`, repassa `tipoToken` opcional e vincula convites pendentes do e-mail após autenticar.
- `AppleValidadorTokenAdapter`: recarrega o JWKS da Apple automaticamente quando um `kid` não está no cache (com cooldown de 60s) e emite logs estruturados `reason=...` sem vazar tokens.
- `.env.example`: documenta `GOOGLE_WEB_CLIENT_ID` e lista separada por vírgula em `GOOGLE_IOS_CLIENT_ID`.

### `mayahtrip-app`
- `GoogleAuthConfig`: alinha `iosClientId` ao `GIDClientID`/`CFBundleURLSchemes` do `Info.plist` (`com.techmayahtrip.app`) e define `serverClientId: null` na Web.
- Fluxo GIS Web (`google_web_button_web.dart` + `SignInView` + `SignInStartStep` + `SignInViewModel.prepararGoogleWeb` / `entrarComContaGoogle`): na Web, inicializa o GIS após o primeiro frame (preservando o LCP da KAN-138), renderiza `google_sign_in_web.renderButton` (100% compatível com o CSP `accounts.google.com/gsi/`, sem `people.googleapis.com`) e autentica com o `idToken` recebido em `onCurrentUserChanged`.
- `AuthApi`: preserva `code` em `AuthApiException` e aceita `tipoToken` opcional em `google()`.
- `SignInViewModel`: fallback `access_token`, vínculo de convite no login Google, cancelamento silencioso no Google/Apple, mapeamento de `403 SIGN_IN_DISABLED` / `401` da Apple para `appleIndisponivel` e remoção de exceções técnicas cruas da UI.

## Pré-requisitos de ambiente (VPS / Consoles — sem segredos no repo)
- VPS (`api-v2`): configurar `APPLE_SIGN_IN_ENABLED=true`, `APPLE_CLIENT_ID=com.techmayahtrip.app`, `APPLE_TEAM_ID`, `APPLE_KEY_ID`, `APPLE_PRIVATE_KEY` e garantir `GOOGLE_IOS_CLIENT_ID` contendo `1030099850351-gc1soapptjm6mmv95rn7h2ahde1ncfqc.apps.googleusercontent.com`.
- Google Cloud Console: garantir `https://web.mayahtrip.com` em *Authorized JavaScript origins* do client web e SHA-1/SHA-256 de debug/release do pacote `com.mayahtrip.app` no client Android.
