# Spec 225 — KAN-363 (rodada 2): Maya sem recusa em ajuda do app e título pela pergunta

## Contexto
Na 1ª validação do QA (comentário 11187):
- **AC-O1 e AC-O5:** ao tocar na sugestão «Como crio uma viagem?», a Maya respondia «Desculpe, mas não posso ajudar a criar uma viagem…». A causa raiz era o seed do agente \`Maya drawer\` (\`agente-maya-drawer.ts\`, persistido em \`maya.maya_model_configs\` pela migration \`KAN-196\`) ainda conter \`LIMITES: você só conversa. NÃO crie viagem, NÃO lance gasto e NÃO altere roteiro...\`, sobrescrevendo \`PROMPT_DRAWER\`.
- **AC-O4:** o \`MayaUseCase\` sobrescrevia \`title\` da conversa nova com \`tituloAutomatico(textoPlano(resposta))\`, fazendo o histórico exibir o início da recusa/resposta da IA em vez do assunto perguntado pelo usuário.

## Alterações (\`mayahtrip-backend\`)
1. \`agente-maya-drawer.ts\`: atualiza \`PROMPT_MAYA_DRAWER\` para diferenciar «não executar ações automaticamente» de «sempre explicar passo a passo como fazer no app».
2. Migration \`1795400000000-AtualizarPromptMayaDrawerKan363.ts\`: atualiza em \`maya.maya_model_configs\` apenas a linha semeada por \`KAN-196\` que ainda contenha \`NÃO crie viagem\`.
3. \`maya.use-case.ts\`:
   - \`normalizarPromptAgente\` substitui a frase legada em runtime (defesa em profundidade) e injeta \`PROMPT_AJUDA_APP\` no system prompt com instruções passo a passo (criar viagem com «+ Criar viagem agora», dividir gastos, convidar pessoas) e proibição explícita de recusa.
   - Remove o \`UPDATE maya.maya_conversations SET title = ...\` com a resposta da IA, preservando \`tituloAutomatico(content)\` gravado na criação da conversa a partir da pergunta do usuário.
4. Testes: \`maya.use-case.spec.ts\` e \`1795400000000-AtualizarPromptMayaDrawerKan363.spec.ts\` (138/138 passando).
