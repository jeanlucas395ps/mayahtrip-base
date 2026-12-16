# KAN-168: Acessibilidade do wizard de nova viagem e senha do login

**Status:** implementada (stage) · **Task:** KAN-168 · **Repo:** mayahtrip-app · **Última atualização:** 05/12/2026

## Contexto
Com a árvore de semantics ativa, o QA encontrou no app web:
1. Os campos «Buscar cidade» (passo 1 e tela de busca de cidade) sem nome acessível.
2. Os atalhos do passo 3 lidos como «A M Casal 2 adultos», com as iniciais dos avatares decorativos no nome.
3. O campo de senha do login com `autocomplete=off`.

## Regras
- Campos «Buscar cidade»: o `TextField` fica dentro de `Semantics(label: buscarCidadeHint, textField: true)`. O rótulo é traduzido (pt «Buscar cidade», en «Search city», es «Buscar ciudad») e o visual não muda.
- Atalhos do passo 3 (`_AtalhoCard`):
  - Os avatares ficam em `ExcludeSemantics`.
  - O cartão vira um botão com nome «{rótulo}, {subtítulo}», por exemplo «Casal, 2 adultos», com estado selecionado e `onTap`.
- Senha do login: já usa `AutofillGroup` + `AutofillHints.password` (corrigido em 03/12, commit 4442bee, KAN-178), o que no web vira `autocomplete=current-password`. Esta task só adiciona o teste que trava esse comportamento.

## Critérios de aceite
- AC-O1: o campo «Buscar cidade» tem label (pt/en/es).
- AC-O2: o nome dos atalhos não contém as iniciais dos avatares.
- AC-O3: a senha do login tem `autofillHints` com `password` e continua oculta.

## Testes
`test/ui/features/nova_viagem/kan_168_a11y_test.dart` (6 testes).

## Fora de escopo
Inspeção do DOM real no navegador; o teste cobre a árvore de semantics do Flutter.
