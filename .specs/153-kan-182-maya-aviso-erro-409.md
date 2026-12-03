# [Bug][app-v2] Maya: aviso de erro em 409/5xx/timeout; botão Enviar acessível (KAN-182)

- Slug: `kan-182-maya-aviso-erro-409`
- Status: `rascunho`
- Data: 2026-12-03
- Última atualização: 2026-12-03
- Responsável: Developer MayahTrip
- Repositório: `mayahtrip-app`
- Docs relacionados: `.docs/BUSINESS/27-maya.md`, `.docs/QA.md` §3 App, `.docs/ARCHITECTURE.md`
- Specs relacionadas: `maya` (`029-…`); `kan-127-maya-convidado` (`126-…`); `kan-148-maya-convidado-offline-i18n` (`134-…`); irmãs deste lote: `kan-176-patch-trips-destinations`, `kan-178-credenciais-dom-pos-login`, `kan-185-places-reviews-multipart`, `kan-158-display-name-generico`, `kan-160-capas-places-placeholder`, `kan-169-home-arranque-pedidos`, `kan-171-contraste-roxo-tema-escuro`, `kan-173-i18n-en-es-catalogo`, `kan-175-compartilhar-ui-convidado`
- ADRs relacionados: nenhum (decisão Jean 03/12 07:29 — só aviso no app; sem agente HML)
- Issue: [KAN-182](https://mayahtripdev.atlassian.net/browse/KAN-182) · lote 03/12
- Dependência: nenhuma

## 1. Contexto

**Problema:** conta autenticada tenta falar com a Maya; `POST /v1/maya/conversations` devolve **409** «Nenhum agente ativo» e o app **falha em silêncio** (sem aviso; a pergunta some ou não dá para reenviar com feedback).

**Quem sente:** utilizador autenticado em HML sem agente Maya activo; QA.

**Fatos / decisão:**

1. API 409 com mensagem «Nenhum agente ativo» (e possíveis 5xx) não são tratados na UI.
2. **Decisão Jean (DECISOES-JEAN.md, 03/12 07:29):** fazer **só** o aviso de erro no app; **não** configurar agente da Maya no HML; **não** alterar secrets; **não** ligar agente.
3. Por isso **AC-O1** da issue (HML com agente activo e a Maya responde) fica **fora** desta entrega.
4. Escopo desta fatia: **AC-O2** e **AC-O3**; timeout com o mesmo aviso se já houver padrão no app, sem alargar o AC.

## 2. Necessidade de negócio

Quando a Maya não pode responder (agente ausente, 5xx, timeout), o utilizador precisa de feedback claro e de poder reenviar a pergunta — sem depender de ops a configurar HML nesta entrega.

## 3. Objetivo e resultado observável

1. API 409 ou 5xx (e timeout se o padrão já existir) → aviso de erro visível; a pergunta do utilizador **permanece** para reenviar.
2. Botão de enviar com nome acessível **«Enviar»**.
3. Sem pedidos de config de agente HML, secrets ou ligação de agente nesta fatia.

## 4. Usuários e permissões

| Persona/papel | O que pode fazer | Restrições |
| ------------- | ---------------- | ---------- |
| Conta autenticada | Abrir Maya, enviar pergunta, ver erro e reenviar | Sem agente HML nesta entrega |
| Convidado | Fora — fluxo local KAN-127/148 | Não usa POST conversations de IA |
| QA | Forçar 409/5xx/timeout e validar aviso | staging / mock |

## 5. Escopo

### 5.1 Dentro do escopo

- **App (`mayahtrip-app`):** ao receber 409 ou 5xx de criação/envio da conversa Maya (`POST /v1/maya/conversations` e endpoints de mensagem já usados pelo fluxo autenticado), mostrar aviso de erro e manter o texto da pergunta no campo (ou na lista) para reenvio.
- Se o app já tiver padrão de timeout de rede para a Maya / HTTP, aplicar o **mesmo** aviso; não inventar AC novo de timeout.
- Botão de enviar com `Semantics` / `tooltip` / `aria-label` acessível **«Enviar»** (chave ARB).
- Teste de widget cobrindo 409 → aviso + pergunta preservada; acessibilidade do botão.

### 5.2 Fora de escopo

- **AC-O1** — HML com agente activo e Maya a responder.
- Configurar agente Maya no HML, secrets, feature flags de agente, painel ops.
- Fluxo convidado (KAN-127 / KAN-148) — já tem mensagem local de login.
- Redesign da folha Maya.
- Specs irmãs deste lote.

## 6. Comportamento esperado

1. Utilizador autenticado envia pergunta; API responde **409** (ou 5xx) → aparece aviso de erro (toast ou mensagem na conversa, alinhado ao padrão de erro do app); o texto da pergunta permanece editável/reenviável.
2. Timeout de rede (se já houver interceptor/padrão): mesmo aviso; pergunta preservada.
3. Botão de envio anuncia «Enviar» a leitores de tela.
4. Não se exige resposta da Maya com IA nesta entrega.

## 7. Critérios de aceite

### Obrigatórios (AC-O)

- [ ] **AC-O2** — Dado conta autenticada e a API a devolver **409** ou **5xx** no fluxo de conversa Maya, quando o utilizador envia uma pergunta, então o app mostra aviso de erro e a pergunta permanece para reenviar; verificado por teste de widget (mock HTTP) + inspeção; ambiente: staging / widget.

- [ ] **AC-O3** — Dado a folha da Maya aberta, quando o botão de enviar é inspecionado por acessibilidade, então o nome acessível é **«Enviar»**; verificado por teste de semantics / inspeção; ambiente: widget / staging.

### Fora desta entrega (issue AC-O1)

- ~~AC-O1 — HML com agente activo e Maya responde~~ — **excluído** por decisão Jean 03/12 07:29.

### Desejáveis (AC-D)

- não se aplica — o pedido não define AC-D para esta issue.

## 8. Premissas e decisões

| ID  | Tipo     | Descrição | Dono | Validação |
| --- | -------- | --------- | ---- | --------- |
| D-1 | decisão  | Só aviso no app; não configurar agente HML nem secrets. | Jean 03/12 07:29 | escopo / AC-O1 fora |
| D-2 | decisão  | 409 e 5xx → aviso + pergunta preservada. | Pedido KAN-182 | AC-O2 |
| D-3 | decisão  | Timeout usa o mesmo aviso se já houver padrão; sem alargar AC. | Pedido KAN-182 | plano de testes |
| D-4 | decisão  | Nome acessível do botão: «Enviar». | Pedido KAN-182 | AC-O3 |
| P-1 | premissa | Copy exacta do aviso pode reutilizar chave existente de «Não consegui responder…» / erro de rede autenticado — desde que não conflite com a regra do convidado em BUSINESS/27. | Developer | revisão ARB |

## 9. Impactos

| Área                   | Impacto |
| ---------------------- | ------- |
| Arquitetura/contratos  | Tratamento de erro HTTP no cliente Maya |
| Dados                  | Nenhum |
| UI/UX e acessibilidade | Aviso + label «Enviar» |
| Segurança              | Sem secrets / ops HML |
| Observabilidade        | Opcional: log do status HTTP no cliente (não exigido) |

## 10. Plano de testes

- Widget: mock 409 e 5xx → assert aviso + campo/pergunta preservados.
- Widget: semantics do botão = «Enviar».
- Manual: staging sem agente → enviar → ver aviso (evidência AC-O2).
- Timeout: só se o harness já permitir; senão documentar no PR que o caminho partilha o handler de erro de rede.
- Casos de borda: convidado não regressa (continua mensagem local, sem o genérico proibido).

## 11. Riscos e rollback

| Risco | Probabilidade | Impacto | Mitigação |
| ----- | ------------- | ------- | --------- |
| Confundir copy do convidado com a de autenticado | média | média | Ramos separados; regressão KAN-127 |
| QA esperar Maya «a funcionar» em HML | alta | baixa | AC-O1 explícito fora; PR/descrição |

- Rollback: reverter commit do app.
- Critério para abortar: se o produto exigir AC-O1 nesta sprint — devolver a Jean; não configurar HML nesta fatia.

## 12. Perguntas em aberto

| Pergunta | Bloqueante? | Dono | Prazo |
| -------- | ----------- | ---- | ----- |
| Copy exacta do aviso autenticado (ARB) quando 409 «Nenhum agente ativo»? | não | produto / app | alinhar no PR; padrão de erro basta para AC-O2 |

## 13. Resultado

Em 409/5xx (e timeout se já houver padrão), a Maya autenticada mostra aviso, preserva a pergunta e o botão de envio tem nome acessível «Enviar», sem configurar agente HML.

## 14. Definition of Ready

- [x] Problema, usuário e valor claros
- [x] Escopo e fora de escopo explícitos
- [x] Critérios de aceite mensuráveis (`AC-*`)
- [x] Premissas com dono e validação
- [x] Impactos mapeados
- [x] Plano de testes definido
- [x] Riscos e rollback definidos
- [x] Sem pergunta bloqueante em aberto
- [ ] Spec revisada com `refine-spec`
- [ ] Aprovada pelo responsável
