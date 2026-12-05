# KAN-183: Aviso de sem conexão no lugar da exceção técnica

**Status:** implementada (stage) · **Task:** KAN-183 · **Repo:** mayahtrip-app · **Última atualização:** 05/12/2026

## Contexto
Sem rede, as telas que sincronizam com a API mostravam `e.toString()` cru, por exemplo «ClientException: Failed to fetch, uri=…», na Busca, em Gastos, na Mala e na Lista de compras. Em Gastos aparecia ao mesmo tempo «Nenhum gasto ainda» e o cartão «Gasto do grupo R$ 0», um estado contraditório.

## Regras
- `lib/ui/core/erro_rede.dart`:
  - `ehErroDeRede(bruto)` detecta falha de transporte: ClientException, Failed to fetch, XMLHttpRequest, socket, network, timeout, failed host e connection refused/closed/reset.
  - `mensagemErroAmigavel(bruto, l10n)` traduz, nesta ordem: rede → `erroSemConexao`; 401 → `erroSessaoExpirada`; 403 → `erroSemPermissao`; 404 → `erroNaoEncontrado`; 5xx → `erroServidor`.
  - Texto técnico (exception, `uri=`, URL) vira `erroGenerico`. Mensagem humana da API passa como veio.
- `EstadoSincronizacao` usa esse helper, com l10n pt/en/es. O botão usa por padrão `comumTentarDeNovo`, traduzido.
- Gastos: `GastosViewModel.semDadosPorErro` vale quando a sincronização falhou e não há gasto em memória. Nesse caso a aba mostra só o aviso com «Tentar de novo», sem resumo, saldo, categorias, dica nem «Nenhum gasto ainda».
- Gastos com dados em memória: mantém os dados e mostra o aviso.

## Critérios de aceite
- AC-O1: sem rede, buscar «Roma» mostra o aviso traduzido, sem URL nem exceção.
- AC-O2: sem rede, a aba Gastos mostra só o aviso e «Tentar de novo».
- AC-O3: com a rede de volta, «Tentar de novo» recarrega normalmente. O retry já existente chama `sincronizar()`/`carregar()` e limpa o erro.

## Testes
`test/ui/core/widgets/kan_183_aviso_sem_conexao_test.dart`: cobre a detecção, o aviso em pt/en/es, o genérico técnico, a mensagem humana preservada e Gastos com e sem dados.

## Fora de escopo
Carteira e Explorar, que mostram dados em memória sem banner de offline. Isso pede um indicador global de conectividade e fica sugerido como AC-D.
