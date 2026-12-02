# [QA][app-v2] i18n residual: Início, sheet «O que vamos fazer?», assistente e leftovers KAN-145 (KAN-149)

- Slug: `kan-149-i18n-residual-inicio-assistente`
- Status: `rascunho`
- Data: 2026-12-02
- Última atualização: 2026-12-02
- Responsável: Developer MayahTrip
- Repositório: `mayahtrip-app`
- Docs relacionados: `.docs/BUSINESS/05-inicio.md`, `.docs/BUSINESS/13-acoes-rapidas.md`, `.docs/BUSINESS/14-nova-viagem.md`, `.docs/BUSINESS/01-login.md`, `.docs/BUSINESS/03-recuperar-senha.md`, `.docs/BUSINESS/35-idioma-e-moeda.md`, `.docs/QA.md`, `.docs/DESIGN_SYSTEM.md`
- Specs relacionadas: `kan-145-strings-hardcoded-gen-l10n` (`131-…`); `kan-143-verificar-idioma-lang-navegador` (`123-…`); irmãs deste lote: `kan-107-metadados-icones-robots-web`, `kan-170-roteiro-zero-paradas-apos-geracao`, `kan-153-distribuir-paradas-roteiro-sugerido`, `kan-154-mala-unsupported-clear`
- ADRs relacionados: nenhum
- Issue: [KAN-149](https://mayahtripdev.atlassian.net/browse/KAN-149) · residual de [KAN-145](https://mayahtripdev.atlassian.net/browse/KAN-145) · lote [KAN-151](https://mayahtripdev.atlassian.net/browse/KAN-151) · PRs app [#16](https://github.com/jeanlucas395ps/mayahtrip-app/pull/16), [#17](https://github.com/jeanlucas395ps/mayahtrip-app/pull/17)
- Dependência: KAN-145 já migrou login/cadastro/esqueci/confirmação e contador de reenvio; esta fatia cobre o **residual** + Início / ações rápidas / assistente

## 1. Contexto

**Problema:** com `?lang=en` ou `?lang=es`, o **Início**, a sheet **«O que vamos fazer?»** e o **assistente de nova viagem** continuam a mostrar textos em português. Além disso, os PRs #16/#17 da KAN-145 deixaram residual explícito fora do AC daquela fatia.

**Quem sente:** utilizadores em English/Español; QA a validar i18n em `web.mayahtrip.com`.

**Fatos (residual apontado nos PRs #16/#17):**

| Arquivo | Residual |
| ------- | -------- |
| `lib/ui/features/biometria/biometria.dart` (`BiometriaLocalAuth`) | Fallback PT quando `motivo` é null (`main` / `inicio_view` ainda instanciam sem l10n fácil); chave ARB `biometriaMotivoSistema` já existe — falta wiring |
| `lib/ui/features/sign_in/login_carousel.dart` | Legendas do carrossel de login ainda não migradas nesta linha (produto / residual KAN-149) |
| `lib/ui/features/reset_password/view_models/reset_password_view_model.dart` + `.../views/reset_password_view.dart` | Literais de labels/validação do reset («Salvar nova senha», etc.) fora do AC login/signup/forgot/confirm da KAN-145 |

**Fatos (superfícies pedidas nesta issue):**

| Superfície | Arquivos-alvo (inventário inicial) |
| ---------- | ---------------------------------- |
| Início | `lib/ui/features/inicio/views/inicio_view.dart`, `inicio_content.dart`, `view_models/inicio_view_model.dart` |
| Sheet «O que vamos fazer?» | `lib/ui/features/acoes_rapidas/views/acoes_rapidas_sheet.dart` (+ `escolher_lugar_post_sheet.dart` se tiver literais visíveis no mesmo fluxo) |
| Assistente de nova viagem | `lib/ui/features/nova_viagem/views/nova_viagem_wizard.dart`, `view_models/nova_viagem_view_model.dart` |
| ARB (4 locales) | `lib/l10n/app_pt.arb`, `app_pt_BR.arb`, `app_en.arb`, `app_es.arb` |

Qualquer literal de UI adicional nestes ficheiros (e nos widgets que eles montam directamente) descobertos no levantamento entra no inventário desta fatia — sem alargar a «todo o app».

## 2. Necessidade de negócio

Fechar o residual da KAN-145 nas superfícies diárias (Início, + / ações rápidas, criar viagem) e nos leftovers já nomeados, para `?lang=en/es` não deixar copy de produto em português.

## 3. Objetivo e resultado observável

1. Todos os textos **visíveis** das superfícies inventariadas vêm do `gen_l10n` em **pt**, **pt_BR**, **en** e **es** (es com tratamento de **tú**).
2. Residual PR #16/#17 (legendas do carrossel, textos de reset, fallback `BiometriaLocalAuth`) migrado/wiring feito.
3. Testes de i18n cobrem as chaves/superfícies desta fatia.

## 4. Usuários e permissões

| Persona/papel | O que pode fazer | Restrições |
| ------------- | ---------------- | ---------- |
| Visitante / conta com UI en ou es | Ver Início, sheet «O que vamos fazer?» e assistente no idioma activo | Só locales do ARB do projecto |
| QA | Percorrer com `?lang=en` e `?lang=es` | staging `web.mayahtrip.com`, 390×844 |

## 5. Escopo

### 5.1 Dentro do escopo

- Inventário por arquivo (secção 1) e migração dos literais de UI visíveis para ARB **pt / pt_BR / en / es**.
- Español com **tú** (não «usted»), alinhado à KAN-145.
- Wiring do fallback de `BiometriaLocalAuth` para deixar de usar PT quando `motivo` é null.
- Legendas do `login_carousel.dart`.
- Labels/validações visíveis do fluxo reset password.
- Textos visíveis do Início, `acoes_rapidas_sheet` e `nova_viagem_wizard` (e VM se expuser strings de UI).
- Testes de i18n (widget ou harness existente, no estilo `test/ui/features/sign_in/kan_145_strings_gen_l10n_test.dart`).

### 5.2 Fora de escopo

- Corrigir resolução de `?lang` / browser — KAN-143 (`kan-143-verificar-idioma-lang-navegador`).
- Reabrir o inventário geral da KAN-145 já migrado (login/signup/forgot/confirm/reenvio).
- Nomes de lugar / catálogo da API e conteúdo de utilizador.
- Traduzir **toda** a comunidade / feed / outras features não listadas.
- Specs irmãs deste lote.
- Alterar a regra de produto dos «três idiomas» em `BUSINESS/35` / `AGENTS.md` (tensão com ARB `pt` — ver perguntas; seguir o pedido da issue: 4 ARB).

## 6. Comportamento esperado

1. Com `?lang=en` (e depois `es`), Início, sheet «O que vamos fazer?» e os 4 passos do assistente de nova viagem mostram UI no idioma activo — sem literais pt hardcoded nos ficheiros do inventário.
2. Legendas do carrossel de login seguem o locale (se forem copy de UI; nomes de cidade/ponto de interesse tratados como o produto definir — ver perguntas).
3. Fluxo reset password: labels e validações visíveis via ARB.
4. `BiometriaLocalAuth` sem `motivo` usa a chave localizada (não string PT fixa).
5. ARB `es` usa **tú**.
6. Testes falham se as strings inventariadas voltarem a aparecer como literais pt nas superfícies cobertas.

## 7. Critérios de aceite

### Obrigatórios (AC-O)

- [ ] **AC-O1** — Dado o inventário por arquivo desta spec (Início, `acoes_rapidas_sheet`, assistente `nova_viagem`, `login_carousel`, reset password, `biometria.dart`), quando a fatia está implementada, então todos os textos **visíveis** dessas superfícies vêm de `gen_l10n` com entradas em **pt**, **pt_BR**, **en** e **es** (es com **tú**); verificado por revisão ARB + código e por inspeção com `?lang=en` e `?lang=es`; ambiente: staging `web.mayahtrip.com`, 390×844.

- [ ] **AC-O2** — Dado o residual dos PRs #16/#17, quando se exerce biometria sem `motivo`, o carrossel de login e o reset password, então não há fallback/label/validação PT hardcoded na UI; verificado por testes i18n + inspeção; ambiente: teste local + staging.

- [ ] **AC-O3** — Dado a suíte de testes do app, quando se corre os testes de i18n desta fatia, então cobrem as superfícies inventariadas (pelo menos en e es ≠ pt nas chaves novas/críticas); verificado por `flutter test` nos ficheiros de teste adicionados/actualizados; ambiente: CI/local.

### Desejáveis (AC-D)

- não se aplica — o pedido não define AC-D para esta issue.

## 8. Premissas e decisões

| ID  | Tipo     | Descrição | Dono | Validação |
| --- | -------- | --------- | ---- | --------- |
| P-1 | premissa | Inventário inicial = tabela da secção 1; o levantamento na implementação pode acrescentar literais **dentro** desses ficheiros/widgets filhos directos, sem alargar o app inteiro | pedido + PRs | AC-O1 |
| P-2 | premissa | Issue exige 4 ARB (pt, pt_BR, en, es) como na KAN-145 | issue | ARB |
| D-1 | decisão | es usa **tú** | pedido / KAN-145 | revisão ARB es |
| D-2 | decisão | Não misturar com fix de `?lang` (KAN-143) | breakdown | specs relacionadas |
| D-3 | decisão | Ordem do lote: última fatia após KAN-154 | Orquestrador | breakdown-specs |

## 9. Impactos

| Área                   | Impacto |
| ---------------------- | ------- |
| Arquitetura/contratos  | nenhum |
| Dados                  | nenhum |
| UI/UX e acessibilidade | Novas chaves ARB; widgets deixam literais |
| Segurança              | nenhum |
| Observabilidade        | nenhum |

## 10. Plano de testes

- Widget/i18n: pump Início, sheet ações rápidas, passo 1 do assistente, carrossel, reset, biometria com locales `en` e `es`; assert ausência de literais pt inventariados.
- Manual 390×844 em `web.mayahtrip.com?lang=en` e `?lang=es`: percorrer Início → + → Nova viagem (4 passos); login (legendas); reset se acessível.
- Casos de borda: `pt` vs `pt_BR`; placeholders; `BiometriaLocalAuth(motivo: null)`.

## 11. Riscos e rollback

| Risco | Probabilidade | Impacto | Mitigação |
| ----- | ------------- | ------- | --------- |
| Inventário incompleto dentro do wizard (muitos passos) | alta | médio | checklist por passo 1–4 no PR |
| Traduzir nome de cidade do carrossel por engano | média | baixo | pergunta aberta; nomes próprios podem permanecer |
| Tensão 4 ARB vs «3 idiomas» do BUSINESS/35 | média | baixo | já registada na KAN-145; não bloqueia |

- Rollback: reverter ARB + widgets desta fatia.
- Critério para abortar: quebra de `gen_l10n` / regressão grave de copy em pt_BR nas telas tocadas.

## 12. Perguntas em aberto

| Pergunta | Bloqueante? | Dono | Prazo |
| -------- | ----------- | ---- | ----- |
| Legendas do carrossel: traduzir só o kicker/template ou também o topónimo? | não | produto / copy | na implementação |
| Locale `pt` além de `pt_BR`: manter ARB espelhado (como hoje) apesar de BUSINESS/35 listar 3 idiomas? | não | produto | refine-spec |
| Widgets filhos profundos do wizard (calendário, chips) todos nesta fatia ou só strings já vistas em QA? | não | QA / Developer | no levantamento |

## 13. Resultado

Com `?lang=en/es`, Início, «O que vamos fazer?», assistente de nova viagem e o residual KAN-145 (carrossel, reset, biometria) mostram UI via ARB nos 4 locales, com testes de i18n — sem literais pt nas superfícies inventariadas.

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
