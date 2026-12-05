# [Maya][app-v2] Conversar com a Maya na viagem com histórico, boas-vindas, envio e erros (KAN-198)

- Slug: `kan-198-app-chat-maya-drawer`
- Status: `rascunho`
- Data: 2026-12-05
- Última atualização: 2026-12-05
- Responsável: Developer MayahTrip
- Repositório: `mayahtrip-app`
- Docs relacionados: `.docs/BUSINESS/27-maya.md`, `.specs/029-maya.md`, `.specs/091-layout-maya.md`; DECISOES-JEAN item 18 (KAN-127)
- Specs relacionadas: `kan-196-maya-agente-ativo-erros-claros` (`166-…`), `kan-197-maya-contexto-historico-boas-vindas` (`167-…`), `126-kan-127-maya-convidado`, `134-kan-148-maya-convidado-offline-i18n`
- Issue: [KAN-198](https://mayahtripdev.atlassian.net/browse/KAN-198) · story [KAN-195](https://mayahtripdev.atlassian.net/browse/KAN-195) · épico [KAN-188](https://mayahtripdev.atlassian.net/browse/KAN-188)
- Dependência: `166-…` e `167-…` (rotas da conversa da viagem, códigos de erro)

## 1. Contexto

**Problema:** dentro da viagem, o app cria uma conversa nova a cada «Nova», lista sessões soltas e trata erros só pelo status HTTP. Não carrega as boas-vindas do servidor, não limita os 2000 caracteres e não permite limpar a conversa.

**Quem sente:** viajante PRO no drawer da viagem; QA no mayahtrip-hml.

**Fatos:** a api-v2 (KAN-197) tem 1 conversa por (usuário, viagem) em `GET/DELETE /v1/maya/trips/:tripId/conversation` e `POST /v1/maya/trips/:tripId/messages`. Os códigos são `invalid_message` (422), `maya_unavailable` (503), `agent_missing` (409) e `quota_exceeded` (429). No app novo a Maya **não edita o roteiro** (Jean, 05/12): é só conversa.

## 2. Necessidade de negócio

P0 do Jean: a conversa com a Maya na viagem é o centro do PRO.

## 3. Objetivo e resultado observável

1. Abrir a Maya da viagem mostra o histórico ou as boas-vindas do servidor (com o nome).
2. Enviar mostra a bolha na hora, «Maya está escrevendo…» e a resposta.
3. Campo vazio ou > 2000 caracteres não envia; o contador aparece.
4. Erros traduzidos: indisponível → bolha de erro com «Tentar de novo» (reenvia a mesma mensagem); sem agente → aviso do KAN-182; sem rede → aviso offline e reenvio; 422 → mensagem no campo; cota → aviso.
5. Limpar conversa com confirmação; volta às boas-vindas.
6. Gostei/não gostei nas respostas da Maya (AC-D1).

## 4. Usuários e permissões

| Persona/papel | O que pode fazer | Restrições |
| ------------- | ---------------- | ---------- |
| Participante da viagem logado | Ver, enviar, limpar e avaliar a própria conversa da viagem | A Maya só conversa, não altera dados |
| Convidado (KAN-127) | Ver a Maya e receber a mensagem genérica com «Entrar» | Nunca chama a API |
| QA | App web + rede | Sem tokens nas evidências |

## 5. Escopo

### 5.1 Dentro do escopo

- `MayaApi`: `lerConversaDaViagem`, `enviarNaViagem`, `limparConversaDaViagem`, `opinar`, com `MayaApiException` (status + code).
- `MayaViewModel`: modo viagem (carregar, enviar, reenviar, limpar, feedback, erros por código).
- `MayaSheet`: no modo viagem, «Limpar» com diálogo em vez de «Nova» e das sessões; contador 2000; indicador de escrita; bolha de erro; botões de feedback.
- i18n em pt, pt_BR, en e es.

### 5.2 Fora de escopo

- Qualquer edição de viagem ou roteiro pela Maya; botões para alterar paradas.
- Maya fora da viagem (Home): continua com as conversas atuais.
- Streaming de tokens.

## 6. Comportamento esperado

- **Abrir (viagem, logado):** GET da conversa da viagem. Com `welcome: true` mostra a mensagem do servidor; senão as mensagens em ordem. Se o GET falhar, mantém a saudação local.
- **Enviar:** apara o texto; vazio ou > 2000 → não envia. Bolha do usuário + indicador → POST → resposta (com `messageId` para o feedback).
- **Erros:** `maya_unavailable`/5xx → `mayaErroServidor` com «Tentar de novo»; `agent_missing` → `mayaErroSemAgente` com «Tentar de novo» (KAN-182); sem rede ou timeout → `mayaErroRede` com «Tentar de novo»; `invalid_message` → sem bolha de erro, a bolha do usuário sai, o texto fica no campo e aparece `mayaMensagemInvalida` sob o campo; `quota_exceeded` → `mayaErroCota`, sem reenvio. «Tentar de novo» tira a bolha de erro e reenvia a mesma pergunta.
- **Limpar:** diálogo de confirmação → DELETE → novo GET (boas-vindas).
- **Feedback:** gostei = rating 5, não gostei = rating 1, em `POST /v1/maya/messages/:id/feedback`. Marca o botão escolhido; uma avaliação por mensagem na sessão.

## 7. Critérios de aceite

- [ ] **AC-O1** — PRO abre a Maya da viagem pela 1.ª vez → boas-vindas com o nome (vindas do GET); teste de widget + (hml) screenshot.
- [ ] **AC-O2** — 2 perguntas, fechar e reabrir → 4 mensagens na ordem; teste do VM/widget com API fake + (hml) screenshots.
- [ ] **AC-O3** — OpenAI indisponível → bolha de erro traduzida com «Tentar de novo»; com a OpenAI de volta, tocar traz a resposta; teste + (hml) screenshots.
- [ ] **AC-O4** — 390x844, pt/en/es e tema escuro, resposta longa → sem overflow e legível; teste de widget + (hml) screenshots.
- [ ] **AC-O5** — Convidado envia → mensagem genérica sem IA + «Entrar» (KAN-127); teste existente + (hml) screenshot.
- [ ] **AC-D1** — Gostei/não gostei → `POST /v1/maya/messages/:id/feedback` 2xx; teste da API + (hml) log de rede mascarado.

## 8. Premissas e decisões

- O reenvio depois de `maya_unavailable` volta a mandar a mesma pergunta. A api-v2 (KAN-196) já gravou a 1.ª tentativa, então o histórico pode mostrar a pergunta duas vezes. É comportamento do backend, registrado para o QA e o Jean.
- Mapeamento de feedback 5/1 (o DTO aceita 1–5).

## 9. Testes

- `test/ui/features/maya/kan_198_chat_maya_viagem_test.dart` (VM, widget, API fake).
- Regressão: testes de Maya existentes (KAN-126/127/148/182).
