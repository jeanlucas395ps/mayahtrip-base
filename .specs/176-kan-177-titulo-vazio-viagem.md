# KAN-177: Mensagem de título vazio ao editar viagem

**Status:** implementada (stage) · **Task:** KAN-177 · **Repo:** mayahtrip-backend · **Última atualização:** 05/12/2026 (retrabalho QA)

## Contexto
`PATCH /v1/trips/{id}` com `{"title": ""}` (ou só espaços) devolvia 400 «O nome da viagem passou de 255 caracteres.», porque o vazio e o excesso caíam na mesma falha `nome`.

## Regras
- Em `ViagemUseCase.atualizar`, título vazio após trim → falha `nomeVazio` → 400 «O nome da viagem é obrigatório.».
- Título com mais de 255 caracteres → falha `nome` → 400 «O nome da viagem passou de 255 caracteres.» (sem mudança).
- A criação (`POST /trips`) não muda: o título vazio é gerado a partir dos destinos.

## Critérios de aceite
- AC-O1: título vazio → 400 com mensagem de título obrigatório.
- AC-O2: título com 256 caracteres → 400 «passou de 255 caracteres».

## Testes
`viagem.use-case.spec.ts` (atualizar: vazio, espaços e 256) e `viagem.controller.spec.ts` (`nomeVazio` → 400 com a mensagem).

## Retrabalho 05/12
O QA reprovou o AC-O2: o PATCH com 256 caracteres recebia 400 `["title must be shorter than or equal to 255 characters"]` em inglês, porque o `@MaxLength(255)` do `AtualizarViagemDto` respondia antes do use case.

Correção: o teto de 255 no PATCH sai do DTO e fica só no `ViagemUseCase.atualizar`, que já devolve a falha `nome` → 400 «O nome da viagem passou de 255 caracteres.». O título vazio (AC-O1) não muda.

Teste novo em `viagem.controller.spec.ts`: 256 caracteres → mensagem em português, sem o inglês do class-validator.
