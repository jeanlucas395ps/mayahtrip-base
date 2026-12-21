# 228 — KAN-407: Unificar fonte de viagens entre Feed e Perfil (mapa e números)

## Contexto
Pedido do Jean (21/12/2026): «Feed: usar as mesmas viagens para mostrar no perfil (mapa e números)».

## Diagnóstico
1. **Reconciliação de visitas no backend (`identity.user_visited_countries` / `identity.user_visited_cities`):**
   - `ViagemUseCase.excluir`, `sair` e `remover` não limpavam nem reconciliavam visitas com `visit_source = 'trip'`.
   - `ViagemUseCase.atualizar` só executava registro aditivo (`registrarDaViagem`), mantendo países/cidades órfãos quando destinos eram removidos ou datas eram alteradas para futuras.
   - `VisitaTypeOrmRepositorio` não filtrava `t.is_active` em `viagensEncerradasDoUsuario`, `viagem()` e `sqlFiltroPlanejado()`.
2. **Alinhamento de queries SQL (Feed × Perfil × Jornada):**
   - `PerfilTypeOrmRepositorio.jornada()` aceitava participantes sem `joined_at IS NOT NULL` e contava cidades apenas de `trip_destinations`, divergindo de `jornadaPublica()` e `/me/visits`.
   - `ComunidadePgRepositorio` não exigia `joined_at IS NOT NULL` nas queries de viagens do feed.
   - `PerfilTypeOrmRepositorio.jornadaPublica()` não filtrava `t.visibility = 'public'` quando consultada por terceiros (`!mesmo`), podendo expor viagens privadas no mapa/números do perfil público.
3. **Sincronização reativa no app (`PerfilViewModel` e `OndeJaEstiveViewModel`):**
   - `PerfilViewModel._aoMudarViagens()` só re-sincronizava o perfil quando o total de viagens mudava (ignorando edições de destino/datas) e nunca recarregava `ondeJaEstive` da API.
   - `OndeJaEstiveViewModel.visitadosDeViagem` unia `_paisesDasViagens` com `_deViagemApi`, mantendo países fantasmas após exclusão/edição de viagem até logout/reinício.

## Solução
- **Backend (`mayahtrip-backend`):**
  - `VisitaRepositorio` / `VisitaTypeOrmRepositorio`: adicionados `removerVisitasDaViagem(tripId)` e `limparVisitasOrfasDoUsuario(userId)`; incluído filtro `t.is_active` em `viagensEncerradasDoUsuario`, `viagem()` e `sqlFiltroPlanejado()`.
  - `VisitasUseCase`: `sincronizarViagensEncerradas` limpa visitas órfãs antes do backfill; adicionado `reconciliarViagem(tripId)` (remove visitas da viagem, re-registra se ainda ativa/encerrada e re-sincroniza usuários afetados para preservar países cobertos por outras viagens encerradas).
  - `ViagemUseCase`: chama `reconciliarViagem` em `atualizar`, `excluir` e `remover`, e `sincronizarViagensEncerradas` em `sair`.
  - `PerfilTypeOrmRepositorio` / `PerfilUseCase`: unificados filtros `joined_at IS NOT NULL` e contagem de cidades em `jornada()`; `jornadaPublica(userId, locale, { apenasPublicas })` filtra `t.visibility = 'public'` para terceiros (`!mesmo`).
  - `ComunidadePgRepositorio`: alinhado `joined_at IS NOT NULL` nas consultas de viagens do feed.
- **App (`mayahtrip-app`):**
  - `OndeJaEstiveViewModel`: `carregarDaApi({bool forcar = false})` com fila de recarga pendente quando já em voo; `visitadosDeViagem` usa `_deViagemApi` como fonte canônica quando a API já foi carregada.
  - `PerfilViewModel`: `_aoMudarViagens()` sempre sincroniza perfil e recarrega `ondeJaEstive` (criação, edição ou exclusão); `_aoMudarPublicacoes()` também recarrega `ondeJaEstive` quando há mudança na contagem de posts.

## Critérios de Aceite cobertos
- **AC-O1:** Números do perfil (viagens, cidades, países) e mapa "Onde já estive" / Jornada refletem a mesma fonte canônica de viagens ativas do usuário, com deduplicação de países repetidos.
- **AC-O2:** Criar ou editar viagem atualiza números e mapa automaticamente sem logout nem reload manual.
- **AC-O3:** Excluir única viagem de um país remove o país e decrementa contadores; excluir uma de várias viagens para o mesmo país preserva o país via as demais viagens encerradas.
- **AC-O4:** Perfil público filtra viagens privadas (`visibility = 'public'`), respeita `jornadaVisivel` e conta privada, e trata 0 viagens sem erro 500.
- **AC-D1:** Viagem multi-destino/multi-país contabiliza todas as cidades e países sem duplicar países.
