# [QA][app-v2] Corrigir a saudação da Maya que perde o nome (KAN-126)

- Slug: `kan-126-saudacao-maya`
- Status: `rascunho`
- Data: 2026-12-01
- Última atualização: 2026-12-01
- Responsável: produto
- Repositório: `mayahtrip-app`
- Docs relacionados: `.docs/BUSINESS/27-maya.md`, `.docs/BUSINESS/05-inicio.md`, `.docs/BUSINESS/04-modo-convidado.md`
- Specs relacionadas: `maya` (`029-maya.md`), `layout-maya` (`091-layout-maya.md`), `inicio` (`007-inicio.md`), `layout-inicio` (`069-layout-inicio.md`), `modo-convidado` (`041-modo-convidado.md`)
- ADRs relacionados: nenhum

## 1. Contexto

Ao abrir a conversa “Dúvidas? Maya” como convidado, a primeira mensagem aparece como “Oi, ! Sou a Maya…”. O texto previsto é “Oi, {nome}!”, e para convidado o nome é vazio. Não há fallback aplicado no app atual, embora o Início use “viajante” no modo convidado. O cabeçalho da conversa também mostra “Online · Maya”, invertendo e repetindo o nome, enquanto o desenho de negócio pede “Maya” + ponto verde + “Online”.

Quem sente: pessoa convidada e usuários autenticados no primeiro contato com a Maya; QA ao comparar com BUSINESS/27.

Hipótese de causa raiz (não bloqueante nesta spec): interpolação de `{nome}` com string vazia e montagem incorreta do cabeçalho.

## 2. Necessidade de negócio

Remover a impressão de produto quebrado (“Oi, !”) no primeiro contato com a assistente e alinhar o cabeçalho ao especificado em negócio. A entrega é verificada visualmente nas condições de QA, sem alterar o escopo de respostas da Maya.

## 3. Objetivo e resultado observável

Quando a conversa abre:
- Convidado vê a saudação com fallback “viajante” (ex.: “Oi, viajante! Sou a Maya…”).
- Conta autenticada vê a saudação com o primeiro nome (ex.: “Oi, Jean! Sou a Maya…”).
- O cabeçalho mostra “Maya” + ponto verde + “Online”, sem repetir o nome nem invertê-lo.

## 4. Usuários e permissões

| Persona/papel | O que pode fazer | Restrições |
| ------------- | ---------------- | ---------- |
| Convidado | Abrir a Maya e ver a saudação com fallback | Igual ao `modo-convidado`; não altera permissões |
| Conta autenticada | Abrir a Maya e ver a saudação com primeiro nome | Não altera permissões nem respostas |

## 5. Escopo

### 5.1 Dentro do escopo

- Saudação da primeira mensagem na conversa da Maya:
  - Convidado: usar fallback “viajante”.
  - Conta: usar o primeiro nome da conta (primeiro token do nome, com espaços aparados).
- Cabeçalho: exibir “Maya” + ponto verde + rótulo “Online” (nessa ordem), sem repetir o nome.
- Internacionalização via gen_l10n (pt-BR, en, es) com placeholder para o nome:
  - Chaves sugeridas:
    - `mayaGreetingWithName(name)` → pt-BR: “Oi, {name}! Sou a Maya. Estou aqui para tirar dúvidas, sem atrapalhar. Em que posso ajudar?”
    - `mayaGreetingGuest()` → pt-BR: “Oi, viajante! Sou a Maya. Estou aqui para tirar dúvidas, sem atrapalhar. Em que posso ajudar?”
    - `mayaHeaderOnline()` → pt-BR: “Online”
  - Exemplos de tradução (orientativo): en: “traveler”, es: “viajero”.

### 5.2 Fora de escopo

- Conteúdo e lógica das respostas da Maya, atalhos e histórico.
- Regras de exibição do balão e telas onde o balão aparece (ver `029-maya.md`).
- Outras correções de layout ou temas fora do cabeçalho.

## 6. Comportamento esperado

- Primeira mensagem:
  - Se `displayName` for vazio, nulo ou espaços em branco após trim: usar `mayaGreetingGuest()`.
  - Caso contrário: extrair o primeiro nome como o primeiro token de `displayName` após normalizar espaços e usar `mayaGreetingWithName(name)`.
  - Em nenhum caso renderizar “, !”.
- Cabeçalho:
  - Texto fixo “Maya”.
  - Indicador de status: ponto verde `#7BD389` e rótulo localizável `mayaHeaderOnline()`.
  - Não incluir o nome do usuário no cabeçalho.

## 7. Critérios de aceite

- [ ] AC-O1 — Dado convidado, quando a conversa da Maya abre, então a primeira mensagem não contém “, !” e usa o fallback definido (“Oi, viajante! …”); verificado por print no frame 390×844 em `web.mayahtrip.com` (pt-BR).
- [ ] AC-O2 — Dado o cabeçalho da conversa, quando lido, então mostra “Maya” e “Online” com ponto verde, sem duplicar o nome; verificado por print no frame 390×844 em `web.mayahtrip.com` (pt-BR).

## 8. Premissas e decisões

| ID  | Tipo     | Descrição | Dono | Validação |
| --- | -------- | --------- | ---- | --------- |
| D-1 | decisão  | Fallback para convidado é “viajante”, consistente com `05-inicio.md`. | produto | inspeção visual |
| D-2 | decisão  | Para conta, usar o primeiro nome (primeiro token do `displayName` aparado). | produto | teste de widget |
| D-3 | decisão  | Cabeçalho exibe “Maya” + ponto verde + “Online” (i18n), sem repetir nome. | produto | inspeção visual |
| D-4 | decisão  | Textos via gen_l10n nas línguas: pt-BR, en, es; chaves com placeholder. | app | revisão i18n |
| P-1 | premissa | `displayName` já está disponível no app quando a conversa abre. | app | teste de widget |

## 9. Impactos

| Área                   | Impacto |
| ---------------------- | ------- |
| Arquitetura/contratos  | Nenhum contrato novo; apenas l10n no app Flutter. |
| Dados                  | Leitura do `displayName`; sem escrita. |
| UI/UX e acessibilidade | Saudação correta e cabeçalho conforme BUSINESS/27; sem vírgula solta. |
| Segurança              | Não se aplica. |
| Observabilidade        | Não se aplica. |

## 10. Plano de testes

- Widget/unitário:
  - Convidado: `displayName` ausente/vazio/whitespace → `mayaGreetingGuest()`.
  - Conta: `displayName` “Jean Lucas” → name “Jean” em `mayaGreetingWithName(name)`.
- Manual (QA):
  - Viewport 390×844 (e desktop 1366×768): prints dos AC-O1 e AC-O2 em `web.mayahtrip.com` (pt-BR).

## 11. Riscos e rollback

| Risco | Prob. | Impacto | Mitigação |
| ----- | ----- | ------- | --------- |
| Extração do primeiro nome lida mal com nomes compostos | baixa | baixa | Regra explícita: primeiro token; ajuste futuro em tarefa própria se necessário |

- Rollback: reverter apenas a montagem das strings e do cabeçalho da conversa.
- Critério para abortar: se o `displayName` não estiver disponível de forma consistente em tempo de abertura da conversa (ver P-1), documentar e replanejar.

## 12. Perguntas em aberto

| Pergunta | Bloqueante? | Dono | Prazo |
| -------- | ----------- | ---- | ----- |
| Tradução de “viajante” em es: “viajero”, “viajera” ou neutro? | não | produto/i18n | refine-spec |
| Tradução de “Online” em es: “En línea”, “Conectada(o)”? | não | produto/i18n | refine-spec |

## 13. Resultado

Pronto quando os AC-O1 e AC-O2 passarem com prints na íntegra e a saudação nunca exibir “, !”, com fallback correto no convidado e primeiro nome na conta.

