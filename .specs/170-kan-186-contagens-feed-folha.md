# KAN-186: Contagens do feed alinhadas à folha de comentários e curtidas

**Status:** implementada (stage) · **Task:** KAN-186 · **Repo:** mayahtrip-app · **Última atualização:** 05/12/2026 (retrabalho QA)

## Contexto
Os totais de curtidas e comentários do card do feed não acompanhavam a folha. O comentário próprio precisava aparecer com o nome de exibição e o sufixo «(você)».

> Nota: a publicação inicial desta spec (PR #35) gravou por engano o texto da KAN-179 neste arquivo. Este documento restaura o conteúdo correto da KAN-186 e registra o retrabalho do QA.

## Regras
- Curtir/descurtir no card atualiza o total e o rótulo acessível; like já vindo da API não conta em dobro.
- O total de comentários do card segue o total da folha depois de enviar ou excluir.
- Comentário recém-enviado sem tempo relativo aparece como «agora».
- O comentário da pessoa logada aparece como «{nome} (você)», com o nome de exibição do perfil (não o @usuário).

## Critérios de aceite
- AC-O1: curtir um post com 0 curtidas → total 1 no card e «1» na folha; rótulo «Curtir, 1».
- AC-O2: enviar um comentário na folha atualiza o balão/total do card.
- AC-O3: a linha do próprio comentário é «{nome} (você) · agora» (ex.: «Ana QA (você) · agora»), não «@username · agora».
- AC-O4: o total de comentários vindo da folha atualiza o rótulo acessível («Comentários, N»).

## Testes
`test/ui/features/explorar/kan_186_contagens_test.dart` e `test/data/repositories/repositories_api_test.dart`.

## Retrabalho 05/12
O QA reprovou o AC-O3: depois de comentar, a linha saía «@qaanax · agora», sem nome e sem «(você)», e o avatar usava a inicial Q do username. Depois do POST, a lista era remapeada pela API; `_ehMeu` só comparava o username com `perfil.usuario`, `ehVoce` falhava e o rótulo caía no `@username`.

Correção: o repositório reconhece o autor pelo `authorId` (id da conta) e pelo username (sem `@`); guarda o nome de exibição vindo da API ou da sessão (`perfil.nome`); o rótulo e a inicial do avatar usam esse nome («Ana QA (você)», letra A). O `InicioView` liga `idContaAtual` e `nomeAtual` no `ComentariosRepositoryApi`.

Testes: rótulo/avatar com «Ana QA»; mapeamento com `authorId` e `usuarioAtual` vazio → `usuario == 'me'` e `nome == 'Ana QA'`.
