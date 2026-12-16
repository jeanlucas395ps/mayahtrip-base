# 189 — KAN-170 e KAN-194 (retrabalho QA 10462/10463): aba Roteiro mostra as paradas que a API devolve

**Repo:** mayahtrip-app (repositório de viagens / aba Roteiro)
**Branch:** fix/kan-170-194-roteiro-aba-paradas

## Problema
A API devolve o roteiro certo (5/7/7/6 = 25 paradas; Lisboa+Porto 5/3/6/3/5, com a «Transição para Porto» no dia 1) e o app faz o GET do itinerário e os `GET /catalog/places/{id}`, mas a aba Roteiro mostra «Dia livre · 1 parada · R$ 0 aprox.», o cartão «Dia livre por enquanto» e nenhuma parada. Home e Carteira mostram o total certo (25/26/20).

## Causa
1. `ViagensRepositoryApi.sincronizar()` (chamada pela Home, Carteira e no regresso ao app) **substituía** os objetos `Viagem` por novos, só com os dias vazios do esqueleto. A aba Roteiro segura a instância antiga; `carregarRoteiro()` fazia `porId()` e aplicava o roteiro à instância nova. A lista da aba ficava vazia (o total vinha do `numParadas` da listagem, por isso Home e Carteira estavam certas).
2. Em pt/pt_BR o plural do `intl` trata 0 como «um»: `=1{1 parada}` imprimia «1 parada» para um dia sem paradas.

## Decisão
- `sincronizar()` reutiliza a instância de cada viagem (mesmo `id`) e só atualiza os dados da listagem (nome, datas, destinos, participantes, capas, `numParadas`, papel, orçamento). Os dias com paradas já carregadas são preservados; só o esqueleto vazio é substituído. Viagens que saíram da lista saem da memória.
- `textoNParadas`/`textoParadasAprox` mostram «0 paradas» para 0, sem mexer em `lib/l10n` (lock do Dev2). Seguimento: `=0{…}` nos ARB quando o l10n estiver livre.
- Nenhuma mudança de API nem de backend.

## Testes
- `test/data/repositories/kan_170_194_roteiro_instancia_test.dart`: itinerário 5/3/6/3/5 com «Transição para Porto» no dia 1; sincronizar antes e depois do GET do itinerário mantém paradas, transição e `numParadas` na instância que a aba segura (falhava antes da correção).
- `test/ui/features/roteiro_lista/kan_170_194_textos_paradas_test.dart`: 0, 1 e 2 paradas em pt_BR, pt e en.
- `viagens_repository_api_test.dart`: cenários «sem roteiro» limpam as paradas antes de sincronizar (o sincronizar já não apaga paradas lidas).

## Como testar (stage)
- **KAN-170 AC-O1:** abrir a Home, abrir a viagem, aba Roteiro: os chips e o título do dia mostram o número de paradas da API, a lista tem as paradas, sem «Dia livre por enquanto». Voltar à Home e reabrir: continua igual.
- **KAN-194 AC-O4/AC-O2:** Lisboa+Porto, dia 1: lista com a «Transição para Porto» (cartão de transição) e as paradas.
