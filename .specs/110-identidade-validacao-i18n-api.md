# Identidade (API) — mensagens 400 localizadas e códigos por campo

- Slug: `identidade-validacao-i18n-api`
- Status: `rascunho`
- Data: 2026-12-01
- Última atualização: 2026-12-01
- Responsável: produto
- Repositório: `mayahtrip-backend`
- Docs relacionados: `.docs/QA.md`, `.docs/ARCHITECTURE.md`, `.docs/BUSINESS/BUSINESS.md`
- Specs relacionadas: `sign-in-api` (`.specs/044-sign-in-api.md`)
- ADRs relacionados: nenhum

## 1. Contexto

Fato: respostas 400 dos DTOs de identidade (ex.: `POST /v1/auth/sign-in`) retornam mensagens padrão do `class-validator` em inglês (ex.: “email must be an email”), mesmo quando o cliente envia `Accept-Language: pt-BR` ou `es`. Alguns nomes de campo do contrato são em português (ex.: `senha`), e quando um cliente envia `password` a API responde “property password should not exist”, em inglês técnico.

Quem sente: qualquer cliente (app, painel, site) que exiba o texto de validação para o usuário final; o QA compara com `.docs/QA.md` e reprova idioma diferente do da interface.

Hipótese (não fato): ausência de `exceptionFactory` no `ValidationPipe` global e ausência de mapeamento i18n para constraints do `class-validator`.

## 2. Necessidade de negócio

Atender `.docs/QA.md` §API (“Mensagem ao usuário no idioma da interface”) e facilitar o app a mapear erros por campo. Sem isso, o usuário vê inglês técnico e os clientes não têm códigos estáveis para traduzir/localizar do lado deles quando necessário.

## 3. Objetivo e resultado observável

Ao validar requests dos endpoints de identidade, a API devolve 400 com mensagens no idioma pedido por `Accept-Language` (suporte somente a `pt-BR`, `en`, `es`) e mantém o shape estável de erro. Desejável: cada violação traz também um `code` estável por campo/constraint para consumo dos clientes.

## 4. Usuários e permissões

| Persona/papel | O que pode fazer | Restrições |
| --- | --- | --- |
| App Flutter, painel e site | Receber mensagens de validação localizadas e ler `code` por campo | Só identidade nesta fatia; demais módulos fora do escopo |

## 5. Escopo

### 5.1 Dentro do escopo

- `ValidationPipe`/filtro global com `exceptionFactory` que:
  - detecta idioma via `Accept-Language` (`pt-BR`, `en`, `es`; fallback: `pt-BR`);
  - traduz as mensagens de constraints conhecidas (ex.: `isEmail`, `isString`, `isNotEmpty`, `minLength`, `maxLength`, `whitelist`/`forbidNonWhitelisted`);
  - mapeia nomes técnicos para nomes do contrato quando necessário (ex.: `password` → `senha`, quando apropriado);
  - mantém o shape `{ message: string[] | { field, message, code }[], statusCode, error, correlationId }`.
- Aplicação aos DTOs do módulo de identidade, a começar por `POST /v1/auth/sign-in`.
- Não alterar o comportamento de autenticação (ex.: 401 por credencial inválida) — apenas a camada de validação 400.

### 5.2 Fora de escopo

- Mensagens de domínio (ex.: “Não foi possível entrar.”) — pertencem à autenticação e não mudam aqui.
- Localização de módulos fora de identidade.
- Criar idiomas além de `pt-BR`, `en`, `es`.

## 6. Comportamento esperado

Tradução por idioma solicitado:
- `Accept-Language: pt-BR` — exemplos: “Digite um e-mail válido.”, “Digite sua senha.”, “Campo desconhecido: password”.
- `Accept-Language: en` — exemplos: “Enter a valid email.”, “Enter your password.”, “Unknown field: password”.
- `Accept-Language: es` — exemplos: “Ingrese un correo válido.”, “Ingrese su contraseña.”, “Campo desconocido: password”.

Shape recomendado para detalhar por campo (desejável):
```json
{
  "message": [
    { "field": "email", "code": "EMAIL_INVALIDO", "message": "Digite um e-mail válido." },
    { "field": "senha", "code": "SENHA_OBRIGATORIA", "message": "Digite sua senha." }
  ],
  "error": "Bad Request",
  "statusCode": 400,
  "correlationId": "<uuid>"
}
```
Quando o detalhamento por campo não for adotado nesta entrega, `message` pode permanecer um `string[]`, desde que localizado, e o `code` por campo fica para uma entrega posterior (AC-D).

Fallback: idioma não suportado cai em `pt-BR`. O cabeçalho `Accept-Language` com lista/qualificadores usa o primeiro suportado.

## 7. Critérios de aceite

- [ ] **AC-1** — Dado `Accept-Language: pt-BR`, quando `POST /v1/auth/sign-in` recebe `{}` (corpo vazio), então a resposta é 400 com mensagens em português do Brasil, sem “must be”; verificado por `curl` e inspeção do JSON.
- [ ] **AC-2** — Dado `Accept-Language: en` e `es`, quando a mesma chamada é feita, então as mensagens estão em inglês e espanhol, respectivamente; verificado por `curl`.
- [ ] **AC-3** — Dado corpo válido (e-mail e senha bem formados) e credenciais inexistentes, quando a chamada é feita, então continua 401 sem regressão de texto/código; verificado por `curl`.
- [ ] **AC-D1 (desejável)** — Dado uma resposta 400, quando lida pelo cliente, então cada violação contém `field` e `code` estável por constraint/campo; verificado por exemplo de resposta.

## 8. Premissas e decisões

| ID | Tipo | Descrição | Dono | Validação |
| --- | --- | --- | --- | --- |
| D-1 | decisão | O shape de erro mantém `statusCode`, `error` e `correlationId`; apenas `message` é localizado e pode, desejavelmente, virar lista de objetos por campo. | produto/API | inspeção de resposta |
| D-2 | decisão | Idiomas suportados são só `pt-BR`, `en` e `es` (`.docs/QA.md` e `040-idioma-moeda.md`). | produto | inspeção |
| P-1 | premissa | O cabeçalho `Accept-Language` já chega aos controladores; negociação simples cobre os três idiomas. | API | teste de integração |
| P-2 | premissa | Os DTOs do módulo identidade usam `ValidationPipe` global; aplicar o `exceptionFactory` cobre o sign-in sem tocar cada handler. | API | revisão de bootstrap da app |

## 9. Impactos

| Área | Impacto |
| --- | --- |
| Arquitetura/contratos | Filtro/pipe global de validação com i18n; shape de erro documentado. |
| Dados | Nenhum. |
| UI/UX e acessibilidade | App e painel exibem mensagens no idioma da interface. |
| Segurança | Sem stack/stacktrace no corpo; sem vazar nomes internos; resposta estável contra enumeração de campos. |
| Observabilidade | Mantém `correlationId`; logs continuam sem senha/token. |

## 10. Plano de testes

- Integração: 3 casos mínimos (pt-BR/en/es) com corpo `{}`, assert das mensagens sem “must be”.
- Regressão: corpo válido → 401 para credenciais inexistentes continua igual.
- Exemplo de `code` por campo (desejável): validar no teste que `field` e `code` vêm preenchidos quando ativado.

## 11. Riscos e rollback

| Risco | Probabilidade | Impacto | Mitigação |
| --- | --- | --- | --- |
| Cliente depender do texto exato anterior em inglês | baixa | baixa | Mensagem em inglês permanece localizada; shape estável |
| Divergência de tradução entre app e API | média | média | Padronizar wording básico; manter 3 idiomas apenas |

- Rollback: retirar o `exceptionFactory` e voltar ao `class-validator` padrão (inglês).
- Critério para abortar: quebra do shape (`statusCode`/`correlationId`) em rotas fora de identidade.

## 12. Perguntas em aberto

| Pergunta | Bloqueante? | Dono | Prazo |
| --- | --- | --- | --- |
| Lista final de `code` por campo/constraint (ex.: `EMAIL_INVALIDO`, `SENHA_OBRIGATORIA`, `CAMPO_DESCONHECIDO`) | não | produto/API | antes do refine-spec |
| Estender além de identidade nesta fase? | não | produto/API | depois de validar no sign-in |

## 13. Resultado

Pronto quando `POST /v1/auth/sign-in` retorna 400 localizado em `pt-BR`/`en`/`es` para corpo inválido, 401 permanece igual para credenciais inexistentes e, desejavelmente, o 400 traz `field`/`code` por violação.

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

