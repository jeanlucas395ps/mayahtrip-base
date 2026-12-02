# [QA][app-v2] Tratar a Maya para o convidado em vez de «Não consegui responder agora» (KAN-127)

- Slug: `kan-127-maya-convidado`
- Status: `rascunho`
- Data: 2026-12-02
- Última atualização: 2026-12-02 (follow-up KAN-148: cabeçalho offline falso + chips/placeholder i18n — ver `134-kan-148-maya-convidado-offline-i18n`)
- Responsável: Developer MayahTrip
- Repositório: `mayahtrip-app`
- Docs relacionados: `.docs/BUSINESS/04-modo-convidado.md` (Maya / convidado), `.docs/BUSINESS/27-maya.md` (chips, atalhos, erros), `.docs/QA.md`, `.docs/DESIGN.md`, `.docs/DESIGN_SYSTEM.md`
- Specs relacionadas: `maya` / layout Maya; follow-up QA `kan-148-maya-convidado-offline-i18n` (KAN-148); irmãs desta fila: `kan-119-feed-publico-convidado`, `kan-132-feed-em-alta-convidado`, `kan-129-catalogo-lugares-hml`
- ADRs relacionados: nenhum
- Issue: [KAN-127](https://mayahtripdev.atlassian.net/browse/KAN-127) · épico [KAN-7](https://mayahtripdev.atlassian.net/browse/KAN-7)
- Dependência: nenhuma

## 1. Contexto

**Problema:** como convidado, tocar no chip «Como crio uma viagem?» faz a Maya responder «Não consegui responder agora. Tente de novo em instantes.» sem nenhuma chamada à API visível no browser. O erro genérico esconde a causa (falta de conta) e é pior do que pedir login.

**Impacto:** o primeiro uso da Maya por convidado falha; não há como saber que é por falta de conta.

**Fatos observados (staging, convidado, pt-BR, viewport 390×844):**

1. «Explorar como convidado» → «Dúvidas? Maya» → chip «Como crio uma viagem?» → resposta imediata «Não consegui responder agora…».
2. Sem pedido de rede a `POST /maya/...`; sem erro no consola (só debug do loader Flutter).

**Hipótese (não bloqueante):** guest sem token; o cliente falha antes de chamar a API e cai no catch genérico.

Evidência QA: `64-maya-resposta.png`. Build: `flutter_bootstrap.js?v=20261201182651-…`.

## 2. Necessidade de negócio

O convidado **não** usa a Maya com IA. Pode abrir a folha e enviar chip/texto, mas recebe uma resposta local clara a pedir login — nunca o erro genérico. Decisão de produto do Jean (02/12/2026 10:58), acima da ambiguidade da issue (atalho vs. folha de conta).

## 3. Objetivo e resultado observável

Como convidado, chip ou mensagem na Maya nunca mostra «Não consegui responder agora»; aparece mensagem local a pedir login com botão que leva ao login; erro de rede real (offline) usa mensagem distinta com «Tentar de novo».

## 4. Usuários e permissões

| Persona/papel | O que pode fazer | Restrições |
| ------------- | ---------------- | ---------- |
| Convidado | Abrir a Maya; tocar chips; digitar e enviar | Sem chamada à API/IA da Maya; só resposta local a pedir login + botão para login |
| Conta autenticada | Fluxo Maya normal (fora do núcleo desta fatia, excepto AC-O2 de erro de rede) | Cotas Free/PRO fora de escopo |
| QA | Validar AC-O com print | 390×844 e 1366×768; pt-BR |

## 5. Escopo

### 5.1 Dentro do escopo

- **Somente app** (`mayahtrip-app`): comportamento da Maya **sem sessão**.
- Qualquer envio do convidado (chip ou texto): **resposta local** (sem IA, sem API), pedindo login, com **botão que leva ao ecrã de login**.
- Garantir que **nunca** aparece «Não consegui responder agora. Tente de novo em instantes.» neste fluxo de convidado.
- Erro de rede real (offline): mensagem **distinta** com acção «Tentar de novo» (AC-O2 da issue).
- Strings via `gen_l10n` (`pt-BR`, `en`, `es`).

### 5.2 Fora de escopo

- Cota diária (429) para contas.
- Qualidade das respostas da IA.
- Atalhos «+ Criar viagem agora» / cartões de lugar / «Lançar um gasto» **para o convidado** (Jean: convidado não usa a Maya; não é a opção (a) da issue).
- Folha «Crie sua conta…» como substituto da resposta na Maya (Jean: mensagem local + botão para **login**, não a folha de conta neste fluxo).
- Specs irmãs: `kan-119-feed-publico-convidado`, `kan-132-feed-em-alta-convidado`, `kan-129-catalogo-lugares-hml`.

## 6. Comportamento esperado

1. Convidado abre «Dúvidas? Maya». A folha pode abrir (chips e campo visíveis).
2. Toque num chip **ou** envio de texto:
   - o cliente **não** chama `POST /maya/...` nem qualquer endpoint de IA;
   - a Maya mostra uma **mensagem genérica local** a pedir login (idioma da UI);
   - a mensagem inclui um **botão** que navega para o **login** (`01-login.md`);
   - **não** aparece «Não consegui responder agora. Tente de novo em instantes.».
3. Em erro real de rede (offline), ao enviar mensagem: mensagem de erro de rede **distinta** do genérico acima, com «Tentar de novo» (AC-O2). Para convidado, o caminho feliz é sempre local; o AC-O2 cobre o caso em que o cliente detecta offline / falha de rede sem cair no catch genérico antigo.
4. Conta autenticada: comportamento de chips/atalhos de `27-maya.md` permanece (fora do núcleo guest).

## 7. Critérios de aceite

### Obrigatórios (AC-O)

- [ ] **AC-O1** — Dado convidado com a Maya aberta, quando toca num chip, então não aparece «Não consegui responder agora»; aparece a resposta local a pedir login com botão que leva ao login; verificado por print; ambiente: staging `web.mayahtrip.com`, viewport 390×844, pt-BR.

- [ ] **AC-O2** — Dado erro real de rede (offline), quando envia uma mensagem, então mensagem distinta de erro de rede com «Tentar de novo»; verificado por print; ambiente: staging `web.mayahtrip.com`, viewport 390×844, pt-BR.

### Desejáveis (AC-D)

- não se aplica — a issue não define AC-D.

### Como validar (issue)

- Percorrer cada AC-O (PASS/FAIL + evidência); AC-D N/A.
- Aprovação só se todos os AC-O passarem.
- Ambientes: `web.mayahtrip.com` (390×844 e desktop 1366×768) e, quando houver build de loja, iOS/Android.

## 8. Premissas e decisões

| ID  | Tipo     | Descrição | Dono | Validação |
| --- | -------- | --------- | ---- | --------- |
| D-1 | decisão | O convidado **não** usa a Maya (IA). Pode abrir e mandar mensagem; a Maya responde com mensagem **genérica local** (sem IA nem API), pedindo login, com botão que leva ao **login**. Nunca o erro «Não consegui responder agora». | Jean (produto), 02/12/2026 10:58 | AC-O1; BUSINESS/04 e 27 |
| D-2 | decisão | Opção (a) da issue (atalhos BUSINESS/27 para guest) e opção (b) (folha «Crie sua conta…» no lugar da resposta) **não** são o caminho adoptado; vale D-1. | Jean | §5 / §6 |
| P-1 | premissa | Texto exacto pt-BR/en/es da mensagem local e do rótulo do botão pode fechar-se na implementação ARB se produto não entregar copy antes; comportamento (pedir login + botão → login) é obrigatório. | copy / app | AC-O1 + pergunta |
| P-2 | premissa | Endpoints Maya no backend continuam autenticados; esta fatia não exige rota pública Maya. | api | inspeção rede guest |

## 9. Impactos

| Área                   | Impacto |
| ---------------------- | ------- |
| Arquitetura/contratos  | ramo guest na Maya sem chamada HTTP; botão → rota de login |
| Dados                  | nenhum no servidor |
| UI/UX e acessibilidade | balão de resposta local + botão; sem emoji; ARB |
| Segurança              | sem token guest; sem expor API Maya |
| Observabilidade        | opcional: log local de «maya_guest_blocked» (não exigido) |

## 10. Plano de testes

- Widget/unitário: guest + chip → mensagem local + botão; assert que o repositório Maya **não** é chamado; offline → copy de rede com «Tentar de novo».
- Integração: não se aplica (sem API neste fluxo guest).
- Manual 390×844: Explorar como convidado → Maya → chip «Como crio uma viagem?» → print; toque no botão → login. Offline (DevTools) → print AC-O2. Desktop 1366×768: regressão.
- Casos de borda: texto livre além dos chips; segundo envio na mesma sessão; utilizador autenticado não deve receber a mensagem de guest.

## 11. Riscos e rollback

| Risco | Probabilidade | Impacto | Mitigação |
| ----- | ------------- | ------- | --------- |
| Catch genérico ainda engolir o ramo guest | média | alto | early-return sem sessão antes do try/API |
| Botão ir para folha de conta em vez de login | média | médio | seguir D-1 (login); teste de navegação |
| Copy ambígua em en/es | baixa | baixo | ARB + pergunta |

- Rollback: reverter o ramo guest da Maya.
- Critério para abortar: regressão que impede a Maya autenticada de responder.

## 12. Perguntas em aberto

| Pergunta | Bloqueante? | Dono | Prazo |
| -------- | ----------- | ---- | ----- |
| Texto exacto pt-BR (e en/es) da mensagem local e do botão (ex.: «Entre na sua conta para falar com a Maya» / «Entrar»)? | não | copy / produto | na implementação ARB |
| AC-O2 aplica-se só a conta autenticada offline, ou também ao guest se o cliente detectar offline antes do ramo local? | não | QA / Developer | refine-spec |
| Saudação inicial da Maya para guest («Oi, viajante!…») muda ou mantém-se e só o envio é barrado? | não | produto | se o print de regressão exigir |

## 13. Resultado

Como convidado, a Maya nunca mostra «Não consegui responder agora»; chip ou texto recebem resposta local a pedir login com botão para o login, sem chamar IA/API.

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
