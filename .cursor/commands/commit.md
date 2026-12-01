---
description: Analisa mudanças pendentes, cria commit em Conventional Commits com Cursor como co-autor e faz push
---

# Commit

Analise as mudanças pendentes deste repositório, crie um commit seguindo Conventional Commits com Cursor como co-autor e faça push.

O procedimento é o mesmo nos dois agentes. O co-autor é quem está executando: neste arquivo, Cursor. No Claude, `.claude/commands/commit.md` usa Claude.

- Cursor: `.cursor/commands/commit.md`, invocado como `/commit`
- Claude: `.claude/commands/commit.md`, invocado como `/commit`

Contexto adicional: $ARGUMENTS

## 1. Inspecione antes de agir

Rode:

```bash
git status --short --branch
git diff
git diff --cached
git log --oneline -10
git remote -v
git rev-parse --abbrev-ref HEAD
```

- Leia o diff completo, não apenas os nomes dos arquivos.
- Liste os arquivos untracked que farão parte do commit.
- Identifique o propósito real da mudança antes de escolher tipo, escopo e assunto.
- Se `$ARGUMENTS` indicar uma intenção específica, use-a como contexto, mas valide contra o diff real.
- Quando o commit for o fechamento de uma spec, confirme que os gates de `.docs/QA.md` estão verdes; se não estiverem, aborte.

## 2. Aborte sem alterar o repositório quando

- Não houver mudanças para commitar (working tree limpo e nada em stage).
- Houver `.env`, `.env.*`, credenciais, chaves, tokens, certificados, dumps ou qualquer segredo entre as mudanças.
- Houver conflito de merge não resolvido, rebase ou cherry-pick em andamento, ou `HEAD` destacado.
- Houver mudanças não relacionadas entre si. Nesse caso, proponha commits separados e execute um commit por mudança coesa.
- Os gates de `.docs/QA.md` estiverem vermelhos ou a execução da spec estiver bloqueada.

Explique o motivo do aborto e o que precisa ser feito. Nunca use `--no-verify`.

## 3. Monte a mensagem

Formato:

```text
<tipo>(<escopo>): <assunto>

<corpo opcional>

Co-authored-by: Cursor <cursoragent@cursor.com>
```

Regras:

- Tipos permitidos: `feat`, `fix`, `refactor`, `test`, `docs`, `chore`, `build`, `ci`, `perf`, `style`, `revert`.
- Escopo curto e em minúsculas: `api`, `app`, `web`, `docs`, `tooling`, `infra`, `db`, `repo` ou o domínio alterado.
- Assunto no imperativo, em minúsculas, sem ponto final, com o header de até 72 caracteres.
- Corpo explica o que mudou e por quê, quebrado em ~72 colunas quando necessário.
- Mudança incompatível: use `!` no header e o footer `BREAKING CHANGE: <descrição>`.
- Não misture assuntos diferentes no mesmo commit.
- A mensagem precisa passar no `commitlint` com `@commitlint/config-conventional`.
- O trailer `Co-authored-by: Cursor <cursoragent@cursor.com>` entra em todo commit.

## 4. Faça stage e commit

- Adicione apenas os arquivos revisados. Prefira caminhos explícitos; se usar `git add -A`, confirme antes que não há segredo nem artefato.
- Nunca adicione `node_modules`, `.next`, `dist`, `build`, `coverage`, `.turbo` ou arquivos locais ignorados.
- Crie o commit com HEREDOC para preservar corpo e trailer:

```bash
git commit -m "$(cat <<'EOF'
<tipo>(<escopo>): <assunto>

<corpo>

Co-authored-by: Cursor <cursoragent@cursor.com>
EOF
)"
```

- Se o hook falhar, corrija a causa. Não use `--no-verify`.
- Se houver mais de um commit, repita o processo para cada um, sempre com o trailer.

## 5. Faça push

- Com upstream configurado: `git push`.
- Sem upstream, mas com remoto: `git push -u origin HEAD`.
- Sem remoto configurado: não invente destino. Crie o commit local e reporte que o push não foi executado, instruindo a configurar o remoto.
- Nunca use `--force` nem `--force-with-lease`.
- Se o push falhar, reporte a saída real. Não reescreva histórico para resolver.

## 6. Reporte

Informe:

- branch atual;
- hash curto e mensagem do commit (ou commits);
- arquivos incluídos;
- destino e resultado do push, ou o motivo de não ter sido executado;
- qualquer arquivo deixado de fora, com motivo.
