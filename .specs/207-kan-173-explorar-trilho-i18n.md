# 207 — Explorar sem resíduo em português no trilho do post (KAN-173, rodada 2)

Status: implementada · Origem: KAN-173 (QA 11138) · Repo: mayahtrip-app

## Problema
- Em en e es, o Explorar (aba Para você) ainda mostrava em português: os nomes acessíveis «Curtir, N» e «Comentários, N», os rótulos «Salvar»/«Salvo», «Seguir», «Enviar», o botão «Roteiro» do cartão do lugar, o tooltip «Próximo» e o fim do feed «Você viu tudo por aqui».

## Comportamento
1. Chaves novas nos ARB (pt-BR, pt, en, es): explorarCurtirN, explorarComentariosN (placeholder total), explorarSalvar, explorarSalvo, explorarEnviar, explorarSeguir, explorarRoteiro, explorarProximo, explorarFimDoFeed.
2. en: Like, Comments, Save, Saved, Send, Follow, Itinerary, Next, «You're all caught up». es: Me gusta, Comentarios, Guardar, Guardado, Enviar, Seguir, Itinerario, Siguiente, «Ya viste todo por aquí».
3. ExplorarViewModel.rotuloAcessivelCurtir/Comentarios recebem o AppLocalizations da tela; sem ele, pt-BR (testes antigos da KAN-186).

## Testes
kan_173_explorar_trilho_i18n_test.dart: ExplorarView em en e es (textos, tooltip «Next»/«Siguiente», rótulos semânticos) sem resíduo em português; strings dos 3 idiomas.
