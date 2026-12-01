---
name: breakdown-specs
description: Quebra um pedido grande em várias specs pequenas, uma feature por vez, e grava cada fatia com a skill create-spec sem pedir confirmação. Use quando o prompt cobrir mais de um comportamento entregável, como autenticação (sign-in, sign-up, confirm-account, forgot-password), um CRUD (listar, criar, detalhe, editar, excluir) ou um módulo inteiro. Use também quando o usuário disser "quebra em specs", "breakdown", "uma feature por vez", "especifica esse módulo" ou pedir para implementar um fluxo com várias telas ou operações.
---

# Breakdown Specs

Um prompt grande não vira uma spec grande. Vira uma fila de specs pequenas. Cada uma descreve **uma** feature que dá para implementar e verificar sozinha. Quem escreve o arquivo é a skill `create-spec`. Esta skill decide o corte, a ordem e o que fica de fora, e **grava todas as specs na mesma execução**.

Responda no idioma do usuário. Não implemente código.

Quem chama esta skill já autorizou a fila. Não pare para mostrar o corte, não peça confirmação e não faça entrevista. Decisão que os docs e o pedido já fecham não volta para o usuário. Ambiguidade que mudaria a fila resolve-se assim: na dúvida, separe; se os docs do produto ordenarem diferente do exemplo desta skill, vale o produto. Registre a escolha como decisão na primeira spec. Só pare se `create-spec` não existir ou se um arquivo de spec for sobrescrito por engano.

## Quando usar

- O pedido junta vários comportamentos que o usuário percebe separados.
- Implementar tudo de uma vez misturaria fluxos, telas ou operações que podem ficar prontas em momentos diferentes.
- O usuário pede autenticação, CRUD, um módulo ou "o fluxo completo".

Se o pedido já for uma feature só, não quebre. Chame `create-spec` uma vez, em modo fila, e grave o arquivo.

## O que é uma fatia

Uma fatia é o menor incremento com resultado observável para alguém.

Cabe numa spec:

- Entrar com e-mail e senha.
- Criar conta.
- Confirmar a conta.
- Pedir redefinição de senha.
- Listar produtos.
- Criar um produto.

Não cabe sozinha:

- "Criar a tabela User" ou "configurar o módulo", sem um comportamento que alguém consiga ver ou chamar.
- "CRUD de produtos" inteiro.
- "Autenticação" inteira.

A fundação compartilhada (sessão, entidade, permissão, tokens visuais) entra na primeira fatia que precisa dela. Não abra uma spec só de infraestrutura, a menos que o usuário peça um spike e ele tenha critério de aceite verificável.

## Como cortar

Leia o prompt inteiro antes de nomear fatias. Separe o que a pessoa disse do que você inferiu.

Corte por comportamento, não por camada. Uma fatia atravessa o que for preciso para aquele comportamento funcionar. Não faça uma spec de API, outra de tela e outra de banco para a mesma ação.

| Pedido | Fatias | Não faça |
| --- | --- | --- |
| Autenticação com sign-in, sign-up, confirm-account e forgot-password | `sign-in`, `sign-up`, `confirm-account`, `forgot-password`. Se houver troca de senha depois do link, `reset-password` é outra | Uma spec "auth" |
| CRUD de produtos | `list-products`, `create-product`, `product-detail`, `update-product`, `delete-product` | Uma spec "products-crud" |
| CRUD de usuários | O mesmo corte: listar, criar, detalhe, editar, excluir | Juntar edição e exclusão porque "são o mesmo formulário" |

Junte duas operações só quando uma não existe sem a outra e as duas são verificadas no mesmo uso. Exemplo: enviar o código e a tela que recebe esse código, se o usuário descreveu um único passo. Na dúvida, separe.

Cada fatia nomeia as irmãs como fora de escopo. `sign-in` não especifica `sign-up`. `create-product` não especifica listagem.

## Ordem

Ordene pela dependência. A fatia de baixo não precisa das de cima para ser testada.

Exemplo de autenticação:

1. `sign-up`, se a conta precisa existir antes.
2. `confirm-account`, se o login exige conta confirmada.
3. `sign-in`.
4. `forgot-password`.
5. `reset-password`.

Se o login não exige confirmação, `sign-in` pode vir antes de `confirm-account`. Use a regra do produto, não este exemplo, quando os dois discordarem.

Exemplo de CRUD:

1. `create-product`, porque as outras operam sobre um registro.
2. `list-products` e `product-detail`, em qualquer ordem entre si.
3. `update-product`.
4. `delete-product`.

`create` carrega o mínimo da entidade. As fatias seguintes não redefinem o registro. Elas dizem de qual spec ele veio.

## Gravar as specs

Para cada linha, na ordem, invoque a skill `create-spec` em **modo fila** e espere o arquivo existir antes da próxima. Números em `.specs/` colidem se duas rodarem juntas.

O prompt da fatia leva, no início, a linha `Modo fila. Não entreviste. Não faça perguntas. Grave a spec.` e:

- O comportamento desta feature, com as palavras do pedido original que forem dela.
- Fora de escopo: as outras fatias, pelo slug.
- Dependência: slug da spec anterior, ou "nenhuma".
- Decisões já fechadas no pedido e nos docs. Não peça de novo o que a pessoa já respondeu.
- Instrução para não puxar o resto do módulo para dentro desta spec.
- Instrução para transformar `A DEFINIR` em fora de escopo e pergunta não bloqueante.

`create-spec` escreve `mayahtrip-base/.specs/NNN-<slug>.md` a partir de `mayahtrip-base/.specs/_template.md`. Esta skill não escreve esse arquivo e não copia o template.

Slug: minúsculo, ASCII, kebab-case, sem acento, até 60 caracteres.

Não transforme o corte em plano de tarefas nem em desenho técnico. Isso é trabalho da spec e, depois, do plano.

Se `create-spec` não estiver disponível, pare. Diga que a fila está pronta e que falta essa skill. Não invente outro formato de spec.

## Entrega

Quando todas as specs existirem, mostre o corte e os arquivos:

```markdown
## Specs quebradas

Pedido: <uma frase>

| Ordem | Arquivo | Feature | Depende de |
| --- | --- | --- | --- |
| 1 | `mayahtrip-base/.specs/001-<slug>.md` | <feature> | — |

Próximo passo: revisar com `refine-spec`, uma por vez, na ordem da tabela. Não implemente a fila inteira num único passo.
```

Não há pausa para pergunta bloqueante. O que faltava decisão fica dentro da spec como premissa ou pergunta não bloqueante, e a fila segue até o fim.
