# 222 — KAN-360 (rodada 2): buscar viagem por ID ao tocar em «Ver roteiro»

## Contexto
Na validação QA (comentário 11184), AC-O2 falhou: tocar em «Ver roteiro» exibia «Viagem não encontrada» mesmo com `payload.tripId` existindo na API.

## Causa raiz
`_abrirRoteiro` procurava apenas em `viagensRepository.todas()` (cache síncrono em memória), falhando quando a lista ainda não estava sincronizada ou a viagem ainda não havia sido hidratada no cache local.

## Correção
- Adicionar `Future<Viagem?> buscarPorId(String id)` em `ViagensRepository` (consulta cache, sincroniza e busca novamente) e override em `ViagensRepositoryApi` com fallback `GET /v1/trips/:id` (`_api.obter`), hidratando o cache local.
- Tornar `_abrirRoteiro` assíncrono em `notificacoes_view.dart` usando `buscarPorId` e fallback por nome parcial.
- Cobrir com teste em `test/ui/features/notificacoes/kan_360_notificacoes_test.dart`.
