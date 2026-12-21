# 235 — KAN-314: Pluralização de 0 curtidas no card «Em alta na semana» (AC-O4)

- **Card Jira:** KAN-314 (2ª reprovação QA — comentário 11254)
- **Branch base:** `stage` (dependência de PRs recentes em `stage`)
- **PR App:** https://github.com/jeanlucas395ps/mayahtrip-app/pull/$APP_PR

## Causa raiz
Nas regras CLDR do pacote `intl` para `pt` e `pt_BR`, `0` mapeia para a categoria plural `one`. Como `emAltaKicker` e `emAltaKickerSemCidade` nos arquivos `.arb` definiam apenas `=1{1 curtida} other{{count} curtidas}` (sem `=0`), o código gerado por `flutter gen-l10n` usava `one: '1 curtida'` sem ramo `zero:`, exibindo «LISBOA · 1 CURTIDA» para posts com `likeCount=0`.

## Solução
- `mayahtrip-app/lib/l10n/app_{pt_BR,pt,en,es}.arb`: adiciona `=0{0 curtidas}` (e equivalentes em `en`/`es`) em `emAltaKicker` e `emAltaKickerSemCidade`, seguido de `flutter gen-l10n`.
- `mayahtrip-app/test/ui/features/inicio/kan_314_em_alta_zero_curtidas_test.dart`: teste TDD cobrindo `likeCount = 0, 1, 2` nos 4 idiomas.

## Critérios cobertos
- **AC-O4:** Post com `likeCount=0` em `GET /v1/feed?aba=em-alta` exibe «LISBOA · 0 CURTIDAS» na Home, nunca «1 CURTIDA».
