# 195 — KAN-153 (retrabalho QA 10551): invariante das transições em todos os caminhos que gravam paradas

**Repo:** mayahtrip-backend (roteiro: `domain/normalizacao-dia.ts`, `application/geracao-progressiva.service.ts`)
**Branch:** fix/kan-153-transicao-invariante-stage (a partir da origin/stage; sem merge da stage em nada). A entrega na main vai com o grupo da KAN-187.

## Problema (QA 10551)
- Porto + Sintra, 3 dias (12–14/07), Tranquilo: o dia 1 terminava com «16:00 Transição para Sintra» sem nada depois; Sintra só aparecia no dia 3, que começava com outra transição.
- Lisboa, 4 dias, Tranquilo: o dia 3 terminava com «17:30 Transição para Sintra» sem paradas depois.
- Porto + Sintra, Equilibrado: «Cervejaria Ramiro» (Lisboa) saía como parada do Porto, sem lugar ligado.

## Causa
1. A regra da spec 192 (bate-volta só com paradas no destino depois) rodava **antes** do teto por ritmo e do ajuste de horários. O teto (Tranquilo = 3) fica com as primeiras visitas do dia; quando o modelo põe 3 visitas na cidade de partida e as de Sintra depois da transição, o teto corta as de Sintra e a transição fica solta. O ajuste de horários também tira paradas que passam das 23:30, com o mesmo efeito.
2. A regra só valia para bate-volta. No Porto + Sintra, Sintra é **destino** da viagem, e a transição entre destinos não tinha regra nenhuma; além disso, a cidade «onde se dorme» passava a ser Sintra por causa da transição solta, e o dia 2 começava em Sintra sem lá ter chegado.
3. O caminho do complemento/mínimo (KAN-191) roda depois da normalização e não reaplicava nada.
4. Ramiro: o modelo marcou um lugar de Lisboa com `city: "Porto"`. A KAN-192 recusa (corretamente) ligar o lugar de Lisboa a uma parada do Porto, por isso ficava `not_found`, mas a parada continuava no dia.

## Decisão (invariante, último passo antes de gravar)
`garantirTransicoes()` (puro, idempotente) roda no fim de `normalizarDia` (depois do teto e do ajuste de horários), de novo depois do complemento/mínimo e dentro de `inserirAtividadesDoDia` (o único ponto que grava paradas da IA: dia normal, complemento, fallback e timeout). Toda transição precisa de pelo menos uma parada (não transição) **depois dela na cidade de chegada**, ou de uma transição seguinte, mantida, que parta dessa cidade. Senão sai do dia. Daí as 3 regras do QA:
1. a transição nunca é a última parada do dia;
2. troca de destino sem paradas no destino nesse dia sai do dia: o viajante dorme na origem e, no dia em que o roteiro chega à cidade, a normalização desse dia põe a transição no início (transição sintética da KAN-189). Uma «Transição para X» estando já em X (porque a chegada foi adiada) também sai, porque não muda de cidade;
3. bate-volta só fica com paradas no destino depois dela.

Complementos:
- Se o dia termina sem nada que mude de cidade, a cidade final é a de partida (antes era a cidade para onde a transição removida apontava).
- O «Dia livre» (resposta vazia) fica na cidade onde o viajante dormiu, e não na `city` declarada pelo modelo (evita trocar de destino sem transição).
- Parada com `city` igual a um destino mas com coordenadas do modelo a mais de 150 km desse destino (`DISTANCIA_BATE_VOLTA_MAX_KM`, KAN-192) sai do dia (ex.: Ramiro, ~274 km do Porto). Sem coordenadas não há como medir e a parada continua como hoje (`not_found`, sem lugar errado ligado).

**Interpretação da regra 2:** a transição entre destinos continua podendo ficar no meio do dia quando há paradas no destino depois dela (o QA aprovou isso no Equilibrado, AC-O2 da KAN-189). O que não pode é a chegada ficar no fim de um dia sem paradas no destino. Não há conflito com a KAN-191: transição não conta para o mínimo, e removê-la não tira visitas.

## Testes
- `domain/normalizacao-dia.kan153.spec.ts`: os cenários exatos do QA (incluindo a saída final que o QA viu), corte pelo ajuste das 23:30, transição redundante, cadeias de transições, idempotência; **propriedade**: 5 cenários × 400 saídas aleatórias do modelo (seed fixo) = 2000 dias, verificando as regras, o teto e a ordem dos horários.
- `application/geracao-progressiva.kan153.spec.ts`: o pipeline real `rodar` (normalização → complemento → INSERT) com a OpenAI simulada e o SQL mockado: Porto + Sintra 3 dias Tranquilo, Lisboa 4 dias Tranquilo, caminho do complemento, Ramiro; **propriedade**: 4 cenários × 200 gerações aleatórias (com complementos aleatórios) = 800 roteiros, verificando nas paradas gravadas as regras 1–3 entre dias (onde se dorme) e o teto.
- Os mesmos testes dos cenários do QA e de propriedade falham na origin/stage anterior (7 de 8) e passam com a correção.

## Limites
Sem chamar a OpenAI real (sem segredos): o modelo é simulado com as saídas que reproduzem o que o QA viu e com saídas aleatórias. A regra do Ramiro depende de o modelo mandar coordenadas.

## Como testar (stage)
Gerar várias vezes Porto + Sintra 3 dias e Lisboa 4 dias, nos ritmos Tranquilo e Equilibrado. Nenhum dia termina com transição; toda transição tem paradas na cidade de chegada depois dela; quando a chegada a um destino passa para o dia seguinte, esse dia começa com a transição; o teto por ritmo continua (transição fora da contagem, decisão 10547). No Porto, nenhuma parada de Lisboa (ex.: Cervejaria Ramiro) quando o modelo mandar coordenadas.
