# 191 — KAN-198 (retrabalho QA 10492, AC-O3): erro da Maya sempre visível, com «Tentar de novo»

**Repo:** mayahtrip-app (folha da Maya)
**Branch:** fix/kan-198-maya-503-erro-tentar-de-novo (criada a partir da origin/stage: depende do chat Maya da KAN-198, e2f7661, que só está na stage)

## Problema
Com a OpenAI indisponível (api-v2: 503 `maya_unavailable`, log `maya_openai_falha`), o app não mostrava bolha de erro nem «Tentar de novo», e a pergunta parecia voltar para o campo e não entrar na lista.

## Causa
O tratamento do 503 já existia no `MayaViewModel` (bolha de erro + Tentar de novo; o texto fica no campo para reenviar). O defeito era a folha: a lista de mensagens nunca rolava para o fim. Com histórico longo (como na conta do QA), a pergunta, a bolha de erro e o botão eram adicionados abaixo da dobra e não apareciam. Reproduzido em teste de widget (390x844, 16 mensagens de histórico): sem a correção o texto de erro não está na árvore; com ela está e o botão fica dentro da tela. Na conversa geral (sem viagem) as bolhas de erro também não levavam `erro: true` (estilo próprio).

## Decisão
- `MayaSheet` rola até o fim quando a lista de mensagens ou o «digitando» mudam (nova pergunta, resposta, erro).
- Bolhas de erro da conversa geral passam a ter `erro: true`.
- Nada no backend. Não toca nos pontos abertos da 198 (nota 5/1 e pergunta duplicada).

## Testes
`test/ui/features/maya/kan_198_maya_503_indisponivel_test.dart`: 503 na viagem e na conversa geral (bolha, botão, texto no campo, reenvio com sucesso) e histórico longo em 390x844 (falha sem a correção).

## Como testar (stage)
Maya com a chave da OpenAI inválida no processo da API; conversa com várias mensagens; enviar «Qual o melhor bairro para jantar?»: a lista rola ao fim, aparece a bolha de erro e «Tentar de novo»; restaurar a API e tocar em «Tentar de novo» responde normalmente.
