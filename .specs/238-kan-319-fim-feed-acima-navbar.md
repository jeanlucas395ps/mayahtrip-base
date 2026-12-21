# 238 — KAN-319: fim do feed acima da barra de navegação

- **Tarefa:** KAN-319 (QA 11272, AC-O3) · épico KAN-303
- **Repo:** mayahtrip-app · PR #180 (squash em stage, 69490a0)
- **Status:** implementada

## Problema
No último post do Explorar, «Você viu tudo por aqui» era posicionado com `bottom: 36`. Como a raiz (`InicioView`) usa `extendBody: true`, o corpo se estende sob a barra de navegação (76 px), e o texto ficava em y=791..808 (390×844), 100% atrás da navbar (y=768..844).

## Solução
`Positioned(bottom: MediaQuery.paddingOf(context).bottom + 12)` em `explorar_view.dart`: o padding inferior já inclui a navbar, então o texto fica em y≈739..756, acima da navbar e abaixo dos metadados do post (`bottom: 116`), sem sobrepor a coluna de ações (`right: 80`).

## Critérios
- AC-O3: no último post, o texto de fim do feed fica inteiramente visível acima do topo da navbar.

## Testes
- `test/ui/features/explorar/kan_319_fim_feed_navbar_test.dart` (390×844, Scaffold com extendBody + navbar 76 px): `rect.bottom <= 768`, `rect.top >= 728`, `rect.right <= 314`. Falhava antes da correção.
- Suíte Explorar: 55/55.
