# [Bug][app-v2] «Unsupported operation: clear» ao abrir a aba Mala (KAN-154)

- Slug: `kan-154-mala-unsupported-clear`
- Status: `rascunho`
- Data: 2026-12-02
- Última atualização: 2026-12-02
- Responsável: Developer MayahTrip
- Repositório: `mayahtrip-app`
- Docs relacionados: `.docs/BUSINESS/23-mala.md`, `.docs/BUSINESS/16-viagem-capa-e-abas.md`, `.docs/BUSINESS/14-nova-viagem.md`, `.docs/QA.md`, `.docs/DESIGN_SYSTEM.md`
- Specs relacionadas: irmãs do lote (`kan-107-metadados-icones-robots-web`, `kan-170-roteiro-zero-paradas-apos-geracao`, `kan-153-distribuir-paradas-roteiro-sugerido`, `kan-149-i18n-residual-inicio-assistente`); conteúdo do catálogo inicial de itens — KAN-150 (fora)
- ADRs relacionados: nenhum
- Issue: [KAN-154](https://mayahtripdev.atlassian.net/browse/KAN-154) · lote [KAN-151](https://mayahtripdev.atlassian.net/browse/KAN-151)
- Dependência: nenhuma

## 1. Contexto

**Problema:** ao abrir a aba **Mala** de uma viagem, o app rebenta com `Unsupported operation: clear` em vez de mostrar a lista / estado vazio.

**Quem sente:** qualquer viajante que abre a aba Mala; QA no fluxo pós-criação de viagem.

**Fatos:**

- Causa provável fechada no pedido: **mutação de lista imutável** (ex. `clear` / `add` em lista const/unmodifiable vinda do parse/API).
- Comportamento de produto (`BUSINESS/23`): progresso «X de Y prontos», grupos por categoria, estado de sugestão, campo adicionar.
- Viagens do assistente começam com lista curta (`BUSINESS/14`); catálogo completo inicial é A DEFINIR / KAN-150.

## 2. Necessidade de negócio

A aba Mala é um dos cinco pilares da viagem; uma exceção ao abrir bloqueia o checklist partilhado do grupo e impede validar o resto do fluxo.

## 3. Objetivo e resultado observável

1. Viagem com mala na API → itens agrupados por categoria e progresso «N de M» alinhado à API; se a lista vier vazia → estado vazio acionável (sem exceção).
2. Falha da API de mala (offline) → mensagem localizada + «Tentar de novo», sem texto de exceção.
3. Mensagem de erro também em en/es (AC-D1).

## 4. Usuários e permissões

| Persona/papel | O que pode fazer | Restrições |
| ------------- | ---------------- | ---------- |
| Dono / Viajante supremo / experiente | Ver e usar a mala (conforme papel em `BUSINESS/16`) | Assistente júnior: somente leitura |
| Viajante offline / API em falha | Ver erro localizado e tentar de novo | Sem stack trace na UI |

## 5. Escopo

### 5.1 Dentro do escopo

- `mayahtrip-app`: corrigir a abertura da aba Mala para não mutar lista imutável; renderizar grupos + progresso a partir da API; estado vazio acionável; estado de erro localizado com retry.
- Caminhos prováveis: `lib/ui/features/mala/views/mala_view.dart`, `lib/ui/features/mala/view_models/mala_view_model.dart`, `lib/data/api/mala_api.dart`, testes em `test/ui/features/mala/`.
- Chaves ARB para erro / retry / vazio nos locales do app (pt, pt_BR, en, es — alinhado ao gen_l10n do projeto; AC-D1 exige en/es).

### 5.2 Fora de escopo

- Conteúdo / catálogo inicial completo de itens da mala — **KAN-150**.
- Definir mala individual por pessoa ou remover/editar item (`BUSINESS/23` A DEFINIR).
- Specs irmãs deste lote.
- Alterar contrato da API de mala além do necessário para consumir a resposta sem crash.

## 6. Comportamento esperado

1. Abrir aba Mala com payload válido e itens → sem exceção; itens agrupados por categoria; progresso «N de M» (ou «X de Y prontos» conforme copy actual) alinhado aos totais da API.
2. Payload válido com lista vazia → estado vazio acionável (CTA alinhado a `BUSINESS/23` / padrões do app — ex. adicionar item), **sem** `Unsupported operation: clear` nem ecrã vermelho.
3. Falha de rede / API de mala → mensagem localizada (não `toString` da exceção) e acção «Tentar de novo» que volta a pedir a API.
4. Com locale `en` ou `es`, a mensagem de erro (e o retry) não ficam em português (AC-D1).

## 7. Critérios de aceite

### Obrigatórios (AC-O)

- [ ] **AC-O1** — Dado uma viagem com mala na API (com itens ou lista vazia), quando se abre a aba Mala, então: com itens, aparecem agrupados por categoria e o progresso «N de M» está alinhado à API; com lista vazia, aparece estado vazio acionável; em nenhum caso ocorre exceção `Unsupported operation: clear`; verificado por teste de ViewModel/widget + manual 390×844; ambiente: HML/staging.

- [ ] **AC-O2** — Dado falha da API de mala (offline / erro de rede), quando se abre ou actualiza a aba Mala, então a UI mostra mensagem localizada e «Tentar de novo», **sem** texto de exceção (`Unsupported operation`, stack, etc.); verificado por teste com repositório/API mock a falhar + inspeção UI; ambiente: teste local + HML.

### Desejáveis (AC-D)

- [ ] **AC-D1** — Dado locale `en` e, em seguida, `es`, quando a API de mala falha, então a mensagem de erro (e o CTA de retry) estão no idioma activo; verificado por teste i18n / pump com `AppLocalizations`; ambiente: teste local.

## 8. Premissas e decisões

| ID  | Tipo     | Descrição | Dono | Validação |
| --- | -------- | --------- | ---- | --------- |
| P-1 | premissa | Causa provável = mutação de lista imutável no cliente | issue | falha some ao copiar para lista mutável / não chamar `clear` em const |
| P-2 | premissa | Copy de vazio/erro/retry usa gen_l10n; não string solta | QA.md / DESIGN_SYSTEM | AC-O2, AC-D1 |
| D-1 | decisão | Catálogo inicial de itens fora (KAN-150) | pedido | fora de escopo |
| D-2 | decisão | Ordem do lote: após KAN-153 na fila de specs | Orquestrador | breakdown-specs |

## 9. Impactos

| Área                   | Impacto |
| ---------------------- | ------- |
| Arquitetura/contratos  | Possível ajuste no mapeamento DTO → modelo (lista mutável / copy) |
| Dados                  | Sem mudança de schema; só consumo |
| UI/UX e acessibilidade | Estados vazio e erro; sem crash |
| Segurança              | Sem mudança |
| Observabilidade        | Erro de rede pode ir a log sem stack na UI |

## 10. Plano de testes

- Widget/unitário: abrir mala com lista unmodifiable → não lança; itens agrupados; progresso N/M; lista vazia → empty state; API throw → mensagem + retry.
- i18n: en/es para mensagem de erro (AC-D1).
- Manual 390×844: viagem com mala; toggle airplane mode → erro → Tentar de novo.
- Casos de borda: lista const do `jsonDecode`; refresh após retry com sucesso.

## 11. Riscos e rollback

| Risco | Probabilidade | Impacto | Mitigação |
| ----- | ------------- | ------- | --------- |
| Corrigir só um caminho (`clear`) e deixar `addAll` noutro | média | alto | testes com listas unmodifiable |
| Empty state sem CTA | baixa | médio | AC-O1 «acionável» |

- Rollback: reverter PR do app.
- Critério para abortar: regressão que impede marcar itens prontos no caminho feliz.

## 12. Perguntas em aberto

| Pergunta | Bloqueante? | Dono | Prazo |
| -------- | ----------- | ---- | ----- |
| Copy exacta do empty state (pt) — reutilizar chave existente ou nova? | não | copy / Developer | na implementação |
| A mala vazia do assistente (3+2 itens de `BUSINESS/14`) vs vazia real: ambos cobertos por AC-O1? | não | QA | no teste |

## 13. Resultado

Abrir a aba Mala nunca lança `Unsupported operation: clear`; mostra grupos e progresso alinhados à API, empty state acionável se vazio, e erro localizado com «Tentar de novo» se a API falhar (en/es no AC-D1).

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
