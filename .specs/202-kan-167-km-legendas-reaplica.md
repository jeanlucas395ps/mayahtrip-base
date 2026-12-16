# 202 — Km no idioma e legendas do login (KAN-167, reaplicação)

Status: implementada · Origem: KAN-167 (QA 11120)

## Problema
A correção de 05/12 (app #46 3279333 e #50 88dffb1) foi sobrescrita na stage pelo commit ebb22ce («sincroniza stage com main»). O Mapa voltou a mostrar «0.0 km» em pt-BR e o carrossel do login voltou a ter legendas em inglês.

## Comportamento
- Chip do Mapa do Roteiro: «{n} paradas · 0,0 km» em pt-BR e es; «0.0 km» em en (NumberFormat do locale).
- Plural das paradas pelo ARB (roteiroMapaContagemParadas).
- Legendas do carrossel no idioma da UI (pt, en, es).

## Testes
- test/ui/features/sign_in/kan_167_km_legendas_test.dart
