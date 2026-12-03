# [Bug][api-v2+app+docs] displayName provisório sem parte local do e-mail (KAN-158)

- Slug: `kan-158-display-name-generico`
- Status: `rascunho`
- Data: 2026-12-03
- Última atualização: 2026-12-03
- Responsável: Developer MayahTrip
- Repositório: `mayahtrip-backend` (+ `mayahtrip-app` se a UI precisar do genérico) · docs em `mayahtrip-base`
- Docs relacionados: `.docs/BUSINESS/26-compartilhar-viagem-e-papeis.md` (regra 2 actualizada nesta fatia), `.docs/BUSINESS/14-nova-viagem.md`, `.docs/QA.md` §3
- Specs relacionadas: `kan-157-convidado-vaga-adulto` (`150-…`); `compartilhar-viagem` (`028-…`); irmãs deste lote: `kan-176-patch-trips-destinations`, `kan-178-credenciais-dom-pos-login`, `kan-182-maya-aviso-erro-409`, `kan-185-places-reviews-multipart`, `kan-160-capas-places-placeholder`, `kan-169-home-arranque-pedidos`, `kan-171-contraste-roxo-tema-escuro`, `kan-173-i18n-en-es-catalogo`, `kan-175-compartilhar-ui-convidado`
- ADRs relacionados: nenhum
- Issue: [KAN-158](https://mayahtripdev.atlassian.net/browse/KAN-158) · lote 03/12 · comentário 10246
- Dependência: nenhuma (KAN-157 cobre contagem; esta fatia cobre o **nome**)

## 1. Contexto

**Problema:** o wizard (e o convite) gravam a **parte local do e-mail** (antes do `@`) como `displayName` provisório. Isso sai em `GET /v1/trips/{id}` → `participants[].displayName` para todos, **antes** do aceite. Comentário 10246: depois de `POST /v1/invitations/{id}/accept` **201**, o `displayName` **continua** a parte local do e-mail, mesmo com `userId` e `joined: true` — não passa a usar o nome do perfil.

**Quem sente:** participantes que vêem e-mails parcialmente expostos; o próprio convidado.

**Fatos:**

1. Doc BUSINESS/26 regra 2 **antes** desta melhoria: «nome provisório = parte do e-mail antes do @».
2. Melhoria aceite no lote: **nome genérico** enquanto pendente; **nome do perfil** depois do aceite.
3. Doc BUSINESS/26 actualizada **no mesmo commit** desta spec.
4. Fora: contagem de participantes (KAN-157/151) e papel padrão do convite.

## 2. Necessidade de negócio

Expor a parte local do e-mail a outros participantes é fuga de privacidade e UX pobre. Após aceite, o nome do perfil é a identidade correcta.

## 3. Objetivo e resultado observável

1. Convite por e-mail no wizard → outro participante lê `GET /v1/trips/{id}` → **nenhum** `displayName` contém a parte local do e-mail.
2. No app, lista de participantes mostra **nome genérico**, não o trecho do e-mail.
3. Depois do aceite, o nome passa a ser o do **perfil**.

## 4. Usuários e permissões

| Persona/papel | O que pode fazer | Restrições |
| ------------- | ---------------- | ---------- |
| Dono / participante | Ver lista de participantes | Não vê parte local do e-mail noutro displayName |
| Convidado (pendente / aceite) | Aceitar convite e passar a nome de perfil | Fluxo accept actual |
| QA | Wizard + GET trip + accept | HML |

## 5. Escopo

### 5.1 Dentro do escopo

- **Backend:** deixar de persistir/expor a parte local do e-mail como `displayName` provisório (wizard + convite); usar **nome genérico** enquanto pendente; após `POST /v1/invitations/{id}/accept` 201, `displayName` = nome do perfil do utilizador.
- **App:** se a UI montar o nome a partir do e-mail localmente, passar a mostrar o genérico vindo da API (ou constante alinhada); não derivar do e-mail no cliente.
- **Docs (`mayahtrip-base`):** actualizar BUSINESS/26 regra 2 no mesmo commit.

### 5.2 Fora de escopo

- Contagem de participantes / vaga de adulto — **KAN-157** / KAN-151.
- Papel padrão do convite.
- Specs irmãs deste lote.
- Redesign da folha Compartilhar.

## 6. Comportamento esperado

1. Criar viagem no wizard com e-mail de convidado → `participants[].displayName` do convidado = nome genérico (não `local-part`).
2. Outro participante (ou o dono) faz GET da viagem → nenhum `displayName` contém a parte local de qualquer e-mail de convite.
3. App: lista «QUEM PLANEJA JUNTO» / participantes mostra o genérico.
4. Após accept 201: mesmo participante tem `userId`, `joined: true` e `displayName` = nome do perfil (não a parte local).

## 7. Critérios de aceite

### Obrigatórios (AC-O)

- [ ] **AC-O1** — Dado convite por e-mail no wizard, quando outro participante lê `GET /v1/trips/{id}`, então nenhum `participants[].displayName` contém a parte local do e-mail do convidado; verificado por payload; ambiente: HML/CI.

- [ ] **AC-O2** — Dado a mesma viagem no app, quando se abre a lista de participantes, então mostra nome genérico, não o trecho do e-mail; verificado por UI 390×844; ambiente: staging.

### Desejáveis (AC-D)

- [ ] **AC-D1** — Dado convite aceite com `POST /v1/invitations/{id}/accept` 201, quando se lê de novo `GET /v1/trips/{id}`, então o `displayName` desse participante é o nome do perfil (não a parte local); verificado por payload; ambiente: HML/CI.

## 8. Premissas e decisões

| ID  | Tipo     | Descrição | Dono | Validação |
| --- | -------- | --------- | ---- | --------- |
| D-1 | decisão  | Nome provisório = genérico (não parte local do e-mail). | Pedido KAN-158 / lote | AC-O1 / AC-O2 |
| D-2 | decisão  | Após aceite → nome do perfil. | Pedido KAN-158 / comentário 10246 | AC-D1 |
| D-3 | decisão  | Actualizar BUSINESS/26 regra 2 no mesmo commit da spec. | Pedido KAN-158 | diff docs |
| P-1 | premissa | A string exacta do nome genérico (ex. «Convidado», «Viajante») segue o que o produto já usa noutros provisórios ou a chave ARB/API definida na implementação — ver pergunta. | produto / Developer | AC-O2 |
| P-2 | premissa | Backend é a fonte do nome; app só corrige se ainda derivar do e-mail. | Pedido KAN-158 | revisão código app |

## 9. Impactos

| Área                   | Impacto |
| ---------------------- | ------- |
| Arquitetura/contratos  | DTO participants / convites |
| Dados                  | displayName provisório e pós-accept |
| UI/UX e acessibilidade | Lista de participantes |
| Segurança              | Menos exposição de e-mail |
| Observabilidade        | Nenhum |
| Documentação           | BUSINESS/26 regra 2 |

## 10. Plano de testes

- API: criar viagem com e-mail → GET trip → assert displayName sem local-part; accept → GET → displayName = perfil.
- App: UI lista participantes.
- Regressão KAN-157: contagem de vagas inalterada por esta fatia.
- Casos de borda: vários convites; e-mail com `+tag`; aceitar e recusar.

## 11. Riscos e rollback

| Risco | Probabilidade | Impacto | Mitigação |
| ----- | ------------- | ------- | --------- |
| Dados HML antigos ainda com local-part | média | média | Migration/backfill opcional ou só novos convites — documentar no PR |
| Nome genérico ambíguo com vários pendentes | média | baixa | Sufixo N se o produto já numerar «Viajante N» |

- Rollback: reverter backend/app/docs.
- Critério para abortar: modelo impedir update pós-accept do displayName — aí AC-D1 documenta bloqueio e pergunta a produto (não inventar).

## 12. Perguntas em aberto

| Pergunta | Bloqueante? | Dono | Prazo |
| -------- | ----------- | ---- | ----- |
| Copy exacta do nome genérico (e se numera «Convidado 2»)? | não | produto | PR de implementação |
| Backfill de participantes HML já gravados com local-part? | não | Developer | opcional no PR |

## 13. Resultado

Participantes convidados mostram nome genérico (nunca a parte local do e-mail) até ao aceite; depois do aceite, o nome do perfil; BUSINESS/26 alinhada.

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
