# Spec 237 — KAN-316: Aba Curtidas — reconhecimento de (você) e rodapé condicional

- **Jira:** KAN-316 (2ª reprovação QA, comentário 11259, épico KAN-303)
- **Repo afetado:** `mayahtrip-app`
- **PR:** https://github.com/jeanlucas395ps/mayahtrip-app/pull/179 (squash commit `636d6f7` na `stage`)

## Problema
Na aba «Curtidas» de um post (logado como `qa2` Bruno, com 2 curtidas de Bruno e Carla):
1. A linha do próprio usuário logado (`[QA] Bruno` / `@qa1312bruno`) não exibia `(você) · Você curtiu` e mostrava o botão `Seguir` para si mesmo.
2. O rodapé `e outras pessoas · total 2` era exibido mesmo quando todas as 2 pessoas já estavam listadas.

## Causa raiz
1. O reconhecimento de autoria em `ComentariosRepositoryApi` dependia de `PerfilRepository` já ter concluído `/me/profile` e `/me/preferences`; com a hidratação de `_userIdSessao` pelo `sub` do JWT (KAN-315) + atualização de `_AbaCurtidas._abrir` para usar `repo.ehMinhaCurtida(vista)` em vez de `vista.eu`, a própria curtida é reconhecida imediatamente em qualquer ordem de carregamento.
2. `_AbaCurtidas` definia `itemCount: curtidores.length + 1` incondicionalmente, renderizando o rodapé «e outras pessoas · total X» mesmo quando `total <= curtidores.length`.

## Solução
- Adicionado helper `temOutrasPessoasCurtidas({required int listados, required String curtidasTexto})` em `lib/ui/features/comentarios_curtidas/views/comentarios_curtidas_sheet.dart`.
- `_AbaCurtidas` só inclui o item de rodapé quando `temOutrasPessoasCurtidas` retorna `true` (`total > listados`).
- `_AbaCurtidas._abrir` usa `repo.ehMinhaCurtida(vista)` para direcionar o toque na própria linha para `onSouEu`.

## Testes
- `test/ui/features/comentarios_curtidas/kan_316_aba_curtidas_voce_rodape_test.dart` cobrindo AC-O1 (linha própria `(você) · Você curtiu` sem `Seguir`, rodapé oculto quando completo e visível quando há mais curtidas), AC-O2 (estado vazio com 0 curtidas) e AC-O3 (toque na linha de terceiro abre perfil público).
- 27/27 testes passando na suíte de comentários/curtidas; `flutter analyze` sem novos avisos.
