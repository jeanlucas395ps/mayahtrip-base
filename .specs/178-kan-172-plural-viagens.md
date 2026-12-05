# KAN-172: Plural «1 VIAGEM» no topo da Carteira

**Status:** implementada (stage) · **Task:** KAN-172 · **Repo:** mayahtrip-app · **Última atualização:** 05/12/2026

## Contexto
O QA viu «1 VIAGENS» no build de 02/12 15:35. Na main, desde 03/12 09:13 (commit 4442bee, migração i18n da KAN-173), o kicker usa `l10n.carteiraContagemViagens(total)` com plural ICU:
- pt/pt-BR: «0 VIAGENS», «1 VIAGEM», «N VIAGENS»
- en: «TRIP/TRIPS»
- es: «VIAJE/VIAJES»

## Mudança nesta task
Nenhuma mudança de código. Entra um teste de regressão que trava o plural nos 4 idiomas.

## Critérios de aceite
- AC-O1: 1 viagem → «1 VIAGEM».
- AC-O2: 2 viagens → «2 VIAGENS».

## Testes
`test/ui/features/carteira/kan_172_plural_viagens_test.dart`.
