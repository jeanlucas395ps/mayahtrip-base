# [QA][app-v2] Corrigir quebra de linha do número nos contadores do passo 3 (KAN-122)

- Slug: `kan-122-contador-adultos-criancas`
- Status: `rascunho`
- Data: 2026-12-02
- Última atualização: 2026-12-02
- Responsável: Developer MayahTrip
- Repositório: `mayahtrip-app`
- Docs relacionados: `.docs/BUSINESS/14-nova-viagem.md` (Passo 3: Adultos 1–10, Crianças 0–10), `.docs/DESIGN_SYSTEM.md` («Não fechar sozinho» / fonte grande — fora), `.docs/QA.md`, specs `016-nova-viagem.md`, `078-layout-nova-viagem.md`
- Specs relacionadas: `nova-viagem` (`016-nova-viagem.md`), `layout-nova-viagem` (`078-layout-nova-viagem.md`); irmãs desta fila: `kan-128-cartoes-resultado-busca`, `kan-120-circle-flags-destinos`, `kan-121-aba-carteira`, `kan-123-email-invalido-convidar`
- ADRs relacionados: nenhum
- Issue: [KAN-122](https://mayahtripdev.atlassian.net/browse/KAN-122) · épico [KAN-7](https://mayahtripdev.atlassian.net/browse/KAN-7)

## 1. Contexto

**Problema:** no passo «Quem vai com você?», ao aumentar Adultos até o máximo (10), o número «10» quebra em duas linhas («1» sobre «0»), deformando a linha do contador. O contador de «Quantos dias?» (até 30) não quebra.

**Impacto:** layout quebrado no limite válido (BUSINESS/14: Adultos 1–10; Crianças 0–10).

**Hipótese (não bloqueante):** largura do `Text` do contador limitada a ~1 dígito (`SizedBox`/`ConstrainedBox`) sem `softWrap: false`.

Evidência QA: `23-step3-email-invalid.png` (contador com 1/0 empilhados).

## 2. Necessidade de negócio

Manter o passo 3 utilizável e alinhado no limite superior dos contadores, sem aparência de UI quebrada.

## 3. Objetivo e resultado observável

Com Adultos = 10 e com Crianças = 10, o número permanece numa só linha, com largura suficiente para 2 dígitos, alinhado entre as duas linhas de contador.

## 4. Usuários e permissões

| Persona/papel | O que pode fazer | Restrições |
| ------------- | ---------------- | ---------- |
| Convidado / autenticado no passo 3 | Ajustar Adultos e Crianças até 10 sem quebra visual | Limites 1–10 / 0–10 de `14-nova-viagem` |
| QA | Print com valores em 10 | staging 390×844 |

## 5. Escopo

### 5.1 Dentro do escopo

- Contadores de **Adultos** e **Crianças** no passo 3 do assistente.
- Garantir que o número (até 2 dígitos no máximo do produto) não quebra de linha; largura mínima adequada e/ou `softWrap: false` (sugestão da issue).

### 5.2 Fora de escopo

- Fonte grande do sistema / acessibilidade tipográfica extrema (`DESIGN_SYSTEM` «Não fechar sozinho») — a issue exclui esse caso como obrigação.
- Contador «Quantos dias?» do passo 2 (já não quebra; não é alvo, salvo regressão).
- Specs irmãs: `kan-128-cartoes-resultado-busca`, `kan-120-circle-flags-destinos`, `kan-121-aba-carteira`, `kan-123-email-invalido-convidar`.

## 6. Comportamento esperado

1. No passo 3, o utilizador incrementa Adultos até 10: o «10» aparece numa única linha, alinhado verticalmente com a linha de Crianças.
2. Idem para Crianças = 10.
3. Botões − / + e limites (Adultos 1–10, Crianças 0–10) permanecem como em `016-nova-viagem`.

## 7. Critérios de aceite

### Obrigatórios (AC-O)

- [ ] **AC-O1** — Dado Adultos = 10, quando se observa o contador, então o número está em uma linha e alinhado com «Crianças»; verificado por print; ambiente: staging `web.mayahtrip.com`, viewport 390×844, pt-BR.

- [ ] **AC-O2** — Dado Crianças = 10, quando se observa o contador, então o número está em uma linha e alinhado com «Adultos»; verificado por print; ambiente: staging `web.mayahtrip.com`, viewport 390×844, pt-BR.

### Desejáveis (AC-D)

- não se aplica — a issue não define AC-D.

### Como validar (issue)

- Percorrer AC-O; AC-D N/A.
- Aprovação só se AC-O passarem.
- Ambientes: `web.mayahtrip.com` (390×844 e 1366×768) e, quando houver build de loja, iOS/Android.

## 8. Premissas e decisões

| ID  | Tipo     | Descrição | Dono | Validação |
| --- | -------- | --------- | ---- | --------- |
| P-1 | premissa | Máximos do produto: Adultos 10, Crianças 10 (`14-nova-viagem.md`); 2 dígitos bastam para o valor. | produto | BUSINESS/14 |
| D-1 | decisão | Correção nos dois contadores do passo 3 (issue inclui Adultos e Crianças). | produto | AC-O1/O2 |
| D-2 | decisão | Fonte grande do sistema fora de escopo desta issue. | produto | issue |

## 9. Impactos

| Área                   | Impacto |
| ---------------------- | ------- |
| Arquitetura/contratos  | nenhum |
| Dados                  | nenhum |
| UI/UX e acessibilidade | Layout do número nos contadores |
| Segurança              | nenhum |
| Observabilidade        | nenhum |

## 10. Plano de testes

- Widget/unitário: golden/layout com Adultos=10 e Crianças=10 sem quebra de linha.
- Integração: não se aplica.
- Manual 390×844: passo 3 → Adultos 10 (AC-O1) → Crianças 10 (AC-O2); desktop 1366×768.
- Casos de borda: valor 1 dígito ainda centrado; não alterar limites do produto.

## 11. Riscos e rollback

| Risco | Probabilidade | Impacto | Mitigação |
| ----- | ------------- | ------- | --------- |
| Largura fixa excessiva desalinha − / + | média | baixo | espelhar o padrão do contador de dias |
| Fonte do SO muito grande ainda quebra (fora de escopo) | baixa | baixo | documentado como fora; não bloquear AC |

- Rollback: reverter constraints/`softWrap` do Text do contador.
- Critério para abortar: contadores deixam de incrementar/decrementar.

## 12. Perguntas em aberto

| Pergunta | Bloqueante? | Dono | Prazo |
| -------- | ----------- | ---- | ----- |
| Largura mínima exacta (px) vs. `minWidth` em dígitos (`ch`) — copiar o contador de dias? | não | Developer | na implementação |
| Com acessibilidade de texto grande, há meta mínima além do «fora de escopo», ou só o viewport QA? | não | a11y / produto | se o QA reabrir |

## 13. Resultado

Nos contadores Adultos e Crianças do passo 3, o valor 10 permanece numa só linha e alinhado, sem quebra «1»/«0».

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
