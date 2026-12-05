# 190 — KAN-169 (retrabalho QA 10461): arranque autenticado com 1 GET de preferências e ≤ 14 pedidos

**Repo:** mayahtrip-app
**Branch:** fix/kan-169-preferencias-1x-explorar-ativo

## Problema
Na Home logada (stage app bd9a995): 2× `GET /me/preferences` (`/me/preferences` e `/me/preferences?idioma=pt-BR`) e 16 pedidos (meta: 1 de preferências, ≤ 14). AC-O2 (sem 401/404 de `/me/profile/cover`) já passava.

## Causa
1. `PerfilRepositoryApi.sincronizar()` lia as preferências sem `idioma`; o Perfil (montado na `IndexedStack`) chamava depois `carregarLocalizacao(idioma)`, que fazia o segundo GET com `?idioma=` para cidade/país traduzidos.
2. O `ExplorarView` também é montado no arranque: o autoplay de 5 s corria escondido atrás da Home e registrava `POST /posts/{id}/views` de posts que ninguém viu (3 pedidos; também erro de métrica).
3. `ViagensRepositoryApi.sincronizar()` não deduplicava chamadas em voo (Home, Carteira, retorno ao app).

## Decisão
- `sincronizar()` pede `GET /me/preferences?idioma=<idioma da interface>` (padrão: idioma do dispositivo: pt-BR/en/es) e marca a localização como lida; `carregarLocalizacao(idioma)` só relê se o idioma for outro (ex.: o usuário escolheu um idioma diferente do dispositivo).
- `ExplorarView` recebe `ativa` (padrão true; a Home passa `_aba == explorar`): escondido, para o autoplay e cancela o agendamento de view; ao ativar, retoma e agenda a view do post visível.
- `ViagensRepositoryApi.sincronizar()` devolve o mesmo `Future` enquanto houver um GET /trips em voo.
- Estimativa: 16 → ~12 pedidos (−1 preferências, −3 views). Capas de cidade/lugar (2+2) não alteradas: podem ser ids distintos; sem HAR não confirmei duplicação.
- Não inclui a KAN-162 (capa padrão no bundle), que continua na branch do Dev2 `fix/kan-169-capa-padrao-asset`; haverá conflitos em `perfil_repository_api.dart` ao entrar.

## Testes
- `kan_169_arranque_contagem_test.dart`: login + Perfil + Home + Explorar → 1 GET de preferências (com `?idioma=`), 1 profile, 1 trips (3 chamadas concorrentes), 1 feed e ≤ 14 pedidos no total.
- `kan_169_explorar_ativo_test.dart`: `ativa=false` por 12 s → 0 POST /views e o feed não avança; ao ativar → 1 view; ao esconder de novo, para.
- `kan_166_chip_localizacao_test.dart` ajustado: o sync já traz a localização (sem 2.º GET); idioma diferente relê.

## Como testar (stage, 390x844, pt-BR, login por e-mail)
HAR do arranque (12 s): 1 `GET /me/preferences?idioma=pt-BR`, 0 `POST /posts/*/views` até abrir a aba Explorar, ≤ 14 pedidos. Abrir o Explorar: a view do post visível é registrada após 1 s. Perfil mostra «Lisboa, Portugal» (se sem cidade no perfil).
