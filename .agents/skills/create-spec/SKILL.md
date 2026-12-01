---
name: create-spec
description: Cria uma spec de produto em mayahtrip-base/.specs/NNN-<slug>.md a partir de um pedido ou de uma fatia do breakdown-specs. Use quando o usuário pedir para criar, escrever, documentar ou especificar uma feature; quando disser "cria uma spec", "escreve a spec", "documenta isso", "especifica essa feature"; ou quando breakdown-specs entregar uma fatia em modo fila. Lê .docs/, deriva critérios AC-* verificáveis, aplica .specs/_template.md e grava a spec. Em modo fila não entrevista e não espera resposta.
---

# Create Spec

Transforme um pedido em uma **spec de produto executável** em `mayahtrip-base/.specs/`. A saída não é código nem um plano de tarefas: é o contrato do **quê**, **por quê** e **como saberemos que está pronto**. Quem implementa não deve precisar adivinhar escopo, comportamento ou critério de sucesso.

Responda no idioma do usuário. Não implemente código, plano ou ADR nesta skill.

## Onde gravar

- Template: `mayahtrip-base/.specs/_template.md`
- Spec: `mayahtrip-base/.specs/NNN-<slug>.md`
- `NNN` são três dígitos. Se a pasta estiver vazia, a primeira spec é `001`. Senão, use o próximo número livre. Não reutilize número.
- Slug: minúsculo, ASCII, kebab-case, sem acento, até 60 caracteres.
- Se `NNN-<slug>.md` ou outro arquivo com o mesmo slug já existir, **não sobrescreva**. Pare e diga o caminho. Em modo fila, use `<slug>-v2` só se o chamador pedir arquivo novo; caso contrário, pare nessa fatia e informe o conflito.

## Modo fila

O prompt está em modo fila quando vier de `breakdown-specs` ou contiver "Modo fila" ou "não entreviste".

Nesse modo:

1. Não faça perguntas ao usuário. Não use ferramenta de escolha. Não espere resposta.
2. Não pare a fila. Grave o arquivo e devolva o resumo.
3. Use como verdade, nesta ordem: o que o prompt fechou, o arquivo de negócio citado, `BUSINESS/BUSINESS.md`, `DESIGN.md`, o protótipo em `.docs/prototype`.
4. Item marcado `A DEFINIR` não vira requisito inventado. Entra em **Fora de escopo** e em **Perguntas em aberto** com bloqueante **não**.
5. Se o prompt mandar reproduzir o protótipo e o protótipo já mostra um comportamento que o negócio marca `A DEFINIR`, a tela mocada reproduz o protótipo. A lacuna de produto continua não bloqueante.
6. Lacuna que não muda o critério de aceite vira premissa com dono e validação.
7. Status: `rascunho`. Nunca `aprovada` neste modo.

Fora do modo fila, pergunte só o que muda um critério de aceite e que os docs não respondem. Se o pedido for vago demais para um critério verificável, entreviste antes de escrever. Se a pessoa pedir "só registra o que eu disse", grave `rascunho` com premissas e perguntas, sem inventar requisito.

## Contexto obrigatório

Antes de escrever, leia o que existir:

1. `mayahtrip-base/.docs/AGENTS.md`
2. `mayahtrip-base/.docs/RULES.md`
3. `mayahtrip-base/.docs/ARCHITECTURE.md`
4. `mayahtrip-base/.docs/BUSINESS/BUSINESS.md` e o arquivo numerado da feature
5. `DESIGN.md` ou `DESIGN_SYSTEM.md` quando a fatia tiver tela
6. `.specs/_template.md`
7. Specs já gravadas que o prompt citar como dependência

Não pergunte o que esses arquivos já respondem. Se documento e protótipo divergirem e o prompt não tiver decidido, registre a divergência em Perguntas em aberto como não bloqueante e siga o que o prompt fechou. Não escolha um lado em silêncio quando o prompt não fechou.

## O que entra na spec

| Seção | Conteúdo |
| --- | --- |
| Contexto | Problema, quem sente, fato separado de premissa |
| Necessidade | Por que esta fatia existe agora |
| Objetivo | Resultado que outra pessoa verifica |
| Usuários | Papel, o que pode fazer, restrição |
| Escopo | Dentro e fora. Irmãs citadas pelo slug |
| Comportamento | Fluxo, estados, vazio, erro, permissão. Só desta fatia |
| Critérios | `AC-*` verificáveis |
| Premissas | `P-*` e decisões `D-*` com dono e validação |
| Impactos | App Flutter, dados mocados ou reais, UI, segurança, observabilidade |
| Testes | Como provar cada AC |
| Riscos | Rollback e quando abortar |
| Perguntas | Só não bloqueantes em modo fila |
| Resultado | Definição de pronto em uma frase |

Um critério tem a forma:

```text
AC-1 — Dado <contexto>, quando <ação>, então <resultado observável>; verificado por <teste, comando ou inspeção>.
```

- Um critério, um comportamento. Sem medida, não é critério.
- Cubra caminho feliz, erro, limite e permissão quando a fatia tiver esses casos.
- Não duplique critério com outra redação.
- Não descreva tarefa de implementação ("criar widget X") no lugar do comportamento.

## Gate de saída

- Problema, usuário e valor estão claros.
- Escopo e fora de escopo estão explícitos, incluindo as fatias irmãs.
- Todo `AC-*` é verificável.
- Premissas têm dono e validação.
- Não há pergunta bloqueante. Em modo fila, `A DEFINIR` está fora de escopo e marcado como não bloqueante.
- A spec não inventa regra que `BUSINESS/` não tenha, salvo comportamento que o protótipo mostra e o prompt mandou copiar.
- O arquivo está em `mayahtrip-base/.specs/` com número e slug únicos.

## Entrega

```markdown
## Spec criada

- Arquivo: `mayahtrip-base/.specs/NNN-<slug>.md`
- Status: rascunho
- Resumo: <1–3 frases>
- Critérios de aceite: <quantidade> (`AC-1` a `AC-N`)
- Premissas registradas: <lista ou "nenhuma">
- Perguntas em aberto: <lista ou "nenhuma">
- Próximo passo: `refine-spec` nesta fatia, antes de implementar
```

Em modo fila, devolva só esse bloco e siga para a próxima fatia se o chamador for `breakdown-specs`.

## Regras

- Não implemente código, plano ou ADR.
- Não invente requisito, comando, preço, idioma ou integração.
- Não implemente item `A DEFINIR` como se estivesse decidido.
- Não sobrescreva spec existente.
- A interface tem só `pt-BR`, `pt-PT`, `en` e `es`.
- App Flutter fala com a API. Não chama Asaas, OpenAI, Google, SMTP nem cobrança de loja. Nesta fila de protótipo, os dados são mocados e a API real fica fora.
