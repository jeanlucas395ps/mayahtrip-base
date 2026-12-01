# Busca de cidade no passo 1 — Nova viagem (KAN-115)

- Slug: `busca-cidade-passo1`
- Status: `rascunho`
- Data: 2026-12-01
- Última atualização: 2026-12-01
- Responsável: produto
- Repositório: `mayahtrip-app`
- Docs relacionados: `.docs/BUSINESS/14-nova-viagem.md` (se existir), `.docs/BUSINESS/BUSINESS.md`
- Specs relacionadas: `nova-viagem` (`.specs/016-nova-viagem.md`), `layout-nova-viagem` (`.specs/078-layout-nova-viagem.md`), `modo-convidado` (`.specs/041-modo-convidado.md`)
- ADRs relacionados: nenhum

## 1. Contexto

No passo 1 do assistente (“Para onde você vai?”), o campo “Buscar cidade” aceita o texto e ganha foco, porém a lista não é filtrada, nenhum resultado é mostrado e nenhuma chamada de rede é feita. A grade “POPULARES AGORA” permanece idêntica e o estado “{texto} — Adicionar como destino” não aparece. A API pública de busca funciona (HTTP 200 em `/v1/geography/cities?q=...`), logo a falha está no app (busca não disparada ou resultado descartado).

Quem sente: toda pessoa que tenta criar viagem com destinos fora das 6 cidades populares (ex.: Lisboa). Impacto: quebra o fluxo crítico “Criar viagem em 4 passos” (QA.md §4, item 5).

Fatos observados em staging (web): sem erro no console; rede sem requests de busca após carregar populares; API de busca responde corretamente para exemplos “Lisb”, “Lisboa”, “zzzzqq”.

## 2. Necessidade de negócio

Desbloquear o fluxo de criação de viagem permitindo buscar e selecionar qualquer cidade suportada, não apenas as populares. Sucesso = AC desta spec passando em staging (viewport 390×844 e desktop 1366×768).

## 3. Objetivo e resultado observável

Quando a pessoa digitar no campo “Buscar cidade”, o app chama a API de cidades e atualiza a lista com os resultados; se não houver resultados, oferece “{texto} — Adicionar como destino”. Ao escolher um destino, o botão Continuar fica ativo e o passo 2 abre com a cidade escolhida.

## 4. Usuários e permissões

| Persona/papel | O que pode fazer | Restrições |
| ------------- | ---------------- | ---------- |
| Convidado | Buscar e escolher cidade no passo 1 | Sem login; usa endpoint público |
| Demais papéis | Igual ao convidado nesta tela | Sem permissão diferenciada |

## 5. Escopo

### 5.1 Dentro do escopo

- Disparar busca de cidades pelo texto digitado (nome ou país) no passo 1.
- Substituir “POPULARES AGORA” por lista de resultados enquanto houver texto de busca.
- Exibir a opção “{texto} — Adicionar como destino” quando a API não retornar itens.
- Manter chips/destinos já escolhidos enquanto a busca está ativa.
- Estados: carregando e erro de rede da busca localizados nesta área.

### 5.2 Fora de escopo

- Ordenação de relevância além do que a API retornar (ex.: ranking fino).
- Tradução/normalização de nomes de cidades e países.
- Alterar visual/layout além do que já está definido em `layout-nova-viagem`.

## 6. Comportamento esperado

- Campo “Buscar cidade” no passo 1:
  - Texto vazio: mostra “POPULARES AGORA” conforme `nova-viagem`.
  - Texto não vazio: lista de cidades que contêm o texto (no nome ou país), obtidas via `GET /v1/geography/cities?q={texto}&idioma={locale}&page=1&pageSize=10` (endpoint público).
  - Nenhum resultado: mostra exatamente “{texto} — Adicionar como destino”.
- A lista de resultados ocupa o lugar da grade de populares somente enquanto houver texto.
- Seleção:
  - Escolher uma cidade cria/mostra o chip correspondente.
  - Botão “Continuar” fica ativo quando houver ≥ 1 destino escolhido e avança para o passo 2 com a(s) cidade(s) escolhida(s).
- Erro de rede:
  - Sem rede (offline simulado) ao digitar: mostra estado de erro localizado (com mensagem amigável e ação de tentar novamente), sem ecrã em branco.

Observações:
- O parâmetro `idioma` usa o idioma atual da interface (`pt-BR`, `en`, `es`).
- A implementação pode usar debounce e limiar mínimo de caracteres, desde que os AC continuem válidos (ver Perguntas em aberto).

## 7. Critérios de aceite

- [ ] **AC-O1** — Dado o convidado no passo 1 e o campo “Buscar cidade” vazio, quando digita “Lisboa”, então é feito `GET /v1/geography/cities?q=Lisboa` e a lista passa a mostrar “Lisboa · Portugal” no topo, no lugar da grade “POPULARES AGORA”; verificado por print do ecrã + HAR/log (método, path, status 200) em staging (390×844, `pt-BR`).
- [ ] **AC-O2** — Dado o campo com “Lisboa” e a cidade escolhida, quando toca em Continuar, então o botão está ativo e o passo 2 abre com a cidade escolhida (chip/nome); verificado por print do passo 1 com chip e do passo 2.
- [ ] **AC-O3** — Dado o campo “Buscar cidade”, quando digita “zzzzqq”, então aparece a opção “zzzzqq — Adicionar como destino” e nenhuma cidade popular; verificado por print.
- [ ] **AC-O4** — Dado sem rede (offline simulado), quando digita “Lisboa”, então é mostrado um estado de erro localizado e acionável, sem ecrã em branco; verificado por print + nota do modo offline usado.
- [ ] **AC-D1 (desejável)** — Dada a lista de resultados, quando o utilizador digita “Rom”, então Roma (Itália) aparece antes de homónimos pouco relevantes usando `isRelevant/relevantSort` da API; verificado por print.

## 8. Premissas e decisões

| ID  | Tipo     | Descrição | Dono | Validação |
| --- | -------- | --------- | ---- | --------- |
| P-1 | premissa | Debounce de ~300 ms e limiar mínimo de 2 caracteres na busca; valores exatos a confirmar | app/produto | inspeção e revisão de produto |
| D-1 | decisão  | “POPULARES AGORA” só aparece quando o campo estiver vazio; com texto, mostra apenas resultados/“Adicionar como destino” | produto | inspeção em staging |
| P-2 | premissa | `idioma` segue o locale atual da UI (`pt-BR`, `en`, `es`) | app | inspeção do request |

## 9. Impactos

| Área                   | Impacto |
| ---------------------- | ------- |
| Arquitetura/contratos  | Chamada ao endpoint público `GET /v1/geography/cities` no app Flutter |
| Dados                  | Sem persistência nova; seleção mantida em memória como já definido em `nova-viagem` |
| UI/UX e acessibilidade | Estados de carregando/erro localizados e acessíveis; não altera layout fora do necessário |
| Segurança              | Sem segredo: endpoint público; sem token |
| Observabilidade        | Opcionalmente log local para diagnóstico; sem telemetria obrigatória |

## 10. Plano de testes

- Widget/unitário: ViewModel/Repositório do passo 1 dispara busca ao digitar e atualiza estado (sucesso/sem resultado/erro).
- Integração: simular resposta do endpoint e offline.
- Manual no frame 390×844: reproduzir AC-O1 a AC-O4 em `web.mayahtrip.com` (também 1366×768).
- Casos de borda: texto vazio, um caractere (sem disparo, se mantido), “zzzzqq” (sem itens), offline, retorno lento.

## 11. Riscos e rollback

| Risco | Probabilidade | Impacto | Mitigação |
| ----- | ------------- | ------- | --------- |
| Chamar a API a cada tecla prejudicar UX | média | médio | Debounce e limiar mínimo (P-1) |
| Erro de rede sem tratamento causar ecrã vazio | baixa | alto | Estado de erro localizado obrigatório (AC-O4) |

- Rollback: desligar a busca (voltar ao comportamento anterior) mantendo populares/chips.
- Critério para abortar: indisponibilidade prolongada da API de cidades que impeça validar AC-O1/AC-O3.

## 12. Perguntas em aberto

| Pergunta | Bloqueante? | Dono | Prazo |
| -------- | ----------- | ---- | ----- |
| Qual limiar mínimo de caracteres e duração exata do debounce? | não | produto | antes do refine-spec |
| “{texto} — Adicionar como destino” cria chip de destino livre (sem `cityId`)? Como isso aparece no passo 2? | não | produto | antes do refine-spec |
| Page/pageSize fixos (1/10) atendem? Deve paginar lista longa? | não | produto | antes do refine-spec |

## 13. Resultado

Pronto quando os AC obrigatórios passam em staging (390×844 e 1366×768), com a busca funcionando e estados de vazio/erro corretos.

## 14. Definition of Ready

- [ ] Problema, usuário e valor claros
- [ ] Escopo e fora de escopo explícitos
- [ ] Critérios de aceite mensuráveis (`AC-*`)
- [ ] Premissas com dono e validação
- [ ] Impactos mapeados
- [ ] Plano de testes definido
- [ ] Riscos e rollback definidos
- [ ] Sem pergunta bloqueante em aberto
- [ ] Spec revisada com `refine-spec`
- [ ] Aprovada pelo responsável
