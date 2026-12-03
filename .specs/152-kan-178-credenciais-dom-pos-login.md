# [Bug][app-v2] Credenciais não ficam no DOM após login (KAN-178)

- Slug: `kan-178-credenciais-dom-pos-login`
- Status: `rascunho`
- Data: 2026-12-03
- Última atualização: 2026-12-03
- Responsável: Developer MayahTrip
- Repositório: `mayahtrip-app`
- Docs relacionados: `.docs/BUSINESS/01-login.md`, `.docs/BUSINESS/02-cadastro-e-verificacao.md`, `.docs/BUSINESS/03-recuperar-senha.md`, `.docs/QA.md` §3 App / Segurança, `.docs/ARCHITECTURE.md`
- Specs relacionadas: `sign-in` (`002-…`); `sign-up` (`003-…`); `forgot-password` / `reset-password`; irmãs deste lote: `kan-176-patch-trips-destinations`, `kan-182-maya-aviso-erro-409`, `kan-185-places-reviews-multipart`, `kan-158-display-name-generico`, `kan-160-capas-places-placeholder`, `kan-169-home-arranque-pedidos`, `kan-171-contraste-roxo-tema-escuro`, `kan-173-i18n-en-es-catalogo`, `kan-175-compartilhar-ui-convidado`
- ADRs relacionados: nenhum
- Issue: [KAN-178](https://mayahtripdev.atlassian.net/browse/KAN-178) · lote 03/12
- Dependência: nenhuma

## 1. Contexto

**Problema:** depois do login por e-mail, o e-mail e a senha digitados **permanecem no DOM** em todas as telas seguintes. A senha aparece num `input` com `type=text` offscreen.

**Quem sente:** qualquer utilizador em Flutter web / inspeção DOM; risco de segurança e privacidade.

**Fatos:**

1. Após login bem-sucedido, Home (e outras rotas) ainda expõem inputs com o e-mail e a senha.
2. Campo de senha offscreen usa `type=text` em vez de `password`.
3. Escopo: login por e-mail; verificar o mesmo padrão em cadastro, «esqueci a senha» e troca de senha.
4. Fora: login Google.

## 2. Necessidade de negócio

Credenciais no DOM após autenticação violam o mínimo de higiene de segurança do produto e falham auditoria/QA.

## 3. Objetivo e resultado observável

1. Após login por e-mail, nas telas pós-auth (Home, Viagem, Editar viagem, …) **nenhum** input contém o e-mail ou a senha digitados.
2. Nenhum input que contenha senha tem `type` diferente de `password`.
3. Na tela de login, **antes** de enviar, o campo de senha é `type=password`.
4. O mesmo padrão aplica-se a cadastro, esqueci a senha e troca/redefinição de senha (sem deixar credenciais residuais no DOM após sair do fluxo).

## 4. Usuários e permissões

| Persona/papel | O que pode fazer | Restrições |
| ------------- | ---------------- | ---------- |
| Conta com e-mail/senha | Entrar sem deixar credenciais no DOM | Só fluxo e-mail (não Google) |
| QA | Inspecionar DOM após login e nos fluxos de auth | staging web, DevTools |

## 5. Escopo

### 5.1 Dentro do escopo

- **App (`mayahtrip-app`):** login por e-mail — limpar controllers/estado dos campos de e-mail e senha após sucesso (ou desmontar a árvore de widgets de auth de forma a não manter inputs com valores).
- Garantir que o campo de senha no login usa `type=password` / `obscureText` equivalente no web (sem clone `type=text` offscreen com o valor).
- Auditar e corrigir o **mesmo padrão** em: cadastro, esqueci a senha, troca/redefinição de senha.
- Testes de widget / integração que falhem se inputs pós-auth ainda tiverem os valores.

### 5.2 Fora de escopo

- Login Google.
- Redesign visual das telas de auth.
- Armazenamento seguro de refresh token / keychain (já fora — só DOM residual).
- Specs irmãs deste lote.

## 6. Comportamento esperado

1. Utilizador digita e-mail e senha, autentica com sucesso → navega para Home → inspeção DOM: **zero** inputs cujo `value` seja o e-mail ou a senha.
2. Em Viagem e Editar viagem (e restantes rotas pós-auth visitadas no teste), o mesmo: sem inputs com essas credenciais; se existir algum input de senha legítimo noutro fluxo, `type=password`.
3. Na tela de login, antes do submit, o campo de senha é `type=password`.
4. Nos fluxos cadastro / esqueci / troca de senha: ao sair com sucesso ou ao abandonar a rota de auth, não ficam inputs ocultos com a senha em claro (`type=text`).

## 7. Critérios de aceite

### Obrigatórios (AC-O)

- [ ] **AC-O1** — Dado login por e-mail bem-sucedido, quando a Home está carregada, então nenhum input no DOM contém o e-mail ou a senha digitados; verificado por inspeção DevTools / teste de widget web; ambiente: staging web.

- [ ] **AC-O2** — Dado o mesmo utilizador, quando navega para Viagem e Editar viagem, então nenhum input contém a senha digitada e nenhum input de senha tem `type` diferente de `password`; verificado por inspeção DOM; ambiente: staging web.

- [ ] **AC-O3** — Dado a tela de login antes de enviar, quando o campo de senha está preenchido, então o input de senha é `type=password`; verificado por inspeção DOM / widget; ambiente: staging web.

### Desejáveis (AC-D)

- não se aplica — o pedido não define AC-D para esta issue.

## 8. Premissas e decisões

| ID  | Tipo     | Descrição | Dono | Validação |
| --- | -------- | --------- | ---- | --------- |
| D-1 | decisão  | Limpar / desmontar formulários de auth após sucesso para não deixar valores no DOM. | Pedido KAN-178 | AC-O1 / AC-O2 |
| D-2 | decisão  | Campo de senha no login é `type=password` antes do envio; sem clone offscreen `type=text` com o valor. | Pedido KAN-178 | AC-O3 |
| D-3 | decisão  | Auditar cadastro, esqueci a senha e troca/redefinição com o mesmo critério. | Pedido KAN-178 | plano de testes |
| P-1 | premissa | O sintoma observado (input offscreen `type=text`) vem do formulário de login (ou autofill) mantido na árvore; a correção pode ser dispose/clear ou não manter a rota de auth sob a shell. | Developer | inspeção pré-fix |

## 9. Impactos

| Área                   | Impacto |
| ---------------------- | ------- |
| Arquitetura/contratos  | Navegação / ciclo de vida das rotas de auth |
| Dados                  | Nenhum em API |
| UI/UX e acessibilidade | Sem mudança visual pretendida |
| Segurança              | Credenciais fora do DOM pós-auth |
| Observabilidade        | Nenhum |

## 10. Plano de testes

- Widget/web: após login mock, `find.byType(TextField)` / querySelectorAll('input') sem valores de e-mail/senha.
- Manual DevTools: login real em staging → Home → Viagem → Editar viagem; assert AC-O1/O2; login pré-submit AC-O3.
- Regressão: cadastro, forgot, reset — sair do fluxo e inspecionar DOM.
- Casos de borda: «mostrar senha» (olho) no login não deve deixar um segundo input `type=text` com o valor após sair da tela.

## 11. Riscos e rollback

| Risco | Probabilidade | Impacto | Mitigação |
| ----- | ------------- | ------- | --------- |
| Autofill do browser reescreve campos | média | média | Limpar após sucesso + não manter formulário montado |
| Quebrar «mostrar senha» | baixa | baixa | Testar toggle obscureText |

- Rollback: reverter o commit do app.
- Critério para abortar: se a causa for extensão de browser só no ambiente local — confirmar em staging limpo; se só browser, documentar e manter limpeza no app.

## 12. Perguntas em aberto

| Pergunta | Bloqueante? | Dono | Prazo |
| -------- | ----------- | ---- | ----- |
| A causa exacta é formulário offstage na shell ou plugin de password manager? | não | Developer | confirmar no fix; AC continua o mesmo |

## 13. Resultado

Após login por e-mail (e nos fluxos de auth auditados), e-mail e senha não permanecem no DOM; o campo de senha no login é `type=password`.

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
