# KAN-180: Nota e kicker na capa da página do lugar

**Status:** implementada (stage) · **Task:** KAN-180 · **Repo:** mayahtrip-app · **Última atualização:** 05/12/2026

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

## Pendente
O nome acessível de salvar/compartilhar precisa de chaves novas em `lib/l10n`, que hoje está sob lock do Dev1 (KAN-166). Fica como AC-D para depois.

## Testes
`test/ui/features/pagina_do_lugar/kan_180_nota_capa_test.dart` (6 testes).
