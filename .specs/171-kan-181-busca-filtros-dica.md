# KAN-181: Busca com filtros por categoria, dica da comunidade e sem barras cinzas

**Status:** implementada (stage) · **Task:** KAN-181 · **Repo:** mayahtrip-app · **Última atualização:** 05/12/2026

## Contexto
Na busca (BUSINESS/07) faltavam os chips de filtro e a «Dica da comunidade». Os cartões de hits sem nota nem mídia (`skeleton` vindo da API, ex.: OSM) mostravam 2 barras cinzas permanentes.

## Decisões do Jean (05/12/2026)
1. Os chips filtram de verdade pela categoria do lugar: Tudo, Restaurantes, Atrações, À noite (bares e vida noturna) e Grátis (sem preço).
2. A dica mostra uma frase de review da cidade buscada e some quando não há dados; nunca texto fixo de outra cidade.

## Regras
- O slug efetivo é `categorySlug`, ou `CategoriaLugar.deNome(categoria)` quando ele não vem.
- Restaurantes = `restaurante`.
- Atrações = `museu-e-arte`, `monumento-e-historia`, `igreja-e-religioso`, `parque-e-natureza`, `praia-e-mar`, `mirante`.
- À noite = `bar-e-vida-noturna`.
- Grátis = `precoPorPessoa` null ou 0.
- O filtro é local, sobre os resultados já carregados; não muda a consulta à API.
- Dica:
  - A cidade é a mais frequente entre os resultados da 1ª página que não são skeleton.
  - O app abre a ficha (`GET /catalog/places/:id`) de até 3 lugares dessa cidade e usa a 1ª frase não vazia de `dicasDetalhadas`/`dicas`.
  - Se não houver frase, erro ou lista vazia, a dica fica oculta.
  - O título é «Dica da comunidade · {cidade}» (i18n pt/en/es).
- Cartão: hit `skeleton` mostra «Sem avaliações», e a pílula ▶ só aparece se houver vídeos. Não há mais barras cinzas.
- Visual: chips de 38 px, chip ativo em #15122E com texto branco. Caixa da dica em #15122E com raio 20, ícone spark num quadrado lima de 34 px e texto de 13 px.

## Critérios de aceite
- AC-O1: os 5 chips aparecem no topo, e a dica aparece quando a cidade tem review. Tocar num chip filtra a lista.
- AC-O2: com resultados sem nota, nenhum skeleton permanece depois da resposta.

## Testes
`test/ui/features/busca/kan_181_filtros_dica_test.dart`: filtros, dica (cidade predominante, oculta sem dados ou com lista vazia), chips e dica na tela, e «Sem avaliações» sem barras.

## Fora de escopo
Coordenada padrão sem geolocalização (São Paulo) e latência da busca.
