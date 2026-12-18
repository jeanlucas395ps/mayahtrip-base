# 220 — KAN-173 rodada 4: «Comunidade», título do dia e distância entre paradas em en/es

- **Jira:** KAN-173 (retorno `qa-reprovado`, rodada 3 — comentário 11168)
- **Repo:** `mayahtrip-app` (branch `fix/kan-173-i18n-rodada-4`, aberta de `origin/stage`)

## Problema (QA 18/12 — comentário 11168)
1. **Explorar (en e es):** o cartão de um lugar sem categoria no catálogo («[QA] Lugar com nota») mostra «Comunidade». Esperado «Community» (en) e «Comunidad» (es).
2. **Viagem › Roteiro (en e es):** o título do dia mostra «Dia 1», enquanto os chips já mostram «Day 1» / «Día 1».
3. **Inglês:** a distância entre paradas sai com vírgula («25 min · 6,2 km»). Esperado «6.2 km».

## Causa
1. `LugaresRepositoryApi.sincronizarEmAltaDoFeed` grava no cache de lugares a categoria fixa `'Comunidade'`. Quando o post não traz `categoryName`, `ResumoLugarCard.de` usa essa categoria do cache e a mostra sem traduzir.
2. Com paradas, `RoteiroListaView` mostra `dia.titulo`, que o repositório/API grava como `'Dia ${i + 1}'` em português.
3. `formatarTrechoCarro` → `formatarDistanciaKm` troca o ponto por vírgula sempre, sem olhar o idioma.

## Solução
- Nova chave ARB `explorarCategoriaComunidade` (pt-BR/pt «Comunidade», en «Community», es «Comunidad»), com `flutter gen-l10n`. `ResumoLugarCard.texto` traduz a categoria quando ela é exatamente «Comunidade», usando o locale da tela. O valor gravado no cache não muda, então a Home («Em alta») não é afetada.
- `tituloDoDiaNoIdioma(titulo, l10n)`: se o título for o padrão `Dia N`, mostra `l10n.roteiroDiaN(N)`; títulos personalizados e «Dia livre» ficam como estão.
- `formatarDistanciaKm`, `formatarDistanciaComEspaco` e `formatarTrechoCarro` ganham `locale` opcional e usam `NumberFormat('0.0', locale)`. Sem locale, mantêm a vírgula. `distanciaEntreFormatada` repassa o locale, e a view passa `Localizations.localeOf(context)`.

## Critérios de aceite
- AC-O1 (en): Explorar mostra «Community»; o título do dia mostra «Day 1»; a distância mostra «6.2 km».
- AC-O2 (es): Explorar mostra «Comunidad»; o título do dia mostra «Día 1»; a distância mantém «6,2 km».
- pt-BR continua igual.

## Validação
- `test/ui/features/roteiro_lista/kan_173_rodada4_i18n_test.dart`: 10 testes (unitários e de widget, en e es) passando.
- Pastas explorar, roteiro_lista, inicio, data, adicionar_parada e roteiro_mapa: 570 passam e 6 falham. As 6 falhas estão em testes de repositório (`repositories_api_test`, `kan_174_convite_datas_pessoas_test`, `viagens_repository_api_test`) que esta mudança não toca.
- `flutter analyze`: sem erros.
