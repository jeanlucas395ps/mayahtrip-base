# KAN-180: Nota e kicker na capa da página do lugar

**Status:** implementada (stage) · **Task:** KAN-180 · **Repo:** mayahtrip-app · **Última atualização:** 05/12/2026 (retrabalho l10n)

## Contexto
Na capa da página do lugar sem avaliações, a nota aparecia como «★ 0.0 (0)», com ponto decimal mesmo em pt-BR. Sem cidade, o kicker ficava «PARQUE E NATUREZA ·». O botão voltar da capa não tinha nome acessível.

## Regras
- Sem avaliações (`semAvaliacoes` ou nota ≤ 0): mostra «Sem avaliações» (chave existente `buscaSemAvaliacoes`), sem estrela e sem «(0)».
- Com nota: `NumberFormat('#0.0', locale)` (pt-BR «4,6», en «4.6»).
- Kicker: junta categoria e cidade com « · », ignorando as partes vazias.
- Botão voltar da capa: tooltip/nome com `comumVoltar`.

## Critérios de aceite
- AC-O1: sem avaliações → «Sem avaliações», nunca «0.0».
- AC-O2: nota 4.6 em pt-BR → «4,6».
- AC-O3: sem cidade → kicker sem «·» solto.

## Testes
`test/ui/features/pagina_do_lugar/kan_180_nota_capa_test.dart` (9 testes).

## Retrabalho 05/12
O lock do Dev1 em `lib/l10n` foi liberado. Os botões salvar e compartilhar da capa ganharam nome acessível (tooltip), com chaves novas nos 4 ARB (pt, pt-BR, en, es):
- `lugarCapaSalvar`: Salvar / Save / Guardar
- `lugarCapaRemoverSalvo`: Remover dos salvos / Remove from saved / Quitar de guardados (quando o lugar já está salvo)
- `lugarCapaCompartilhar`: Compartilhar / Share / Compartir

O botão voltar já usava `comumVoltar`. Os testes do retrabalho cobrem os 3 idiomas.

## Retrabalho 05/12 (2) — AC-O2 com nota do feed (QA 10531)
- **Achado do QA:** lugares com nota no cartão do Explorar («4,4», «4,5») abriam a página com a capa «Sem avaliações», embora `GET /v1/catalog/places/{id}` devolva `averageRating`.
- **Causa:** o Explorar abria `PaginaDoLugarView(lugar: <cache do feed>)` sem `lugarId`/`api`. O cache do feed guarda o lugar provisório (nota 0, sem `totalReviews`) e, nesse modo, a página nunca pedia a ficha. A Home e a Busca já abriam com `lugarId`+`api`; só o Explorar não.
- **Correção (app):** o Explorar abre com `lugarId` + `lugarInicial` + `api` (quando o repositório é o da API). Enquanto a ficha chega, a capa não afirma «Sem avaliações» nem «0,0» (só se o lugar provisório não tem nota nem contagem). Se a ficha falhar, o comportamento anterior se mantém.
- **Teste de regressão:** `test/ui/features/pagina_do_lugar/kan_180_nota_do_feed_test.dart` — tocar o cartão do lugar no Explorar pede a ficha e a capa mostra «4,4» em pt-BR, sem «Sem avaliações» no meio.
- **Dependências:** nenhuma do lado da main. A nota/categoria no cartão do feed (KAN-164) só existe na stage; esta correção não depende dela.
