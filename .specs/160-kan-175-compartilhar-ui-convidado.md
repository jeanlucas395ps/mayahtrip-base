# [Bug][app-v2] Compartilhar viagem: UI do convidado e aviso em 403 de papel (KAN-175)

- Slug: `kan-175-compartilhar-ui-convidado`
- Status: `rascunho`
- Data: 2026-12-03
- Última atualização: 2026-12-05
- Responsável: Developer MayahTrip
- Repositório: `mayahtrip-app`
- Docs relacionados: `.docs/BUSINESS/26-compartilhar-viagem-e-papeis.md`, `.docs/BUSINESS/BUSINESS.md` §4.3, `.docs/QA.md` §3 App (papel sem permissão)
- Specs relacionadas: `compartilhar-viagem` (`028-…`); `kan-158-display-name-generico` (`155-…`); irmãs deste lote: `kan-176-patch-trips-destinations`, `kan-178-credenciais-dom-pos-login`, `kan-182-maya-aviso-erro-409`, `kan-185-places-reviews-multipart`, `kan-160-capas-places-placeholder`, `kan-169-home-arranque-pedidos`, `kan-171-contraste-roxo-tema-escuro`, `kan-173-i18n-en-es-catalogo`
- ADRs relacionados: nenhum
- Issue: [KAN-175](https://mayahtripdev.atlassian.net/browse/KAN-175) · lote 03/12 · relacionada KAN-150 (fora)
- Dependência: nenhuma (API 403 já correcta)

## 1. Contexto

**Problema:** em **Compartilhar viagem**, o **convidado** (não dono) vê «(você)» na linha do **dono**, vê «Alterar» e «Remover da viagem», e um **PATCH** de papel que devolve **403** fecha a folha **sem aviso**. A API já está correcta (403). Só o **app**.

**Quem sente:** convidados na folha de partilha; dono (regressão a evitar).

**Fatos:**

1. BUSINESS/26: «(você)» no **seu** nome; só o **Dono** altera papéis e remove pessoas.
2. API devolve 403 em PATCH de papel sem permissão — correcta.
3. Fora: regras da API; divergência «supremo» convidar/excluir (**KAN-150**).

## 2. Necessidade de negócio

Mostrar acções que a API rejeita e fechar a folha sem feedback é UX e permissão quebradas.

## 3. Objetivo e resultado observável

1. Convidado (não dono): «(você)» só na linha dele; sem «Alterar» nem «Remover da viagem».
2. Dono: «(você)» na linha do dono e «Alterar» nos demais.
3. API 403 → aviso de erro e o papel anterior mantém-se; folha não «some» sem feedback.

## 4. Usuários e permissões

| Persona/papel | O que pode fazer | Restrições |
| ------------- | ---------------- | ---------- |
| Dono | Ver «(você)» em si; Alterar nos demais; Remover | Regra BUSINESS/26 |
| Convidado (qualquer papel ≠ dono) | Ver lista; sem Alterar/Remover | Não PATCH de papel |
| QA | Duas contas na mesma viagem | staging |

## 5. Escopo

### 5.1 Dentro do escopo

- **App:** folha Compartilhar viagem + folha «Papel de {nome}».
- Condicionar «(você)» ao participante = utilizador actual (não à linha do dono).
- Ocultar «Alterar» e «Remover da viagem» quando o viewer **não** é dono.
- Em PATCH de papel com **403**: mostrar aviso; manter papel anterior na UI; não fechar a folha sem aviso (manter contexto útil para o utilizador).
- Testes de widget com papéis dono vs convidado + mock 403.

### 5.2 Fora de escopo

- Alterar regras/contratos da API (403 permanece).
- Divergência Viajante supremo convidar/excluir — **KAN-150**.
- Nome provisório / displayName — **KAN-158**.
- Specs irmãs.
- Redesign visual da folha.

## 6. Comportamento esperado

1. Sessão = convidado: na lista, «(você)» apenas na linha do próprio utilizador; linha do dono sem «(você)»; sem chip «Alterar»; sem «Remover da viagem».
2. Sessão = dono: «(você)» na linha do dono; «Alterar» nos outros participantes; Remover disponível na folha de papel (como BUSINESS/26).
3. Se um PATCH de papel receber 403 (ex. estado inconsistente / regressão): aviso visível; papel mostrado continua o anterior; folha não fecha em silêncio.

## 7. Critérios de aceite

### Obrigatórios (AC-O)

- [ ] **AC-O1** — Dado utilizador convidado (não dono) na folha Compartilhar viagem, quando a lista é mostrada, então «(você)» aparece só na linha dele e não há «Alterar» nem «Remover da viagem»; verificado por teste de widget + UI; ambiente: staging, 390×844.

- [ ] **AC-O2** — Dado o dono na mesma folha, quando a lista é mostrada, então «(você)» está na linha do dono e «Alterar» aparece nos demais; verificado por widget + UI; ambiente: staging.

- [ ] **AC-O3** — Dado um PATCH de papel que devolve **403**, quando a acção é tentada, então o app mostra aviso de erro e o papel anterior mantém-se (sem fecho silencioso da folha); verificado por widget com mock 403; ambiente: widget / staging.

### Desejáveis (AC-D)

- não se aplica — o pedido não define AC-D para esta issue.

## 8. Premissas e decisões

| ID  | Tipo     | Descrição | Dono | Validação |
| --- | -------- | --------- | ---- | --------- |
| D-1 | decisão  | Só app; API 403 já correcta. | Pedido KAN-175 | escopo |
| D-2 | decisão  | «(você)» = self, não «é o dono». | Pedido KAN-175 | AC-O1 / O2 |
| D-3 | decisão  | Alterar/Remover só para dono. | BUSINESS/26 + pedido | AC-O1 / O2 |
| D-4 | decisão  | 403 → aviso + papel anterior. | Pedido KAN-175 | AC-O3 |
| P-1 | premissa | Identidade do viewer vem da sessão (`/me` / userId) comparada a `participants[].userId` / dono. | Developer | testes |
| P-2 | premissa | KAN-150 (supremo) fora — não alterar matriz além de dono vs não-dono nesta fatia. | Pedido | escopo |

## 9. Impactos

| Área                   | Impacto |
| ---------------------- | ------- |
| Arquitetura/contratos  | Nenhum na API |
| Dados                  | Nenhum |
| UI/UX e acessibilidade | Permissões visíveis; aviso 403 |
| Segurança              | UI alinhada à autorização |
| Observabilidade        | Opcional: log do 403 no cliente |

## 10. Plano de testes

- Widget: viewer dono vs convidado — assert «(você)», presença/ausência Alterar/Remover.
- Widget: mock PATCH 403 → aviso + papel inalterado + folha ainda na árvore (ou sheet pai aberta com feedback).
- Manual: duas contas na mesma viagem em staging.
- Casos de borda: convidado abre folha de papel por deep link residual — não deve expor Remover.

## 11. Riscos e rollback

| Risco | Probabilidade | Impacto | Mitigação |
| ----- | ------------- | ------- | --------- |
| Comparação self falha se userId null em pendente | média | média | Usar id de participante da sessão; testes |
| Esconder Alterar também do dono por bug de role | baixa | alta | AC-O2 regressão |

- Rollback: reverter app.
- Critério para abortar: nenhum — API já está correcta.

## 12. Perguntas em aberto

| Pergunta | Bloqueante? | Dono | Prazo |
| -------- | ----------- | ---- | ----- |
| Copy exacta do aviso de 403 (ARB)? | não | app | reutilizar padrão de erro de permissão |

## 13. Resultado

Convidado vê «(você)» só em si e sem Alterar/Remover; dono mantém o fluxo BUSINESS/26; 403 de papel avisa e preserva o papel anterior.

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

## Retrabalho 05/12/2026 (QA flow stage, 03/12 21:14 — AC-O2)

- **Achado do QA:** dono vê «(você)» certo, mas as linhas dos outros participantes aceitos não mostram «Alterar» nem «Remover da viagem».
- **Causa:** `GET /v1/trips` não devolve `callerRole` (só `view`). O app inferia `papelDoUsuario` como Viajante supremo para o dono, e a folha só liberava os controles para `PapelViagem.dono`.
- **Correção (app, só a folha):** `_viewerEhDono` = `idContaAtual` igual ao `userId` do participante dono; sem conta/`userId`, vale `papelDoUsuario`. `viagens_*` não foi tocado (lock do Dev1). Devolver `callerRole` na API fica como melhoria futura.
- **Testes:** `test/ui/features/compartilhar_viagem/kan_175_compartilhar_ui_test.dart` (dono com papelDoUsuario null e supremo; supremo convidado sem controles).
- **Branch / PR:** `fix/kan-175-compartilhar-dono` → `stage` (mayahtrip-app).
- **Como testar:** AC-O1 convidado → «(você)» só na linha dele, sem «Alterar»/«Remover». AC-O2 dono → «(você)» na linha dele e «Alterar» nos aceitos; tocar «Alterar» mostra os papéis e «Remover da viagem». AC-O3 PATCH de papel com 403 → aviso e papel anterior mantido.

## Retrabalho 05/12/2026 (QA comentário 10491 — AC-O3 aviso 403)

- **Achado do QA:** o PATCH de papel com 403 não alterava o papel no backend, mas o app não mostrava aviso visível. O SnackBar ia no Scaffold de baixo e ficava escondido pelo modal.
- **Correção (app):** aviso na própria folha via `mostrarMayahToast` (folha envolvida em `ScaffoldMessenger`/`Scaffold`); copy traduzida (`compartilharErroSemPermissaoPapel` / `compartilharErroAlterarPapel`); o mesmo aviso genérico traduzido vale para outros erros (não só 403). O papel anterior mantém-se e a folha permanece aberta.
- **Testes:** `test/ui/features/compartilhar_viagem/kan_175_compartilhar_ui_test.dart` — 403 e erro 500 mostram aviso e mantêm o papel.
- **Branch para a stage:** `fix/kan-175-retrabalho-aviso-403-stage` → mayahtrip-app PR #59.
- **Branch para a main:** `fix/kan-175-retrabalho-aviso-403-main` (a partir de `origin/main`, só o commit de retrabalho). A branch da main não inclui outras chaves de l10n que já estão só na stage (resolvidas no cherry-pick da `-stage`).

## Retrabalho 05/12/2026 (QA comentário 10561 — AC-O3, aviso do 403 ainda invisível)

- **Achado do QA:** com o PATCH do papel interceptado com 403, o papel e a folha ficam certos, mas nenhum toast/SnackBar aparece (nem na árvore de semantics, de 0,4 s a 3,2 s depois).
- **Causa:** o retrabalho anterior (PR #59) envolveu a folha num `ScaffoldMessenger`, mas o aviso era disparado com `ScaffoldMessenger.of(context)` do `State`, cujo `context` fica ACIMA do messenger criado no `build`. O aviso ia para o messenger de fora, escondido atrás do modal. O teste passava porque `findsOneWidget` encontra o texto mesmo atrás do modal.
- **Correção (app):** a folha guarda um `GlobalKey<ScaffoldMessengerState>` e passa `messenger:` a `mostrarMayahToast` (parâmetro novo, opcional). Em erro, também chama `SemanticsService.sendAnnouncement` (assertivo); o SnackBar já é liveRegion. O 403 já chegava ao handler (mapeado para `compartilharErroSemPermissaoPapel`).
- **Testes (TDD, vermelhos antes):** `kan_175_compartilhar_ui_test.dart` — 403 e 500 simulados: o texto é `hitTestable` (visível por cima da folha), há um único SnackBar e o anúncio de acessibilidade é enviado. Suíte completa verde (1096).
- **Branch para a stage:** `fix/kan-175-retrabalho-aviso-403-v2-stage` → mayahtrip-app PR #69 (squash, ffe4d61).
- **Branch para a main:** `fix/kan-175-retrabalho-aviso-403-main` (commit d92ea1f sobre o 876511c; sem PR na main).
- **Como testar:** como dono, em Compartilhar viagem, «Alterar» num aceito e escolher outro papel com o PATCH devolvendo 403: aparece por cima da folha «Sem permissão para alterar o papel.», o papel não muda e a folha continua aberta; o leitor de tela anuncia o texto.
