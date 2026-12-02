# 07 — Busca

## Acesso
Campo de busca do Início; lupa no Explorar.

## Layout
- Topo (52 px): voltar 44 px + campo 48 px “Lugar, restaurante, cidade” (teclado abre sozinho 450 ms após entrar).
- **Filtros** (chips 38 px, 14 px de espaço interno): Tudo (ativo) · Restaurantes · Atrações · À noite · Grátis. Chip ativo: fundo `#15122E`, texto claro.
- **Dica da comunidade**: caixa `#15122E`, raio 20 px, ícone de faísca em quadrado lima 34 px; texto 13 px: “Em Roma, quem já foi recomenda **Monti e Trastevere** para comer bem gastando pouco.”
- **Resultados** (espaço 10 px): cartão branco raio 22 px, padding 12 px — miniatura 64 × 80 px (raio 16) · nome (h3) · “{categoria} · {cidade}” · estrela `#F5A524` + nota + (nº de avaliações) + etiqueta roxa “▶ {nº de vídeos}” · seta.

## Lugar sem foto (imagem genérica por categoria)
Todo lugar pertence a **uma de 10 categorias temáticas** ou à **genérica** (“Outros e não identificados”). Quando o lugar não tem foto, a miniatura (e a capa da página do lugar, o detalhe da parada, o roteiro, o mapa e as listas de adicionar/inserir) mostra a **imagem genérica da categoria**: degradê diagonal da cor inicial para a final + brilho branco suave no canto superior esquerdo + ícone branco (95%) centralizado com 42% do lado da miniatura.

| # | Categoria | Ícone | Cor inicial | Cor final |
| --- | --- | --- | --- | --- |
| 1 | Restaurante | talheres | `#D2553A` | `#9E3720` |
| 2 | Café e doces | xícara | `#B9773F` | `#86501F` |
| 3 | Bar e vida noturna | taça | `#4A3BB0` | `#241A70` |
| 4 | Museu e arte | templo com colunas | `#7B5CD6` | `#4E35A3` |
| 5 | Monumento e história | castelo | `#A07A3C` | `#6E5222` |
| 6 | Igreja e religioso | igreja | `#8E5C9E` | `#5E3A6E` |
| 7 | Parque e natureza | árvore | `#3F9460` | `#25653E` |
| 8 | Praia e mar | sol e ondas | `#2C8DC4` | `#1A5F8C` |
| 9 | Mirante | montanha | `#E08B2C` | `#B0601A` |
| 10 | Compras e mercado | sacola | `#CF4A86` | `#962B5C` |
| 11 | **Outros e não identificados** (genérica) | pin de localização | `#8E8AA6` | `#5E5A78` |

- A categoria vem do cadastro do lugar. Lugares antigos sem categoria explícita são classificados pelo tipo (ex.: “Pizza al taglio” → Restaurante; “Mercado” → Compras e mercado); sem correspondência, **Outros e não identificados** (pin cinza lavanda), também usada para pontos de encontro, endereços soltos e locais criados pelo usuário.
- O texto “{categoria} · {cidade}” da linha usa o nome da categoria quando o lugar foi cadastrado com ela.
- No protótipo, os 11 últimos lugares da busca (Lisboa) mostram uma categoria cada; o último (“Ponto de encontro do grupo”) usa a genérica.
- Foto enviada pela comunidade substitui a imagem genérica: `A DEFINIR` (critério de escolha da foto de capa).

## Regras
1. A busca filtra a cada tecla por nome, categoria, bairro e cidade (sem diferenciar maiúsculas).
2. Sem resultado: cartão “Nada por aqui ainda” / “Tente “pizza”, “museu” ou “Trastevere”.”
3. Toque num resultado → `08-pagina-do-lugar.md`.
4. **Completude na lista pública (Jean, 02/12/2026 10:58 / KAN-129):** lugares sem cidade são **excluídos da lista pública** ou têm `cityName` preenchido (backfill). Capa: resolvida (HTTP 200) ou **fallback documentado** pela imagem genérica da categoria (tabela acima); não expor lixo de teste.
5. **Dados de teste em HML:** limpeza **aprovada** (Jean, 02/12/2026 10:58) por migration ou script idempotente, só com critérios explícitos (nomes/IDs/flags listados na spec `129-kan-129-catalogo-lugares-hml.md`), com backup ou log do removido, sem tocar em dados de utilizadores reais.

## A DEFINIR
- Comportamento real dos filtros (no protótipo só mostram aviso).
- Regra da dica da comunidade (de qual cidade/qual texto mostrar).
- Ordenação dos resultados.
- Busca por pessoas e por roteiros.

