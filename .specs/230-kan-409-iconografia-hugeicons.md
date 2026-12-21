# 230 — KAN-409: Padronizar iconografia do app utilizando Hugeicons como base

## Contexto
Pedido do Jean (21/12/2026): padronizar toda a iconografia do `app-v2` utilizando **Hugeicons** como base única, eliminando mistura entre vetores avulsos e `Icons.*` (Material).

## Avaliação de biblioteca, licença e bundle (AC-O1)
- **Pacote oficial:** `hugeicons ^4.5.0` (pub.dev).
- **Licença:** **MIT License** (apenas conjunto gratuito `strokeRounded`, sem ícones pagos/Pro).
- **Tecnologia:** vetores SVG declarativos em Dart (`List<List<dynamic>>`) com **tree-shaking nativo** — apenas os 94 ícones referenciados em `MayahTripIconData` entram no bundle final; sem fonte TTF (zero risco de tofu/quadrado vazio no Flutter Web).
- **Build release Web:** `flutter build web --release` passou limpo (`build/web/main.dart.js` = `4.0 MB`).

## Solução
- **Catálogo centralizado e tokens (`lib/ui/core/icons/mayahtrip_icon.dart`):**
  - `MayahIconSize`: `xs: 16`, `sm: 18`, `md: 20`, `lg: 24`, `xl: 28`.
  - `MayahIconStroke`: `padrao: 1.75` (espessura única uniforme `strokeRounded`).
  - `MayahIconColors`: tokens semânticos com suporte automático a Light e Dark mode (`primario`, `secundario`, `marca`, `sobreEscuro`, `erro`, `destaque`).
  - `MayahTripIconData`: todos os 75 ícones existentes + 19 ícones adicionais (94 ao todo) mapeados para `HugeIcons.strokeRounded*`.
  - `MayahTripIcon`: widget wrapper centralizado com `HugeIcon` e suporte a `semanticLabel`.
- **Migração completa de `Icons.*`:**
  - Migrados 52 usos diretos de `Icons.*` em 15 arquivos de `lib/` (mapas, escolher hora, estado de sincronização, avaliar parada, câmera ao vivo, comentários/curtidas, explorar, lugares salvos, meus documentos, galeria do lugar, escolher capa, perfil, perfil público, posts do perfil, hospedagem, importar roteiro, roteiro lista e seguidores).
  - Única exceção documentada: `switchToInputEntryModeIcon` e `switchToTimerEntryModeIcon` do `showTimePicker` nativo do Flutter SDK em `lib/ui/core/escolher_hora.dart`, cujo parâmetro exige o tipo `Icon?`.
- **Documentação e governança (AC-O2, AC-D1):**
  - Guia rápido em `mayahtrip-app/docs/iconografia-hugeicons.md`.
  - Teste automatizado `test/ui/core/kan_409_iconografia_hugeicons_test.dart` que renderiza todos os 94 ícones em Light e Dark mode, valida tokens/acessibilidade e falha caso novos usos diretos de `Icons.*` ou `CupertinoIcons.*` sejam adicionados em `lib/`.
