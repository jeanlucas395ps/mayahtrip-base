# 200 — Aba Curtidas com @usuario real (KAN-316)

Status: implementada · Origem: KAN-316 (QA 10966, AC-O1)

## Problema
A linha da aba Curtidas mostrava «@[QA] Bruno» (nome de exibição depois do @) e não mostrava o @usuario da API. A linha do próprio usuário mostrava «Seguir».

## Comportamento
- Cada linha: nome de exibição em destaque e @usuario embaixo; sem nome, só @usuario.
- A curtida da sessão (username ou userId) aparece como «(você) · Você curtiu», sem botão.
- O botão das outras linhas mostra Seguindo / Solicitado / Seguir conforme following/requested da API.
- Tocar na linha abre o perfil pelo @usuario.

## Testes
- app: repositories_api_test.dart «KAN-316: curtidas guardam o @usuario…»

## Fora de escopo
- Foto real na linha (a API de curtidas não devolve avatar); segue a inicial.
