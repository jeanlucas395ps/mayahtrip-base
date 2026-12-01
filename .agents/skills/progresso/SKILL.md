---
name: progresso
description: Gera de novo o HTML de progresso production-ready do MayahTrip na raiz do workspace. Use quando a pessoa pedir relatório de progresso, progress report, production ready, barra de progresso das features, status das specs, ou para atualizar o progresso.html. Leia as specs e o código de novo a cada pedido. Não reuse o percentual antigo.
---

# Progresso

Reescreva `progresso.html` na raiz do workspace (a pasta que contém `mayahtrip-app`, `mayahtrip-backend`, `mayahtrip-base`, `mayahtrip-panel`, `mayahtrip-web`, `mayahtrip-e2e` e `compose`). Esse HTML é o relatório. Não crie outro caminho.

Outro agente implementa. Esta skill só lê e relata. Não altere spec, código de produto nem marque spec como concluída.

## Quando rodar

Sempre que pedirem o relatório, o progresso, o production ready ou para atualizar o HTML. Leia o código desta vez. O HTML anterior é só a versão passada.

## O que é production ready

Uma feature está pronta para produção quando um viajante ou operador a usa de ponta a ponta: a tela fala com a API, o que precisa durar está no Postgres, os critérios de aceite da spec têm evidência, e existe teste automático do caminho feliz. Tela com repositório em memória conta como interface, não como feature pronta. Spec `descartada` aparece no relatório e fica fora da média.

## Como medir

Para cada arquivo `mayahtrip-base/.specs/*.md`, exceto `_template.md`:

1. Leia título, slug, status e repositório no cabeçalho.
2. Procure código e teste no repositório citado. Confira se o dado é mocado ou persistido.
3. Dê um inteiro de 0 a 100. Anote o que já existe e o que falta, com caminho de arquivo quando houver evidência. Sem evidência, o percentual não sobe.
4. Não invente fornecedor, porta nem critério que a spec marca `A DEFINIR`.
5. Grave `depende_de` com as specs que esta fatia espera antes de ser implementada. A fonte é a seção "Dependências para implementar". Se ela disser nenhuma, a lista fica vazia. Se a spec não tiver essa seção, use só a frase explícita de que outra spec precisa estar pronta antes. Spec relacionada que esta fatia desbloqueia, ou que só compartilha contexto, não entra na lista.

Régua, para não oscilar sem mudança real:

| Evidência | Faixa |
| --- | --- |
| Só a spec, sem código | 5–10 |
| Código parcial sem tela ou sem teste | 11–25 |
| Tela ou módulo com teste, dado só em memória | 26–40 |
| Parte do caminho real (API ou persistência) e buraco conhecido | 41–70 |
| Caminho real, teste do critério, spec ainda aberta ou ressalva de ambiente | 71–90 |
| Spec concluída, teste, sem ressalva que impeça uso real | 91–100 |

Plataformas que não são uma spec, lidas no mesmo passe:

- Infraestrutura local: `compose/docker-compose.yml`, `up.sh`, `down.sh`.
- Arquitetura: `mayahtrip-base/.docs/ARCHITECTURE.md`, `TECH/TECH.md` e `adrs/`.
- App, API, painel, web e e2e como produtos: o que o repositório contém além das specs.

## Gerar o HTML

1. Grave a leitura em `progresso.dados.json` na mesma raiz, no formato que `scripts/render_progresso.py` espera.
2. Rode, a partir da raiz do workspace:

```bash
python3 .agents/skills/progresso/scripts/render_progresso.py progresso.dados.json progresso.html
```

3. Abra o resultado só para conferir que o arquivo é HTML válido e que a média bate com os itens. Não suba servidor.
4. O JSON fica ao lado do HTML: é a leitura desta geração. Na próxima, sobrescreva os dois.

O script calcula a média das features (sem descartadas) e o overall:

`0,50 × média das features + 0,15 × infra + 0,10 × arquitetura + 0,10 × painel + 0,10 × web + 0,05 × e2e`

App e API no topo do HTML são a média das specs daquele repositório. Não some esses cartões de novo no overall.

## Resposta à pessoa

Diga o overall, o que puxou o número para baixo e o caminho `progresso.html`. Não cole o HTML no chat. Não faça commit, a menos que peçam `/commit`.
