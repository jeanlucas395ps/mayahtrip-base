# Entrar por e-mail (app) — validar e traduzir erros, feedback único

- Slug: `sign-in-validacao-erros`
- Status: `rascunho`
- Data: 2026-12-01
- Última atualização: 2026-12-01
- Responsável: produto
- Repositório: `mayahtrip-app`
- Docs relacionados: `.docs/BUSINESS/01-login.md`, `.docs/QA.md`, `.docs/DESIGN_SYSTEM.md`
- Specs relacionadas: `sign-in` (`.specs/002-sign-in.md`), `idioma-moeda` (`.specs/040-idioma-moeda.md`), `identidade-validacao-i18n-api` (`.specs/110-identidade-validacao-i18n-api.md`)
- ADRs relacionados: nenhum

## 1. Contexto

Fato: no passo “Entrar com e-mail”, tocar em “Entrar” com campos vazios dispara `POST /v1/auth/sign-in` com corpo vazio; o app exibe a mensagem crua da API (“email must be an email”) em inglês técnico abaixo do campo de senha e também em toast que sobrepõe a linha “Manter conectado / Esqueci a senha”. O fluxo “Esqueci a senha?” valida no cliente e mostra “Digite um e-mail válido.” (pt-BR), e o cadastro também valida no cliente — só o login está inconsistente. Credenciais erradas hoje mostram “Não foi possível entrar.” (ok, localizado).

Quem sente: primeira impressão do app e fluxo crítico (QA §4.2). Usuários em `en`/`es` também veem inglês técnico quando a validação cai na API.

Hipótese (não fato): o formulário não reutiliza o mesmo validador do “Esqueci a senha” e repassa `message[0]` da API; tanto o erro inline quanto o toast são disparados para o mesmo erro.

## 2. Necessidade de negócio

Padronizar com as telas irmãs: validar no cliente antes da chamada, em `pt-BR`/`en`/`es`, e apresentar **um único** feedback visível que não sobreponha controles. Não chamar a API com payload inválido.

## 3. Objetivo e resultado observável

Campos vazios ou e-mail inválido são barrados no cliente, com mensagens localizadas iguais às já usadas no “Esqueci a senha”; nenhuma chamada de rede é feita nesse caso. O feedback é único (inline abaixo do(s) campo(s)), sem toast cobrindo “Manter conectado”.

## 4. Usuários e permissões

| Persona/papel | O que pode fazer | Restrições |
| --- | --- | --- |
| Convidado | Validar e enviar o formulário de login por e-mail | Sem permissão nova |

## 5. Escopo

### 5.1 Dentro do escopo

- Validação cliente dos campos do passo “Entrar com e-mail”:
  - E-mail obrigatório e formato válido.
  - Senha obrigatória (demais regras seguem o negócio; não inventar mínimo se não houver).
- Mensagens via `gen_l10n` para `pt-BR`, `en`, `es`.
- Um único canal de feedback: mensagens inline abaixo dos campos (sem toast para validação de formulário).
- Não enviar `POST /v1/auth/sign-in` quando houver erro de formulário.
- Mapear respostas 400 da API, quando ocorrerem, para chaves de `gen_l10n` (sem exibir texto cru do backend).
- Respeitar cor de erro do design system (`#D2462A`) sem criar cor nova.

### 5.2 Fora de escopo

- Bloqueio por tentativas e texto para conta inexistente (marcados `A DEFINIR` no negócio).
- Localização do corpo 400 da API (spec separada: `identidade-validacao-i18n-api`).
- Alterar o texto de credencial errada (401) — permanece “Não foi possível entrar.”, único e localizado.

## 6. Comportamento esperado

- Submit com campos vazios:
  - “Digite um e-mail válido.” abaixo do campo de e-mail;
  - “Digite sua senha.” abaixo do campo de senha;
  - nenhum `POST /v1/auth/sign-in` disparado.
- E-mail inválido (ex.: `abc`) com senha preenchida:
  - mensagem localizada idêntica ao fluxo “Esqueci a senha”;
  - nenhum toast cobre “Manter conectado”.
- Idiomas:
  - `pt-BR`: “Digite um e-mail válido.” / “Digite sua senha.”
  - `en`: “Enter a valid email.” / “Enter your password.”
  - `es`: “Ingrese un correo válido.” / “Ingrese su contraseña.”

## 7. Critérios de aceite

- [ ] **AC-1** — Dado o login por e-mail aberto, campos vazios, quando toca “Entrar”, então aparecem “Digite um e-mail válido.” e “Digite sua senha.” (pt-BR), sem texto em inglês e sem `POST /v1/auth/sign-in`; verificado por print + log de rede sem a chamada.
- [ ] **AC-2** — Dado e-mail inválido “abc” e senha preenchida, quando toca “Entrar”, então a mensagem localizada é exibida e não há sobreposição do toast sobre “Manter conectado”; verificado por print.
- [ ] **AC-3** — Dado idioma `en` e `es`, quando repete o passo com campos vazios, então as mensagens aparecem em inglês e espanhol respectivamente; verificado por prints.
- [ ] **AC-D1 (desejável)** — Dado credenciais inexistentes, quando toca “Entrar”, então “Não foi possível entrar.” continua localizada e única; verificado por print.

## 8. Premissas e decisões

| ID | Tipo | Descrição | Dono | Validação |
| --- | --- | --- | --- | --- |
| D-1 | decisão | O canal de feedback de validação no login por e-mail será apenas inline (abaixo dos campos); o toast não é usado para erro de formulário. | produto | inspeção visual |
| D-2 | decisão | Reutilizar o mesmo validador e as mesmas chaves de i18n do fluxo “Esqueci a senha” para o campo e-mail. | app | revisão de strings |
| P-1 | premissa | `gen_l10n` já contém as chaves nas três línguas; adicionar somente se alguma não existir. | app | inspeção de ARB |
| P-2 | premissa | O ajuste de z-order/overlay do toast não afeta toasts de sucesso. | app | teste manual |

## 9. Impactos

| Área | Impacto |
| --- | --- |
| Arquitetura/contratos | Nenhum. Previne chamadas inválidas. |
| Dados | Nenhum. |
| UI/UX e acessibilidade | Uma fonte de erro, cor de erro `#D2462A`, sem sobreposição de controles. |
| Segurança | Menos exposição de texto técnico ao usuário; sem vazamento de validação interna. |
| Observabilidade | Menos 400 por payload inválido; logs mais limpos. |

## 10. Plano de testes

- Manual no frame 390×844 e 1366×768: prints de cada AC; gravar log de rede para AC-1.
- Widget: validação dos campos (e-mail, senha) e bloqueio de submit quando inválido.
- Integração: não se aplica nesta fatia (sem mudança de contrato).

## 11. Riscos e rollback

| Risco | Probabilidade | Impacto | Mitigação |
| --- | --- | --- | --- |
| Divergência visual das mensagens inline em relação ao design | baixa | média | Conferir DESIGN_SYSTEM e telas irmãs |
| Bloquear submit por engano com regra extra | baixa | média | Não inventar regra — só obrigatório/forma de e-mail |

- Rollback: voltar a exibir como estava e remover validação cliente — não recomendado.
- Critério para abortar: falta de chave de tradução que não possa ser adicionada sem quebrar outras telas.

## 12. Perguntas em aberto

| Pergunta | Bloqueante? | Dono | Prazo |
| --- | --- | --- | --- |
| Texto exato das mensagens em `en`/`es` (acima são propostas alinhadas às telas irmãs). | não | produto | antes do refine-spec |
| Há regra mínima de comprimento para senha nesta etapa? | não | produto | antes do refine-spec |

## 13. Resultado

Pronto quando as mensagens de validação aparecem localizadas inline, nenhuma chamada inválida é feita e nenhum toast cobre controles — com os AC passando nas três línguas.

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

