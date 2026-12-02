# [QA][app-v2] Alinhar a folha «Crie sua conta» ao BUSINESS/04 e ao design system (KAN-125)

- Slug: `kan-125-folha-crie-sua-conta`
- Status: `rascunho`
- Data: 2026-12-02
- Última atualização: 2026-12-02
- Responsável: Developer MayahTrip
- Repositório: `mayahtrip-app`
- Docs relacionados: `.docs/BUSINESS/04-modo-convidado.md` (folha «Crie sua conta»), `.docs/DESIGN_SYSTEM.md` (uma cor de ação; Instrument Serif só em frase de marca/nome), `.docs/DESIGN.md` (Bottom Sheets: raio 30, alça; tipografia editorial 34 px), `.docs/QA.md`
- Specs relacionadas: `modo-convidado` (`041-modo-convidado.md`), `layout-modo-convidado` (`068-layout-modo-convidado.md`), `folha-conta-antes-animacao` (`112-folha-conta-antes-animacao.md`); irmãs desta fila: `kan-143-verificar-idioma-lang-navegador`, `kan-131-notificacao-boas-vindas-convidado`
- ADRs relacionados: nenhum
- Issue: [KAN-125](https://mayahtripdev.atlassian.net/browse/KAN-125) · épico [KAN-7](https://mayahtripdev.atlassian.net/browse/KAN-7)
- Dependência: nenhuma

## 1. Contexto

**Problema:** a folha aberta para o convidado (ex.: «Crie sua conta para criar sua viagem», «…para ter seu perfil») mostra o título em Plus Jakarta Sans ~24 px, **sem** símbolo/logotipo no topo, com «Continuar com Google» como botão primário roxo e «Criar com e-mail» como secundário em contorno.

**Esperado (BUSINESS/04):** conteúdo centralizado com símbolo 34 px + logotipo `#15122E` 120 px; título editorial 34 px (Instrument Serif); texto 13 px (máx. 290 px); «Continuar com Google» (contorno) · «Criar com e-mail» (primário `#2B207F`) · «Continuar explorando» (link).

**Impacto:** hierarquia de ação invertida (empurra para Google) e perda de identidade visual no ponto de conversão.

**Fatos observados (staging, convidado, pt-BR, viewport 390×844):**

1. Sem símbolo/logotipo no topo da folha.
2. Título em sans (~24 px), não editorial 34 px.
3. Google preenchido roxo; e-mail em contorno.

**Hipótese (não bloqueante):** folha implementada com bottom sheet genérico e estilos padrão, sem o layout da marca de `04`.

Evidências QA: `32-guest-perfil.png`, `26-guest-after-generation.png` (ciclo 1). Build observado: `flutter_bootstrap.js?v=20261201182651-…`.

## 2. Necessidade de negócio

Alinhar o ponto de conversão do convidado ao BUSINESS/04 e ao design system: marca visível e hierarquia correcta («Criar com e-mail» como acção primária).

## 3. Objetivo e resultado observável

Na folha «Crie sua conta…» (ex.: aberta por Perfil como convidado): símbolo + logotipo centralizados; título editorial 34 px; «Criar com e-mail» primário `#2B207F` e Google em contorno; link «Continuar explorando».

## 4. Usuários e permissões

| Persona/papel | O que pode fazer | Restrições |
| ------------- | ---------------- | ---------- |
| Convidado | Ver a folha ao tocar acções que pedem conta (ex.: Perfil) | Não cria viagem/perfil sem conta; fluxo pós-«Criar com e-mail» fora desta fatia |
| Conta autenticada | Não vê esta folha neste fluxo | Sem mudança |
| QA | Validar AC-O com print | 390×844 e 1366×768; pt-BR |

## 5. Escopo

### 5.1 Dentro do escopo

- **Somente app** (`mayahtrip-app`): layout, tipografia e hierarquia de botões da folha «Crie sua conta para {motivo}».
- Marca no topo: símbolo **34 px** + logotipo **`#15122E` 120 px**, centralizados.
- Título editorial **34 px** (Instrument Serif) «Crie sua conta para {motivo}».
- Texto de apoio **13 px**, largura máx. **290 px**: «É grátis e leva 10 segundos. Tudo que você explorou continua aqui.»
- Ordem e estilo das acções: **Continuar com Google** (contorno) · **Criar com e-mail** (primário `#2B207F`) · link **Continuar explorando** (fecha a folha).
- Container da folha alinhado a `DESIGN.md` Bottom Sheets (raio 30 no topo, alça), sem inventar tokens.

### 5.2 Fora de escopo

- Fluxo completo de «Criar com e-mail» após o toque — **`A DEFINIR`** no BUSINESS/04 regra 3 (protótipo cria directo; real sugerido: abrir cadastro). Entra só como pergunta não bloqueante.
- Persistência de dados do convidado após fechar o app (`A DEFINIR` regra 2).
- Alterar a lista de motivos / gatilhos que abrem a folha (`04` tabela «Ações que pedem conta»).
- Momento de abertura vs animação de geração (`112-folha-conta-antes-animacao`) — já coberto noutro ticket.
- Specs irmãs: `kan-143-verificar-idioma-lang-navegador`, `kan-131-notificacao-boas-vindas-convidado`.

## 6. Comportamento esperado

1. Convidado em `https://web.mayahtrip.com` → «Explorar como convidado» → toque em «Perfil» (ou outro gatilho da tabela de `04`).
2. Abre a folha «Crie sua conta para {motivo}» (ex.: «…para ter seu perfil»).
3. Conteúdo centralizado, de cima para baixo:
   - símbolo 34 px + logotipo `#15122E` 120 px;
   - título editorial 34 px Instrument Serif;
   - texto 13 px (máx. 290 px) conforme `04`;
   - botão **Continuar com Google** em contorno (borda linha `#E5E3EC`, fundo branco — padrão contorno do design system);
   - botão **Criar com e-mail** primário preenchido `#2B207F`;
   - link **Continuar explorando** → fecha a folha e mantém a exploração.
4. Folha: fundo branco (ou token noturno se aplicável), raio 30 px no topo, alça conforme `DESIGN.md`.

## 7. Critérios de aceite

### Obrigatórios (AC-O)

- [ ] **AC-O1** — Dado folha aberta por Perfil (convidado), quando se compara com BUSINESS/04, então existem símbolo + logotipo centralizados e o título usa o estilo editorial de 34 px (Instrument Serif); verificado por print + medição; ambiente: staging `web.mayahtrip.com`, viewport 390×844, pt-BR.

- [ ] **AC-O2** — Dado a mesma folha, quando se observam os botões, então «Criar com e-mail» é o primário (`#2B207F`) e o Google o contorno; verificado por print; ambiente: staging `web.mayahtrip.com`, viewport 390×844, pt-BR.

### Desejáveis (AC-D)

- não se aplica — a issue não define AC-D.

### Como validar (issue)

- Percorrer cada AC-O (PASS/FAIL + evidência); AC-D N/A.
- Aprovação só se todos os AC-O passarem.
- Ambientes: `web.mayahtrip.com` (390×844 e desktop 1366×768) e, quando houver build de loja, iOS/Android.

## 8. Premissas e decisões

| ID  | Tipo     | Descrição | Dono | Validação |
| --- | -------- | --------- | ---- | --------- |
| P-1 | premissa | Assets de símbolo e logotipo `#15122E` já existem no app (usados no login/abertura). | app | inspeção assets |
| P-2 | premissa | O texto de apoio e o link «Continuar explorando» já estão (ou devem estar) em `gen_l10n` nos três idiomas. | app / i18n | ARB |
| D-1 | decisão | Hierarquia: e-mail **primário**, Google **contorno** — conforme BUSINESS/04, invertendo o estado actual do QA. | produto | AC-O2 |
| D-2 | decisão | Fluxo pós-«Criar com e-mail» permanece `A DEFINIR` / fora de escopo. | produto | BUSINESS/04 regra 3 |
| D-3 | decisão | Sem emoji; uma cor de acção `#2B207F`; Instrument Serif só no título editorial da folha. | design system | DESIGN_SYSTEM / DESIGN |

## 9. Impactos

| Área                   | Impacto |
| ---------------------- | ------- |
| Arquitetura/contratos  | nenhum |
| Dados                  | nenhum |
| UI/UX e acessibilidade | Layout/marca/hierarquia da folha de conversão do convidado |
| Segurança              | nenhum |
| Observabilidade        | nenhum |

## 10. Plano de testes

- Widget/unitário: golden ou asserts de presença de marca, estilo do título, e ordem/estilo dos dois botões + link.
- Integração: não se aplica.
- Manual 390×844: convidado → Perfil → print/medição (AC-O1, AC-O2); smoke noutro gatilho (ex.: criar viagem) para a mesma folha. Desktop 1366×768: regressão visual.
- Casos de borda: motivo longo no título; modo noturno (tokens da folha); reduzir movimento (sem mudança de layout exigida).

## 11. Riscos e rollback

| Risco | Probabilidade | Impacto | Mitigação |
| ----- | ------------- | ------- | --------- |
| Folha genérica partilhada com outros sheets | média | médio | isolar widget da folha de conta ou tema específico |
| Google como contorno confundir com login (onde Google também é contorno e e-mail é primário — alinhado a `01`) | baixa | baixo | consistente com login início |
| Implementar fluxo de e-mail inventado | média | alto | D-2 / fora de escopo |

- Rollback: reverter o widget/estilos da folha.
- Critério para abortar: regressão que impede fechar a folha ou dispara conta sem intenção.

## 12. Perguntas em aberto

| Pergunta | Bloqueante? | Dono | Prazo |
| -------- | ----------- | ---- | ----- |
| «Criar com e-mail» na folha leva ao cadastro (`02`) ou cria a conta directo (protótipo)? BUSINESS/04 regra 3 = `A DEFINIR`. | não | produto | antes de implementar o fluxo pós-toque |
| O logotipo na folha usa o mesmo SVG do login (112 px branco) só recolorido `#15122E` 120 px, ou asset dedicado? | não | design / app | na implementação |
| Texto e botões devem ser medidos também em en/es neste ticket, ou basta pt-BR dos AC-O? | não | QA | ciclo de validação |

## 13. Resultado

A folha «Crie sua conta» do convidado mostra marca centralizada, título editorial 34 px e hierarquia e-mail primário / Google contorno, alinhada a BUSINESS/04 — sem definir o fluxo pós-e-mail.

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
