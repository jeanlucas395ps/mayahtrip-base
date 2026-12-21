# Spec 231 — KAN-410: Design System básico de Botões e Chips

- **Tarefa Jira:** KAN-410 (*Padronizar estilos de botões e chips criando um Design System básico*)
- **Contexto relacionado:** KAN-397, KAN-364, KAN-340, KAN-409 (Hugeicons)
- **Repositório:** `mayahtrip-app`

## Objetivo
Eliminar divergências visuais, cores hardcoded e chips branco-sobre-branco (Light/Dark mode) criando uma camada básica, reutilizável e testável de tokens semânticos, botões (`MayahButton`, `MayahIconButton`) e chips (`MayahChip`), integrada aos ícones padronizados (`MayahTripIcon`).

## Componentes criados (`lib/ui/core/design_system/`)
1. **`mayah_tokens.dart`**:
   - `MayahSpacing`, `MayahRadius`, `MayahDurations`, `MayahControlSize` (`minTouchTarget: 44`, `buttonSm: 44`, `buttonMd: 48`, `buttonLg: 54`, `chipHeight: 38`), `MayahTypography`.
   - `MayahSemanticColors`: paleta semântica Light/Dark construída sobre `MayahTripColors`, garantindo contraste **WCAG AA (>= 4.5:1)** em todos os estados — inclusive chips selecionados (Light: `acaoRoxo` + branco; Dark: `acentoLima` + `textoSobreLima`, sem branco-sobre-branco).
2. **`mayah_button.dart`**:
   - `MayahButton`: variantes `primary`, `secondary`, `ghost`, `destructive`; tamanhos `sm`, `md`, `lg`; estados `default`, `hover`, `pressed`, `disabled`, `loading` (sem salto de layout e com bloqueio nativo de duplo clique via `onPressedAsync` ou `loading: true`); hitbox >= 44px.
   - `MayahIconButton`: botão somente ícone com hitbox >= 44x44 e tooltip/semântica.
3. **`mayah_chip.dart`**:
   - `MayahChip`: variantes `filter`, `choice`, `status`, `tag` (com `onRemove` e tooltip); estados `unselected`, `selected`, `disabled`; overflow seguro (`maxLines: 1`, `ellipsis`).
4. **`mayah_catalog_view.dart`** & **`docs/design-system-botoes-chips.md`**:
   - Tela de catálogo debug (`MayahDesignSystemCatalogView`) e guia rápido de uso.

## Telas migradas
- `lib/ui/features/busca/views/busca_view.dart`: `_ChipsFiltro` migrado para `MayahChip.filter` (removendo `Color(0xFF15122E)` hardcoded que quebrava no Dark mode).
- `lib/ui/features/carteira/views/carteira_view.dart`: `_ChipFiltro` migrado para `MayahChip.filter`.
- `lib/ui/features/explorar/views/explorar_view.dart`: diálogo de exclusão de post migrado para `MayahButton.ghost` e `MayahButton.destructive`.
- `lib/ui/features/nova_viagem/views/nova_viagem_wizard.dart`: `_ChipInteresse` migrado para `MayahSemanticColors.of(context)` com semântica e contraste Light/Dark.

## Testes
- `test/ui/core/kan_410_design_system_botoes_chips_test.dart`:
  - Contraste WCAG AA (>= 4.5:1) em Light e Dark mode para todos os pares de cores de botões e chips.
  - Variantes de `MayahButton` e `MayahIconButton`, hitbox >= 44px, `loading` sem salto de layout e bloqueio de duplo clique.
  - Variantes de `MayahChip` (`filter`, `choice`, `status`, `tag`, `disabled`) em Light e Dark mode no viewport `390x844` sem overflow.
  - Renderização do `MayahDesignSystemCatalogView` em Light e Dark mode.
- Regressão nas suítes de `busca`, `carteira`, `explorar`, `nova_viagem` e `kan_409`.
