# 214 — KAN-360: Notificações — texto da API, CTA «Ver roteiro» e agrupamento por data local

- **Jira:** KAN-360 (épico KAN-310)
- **Repo:** `mayahtrip-app` (branch aberta a partir de `origin/stage` por dependência direta nos arquivos alterados pela KAN-290/361 em PR #155)

## Problema
1. **N2 (Título duplicado):** `_CartaoRoteiro` concatenava `Roteiro de ${n.viagemNome} pronto` mesmo quando `viagemNome` caía em `a.title` (`"Roteiro de Paris e Roma pronto"`), resultando em `"Roteiro de Roteiro de Paris e Roma pronto pronto"`.
2. **N3 (Subtítulo quebrado):** ignorava `a.message` da API (`"4 dias organizados para você."`) e exibia `"0 dias, 0 paradas organizadas por bairro"`.
3. **N1 (CTA «Ver roteiro»):** chamava `aoAbrirPlaceholder('viagem ...: aba Roteiro, dia 1')` em vez de navegar para a viagem `payload.tripId`.
4. **N4 (Datas erradas):** `NotificacoesRepository.hoje()`/`estaSemana()` usava janela corrida de 36 horas em vez da data civil local, misturando itens de ontem entre `HOJE` e `ESTA SEMANA`.

## Solução
- `NotificacaoRoteiro`: adiciona `tituloApi` e `mensagemApi`, preenchidos a partir de `a.title` e `a.message`; `_CartaoRoteiro` exibe `tituloApi` e `mensagemApi` literalmente (fallback apenas para mocks antigos sem campos da API, nunca exibindo `0 dias, 0 paradas`).
- `NotificacoesView`: recebe `onAbrirViagem` (conectado a `InicioView._abrirViagem`, que abre `ViagemCapaView` na aba Roteiro); «Ver roteiro» busca a viagem por `payload.tripId` (ou nome) e navega diretamente.
- `NotificacoesRepository`: agrupa por dia civil local (`HOJE`, `ONTEM`, `ESTA SEMANA`, `ANTERIORES`) usando `DateTime.toLocal()`.

## Validação
- 33/33 testes de notificações passando (`kan_360_notificacoes_test.dart`, `notificacoes_view_test.dart`, `kan_290_361_notificacoes_view_test.dart`, `notificacoes_repository_api_test.dart`, `kan_361_notificacoes_lido_test.dart`, `kan_290_361_notificacoes_api_test.dart`).

