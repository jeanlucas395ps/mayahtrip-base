# 242 — KAN-333: Agendamento dinâmico, luz do dia e openingHours no itinerário

## Contexto
Na reprovação de QA da KAN-333 (comentário 10951), mirantes/parques em Zürich em fevereiro apareciam após o pôr do sol (Uetliberg 20:30, Lago de Zurique 17:30, Jardim 19:00), o template de horários fixos (09:00/10:30/12:00/13:30) e durações irreais de 15 min persistiam, e `openingHours` não era retornado no JSON do itinerário.

## Solução
- Criado `src/modules/roteiro/domain/agendador-dia.ts` com:
  - `calcularPorDoSolMinutos(date, lat)` e `ehAtividadeLuzDoDia`: garante que mirantes, parques, jardins e lagos terminem antes do pôr do sol local (AC-O3).
  - `duracaoRealistaMinutos` e `estimarDeslocamentoMinutos`: elimina durações irreais (< 30 min) e quebra a grade fixa 09:00/10:30/12:00/13:30 encadeando cada parada após `fimAnterior + deslocamento` (AC-O1 e AC-O4).
  - Validação contra `openingHours` do dia da semana e validador pós-geração `validarCronogramaDoDia`.
- Exposto `openingHours` em `ParadaLida` (`roteiro.port.ts` e `roteiro-pg.repositorio.ts`) lendo de `catalog.place_opening_hours` (AC-O2).
- Integrado em `GeracaoProgressivaService.gerarDiasCorridos`.

## Verificação
- PR backend (`stage`): https://github.com/jeanlucas395ps/mayahtrip-backend/pull/120
- Testes: 40/40 arquivos, 352/352 testes passando (`npx vitest run src/modules/roteiro`).

