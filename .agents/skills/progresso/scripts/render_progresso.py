#!/usr/bin/env python3
"""Gera progresso.html a partir da leitura em JSON. Sem dependência externa."""

import html
import json
import sys
from pathlib import Path


def esc(value):
    return html.escape(str(value), quote=True)


def itens(lista):
    if not lista:
        return "<li>Nada registrado nesta leitura.</li>"
    return "".join(f"<li>{esc(item)}</li>" for item in lista)


def media(valores):
    if not valores:
        return 0
    return round(sum(valores) / len(valores))


def tom(percent):
    if percent >= 70:
        return "alta"
    if percent >= 30:
        return "media"
    return "baixa"


def barra(percent):
    return (
        f'<div class="trilho" role="meter" aria-valuemin="0" aria-valuemax="100" '
        f'aria-valuenow="{percent}" aria-label="Production ready {percent}%">'
        f'<span class="preenchimento {tom(percent)}" style="width:{percent}%"></span>'
        f"</div>"
    )


def cartao(item):
    return f"""
    <article class="cartao">
      <header>
        <h3>{esc(item["nome"])}</h3>
        <strong>{item["percent"]}%</strong>
      </header>
      {barra(item["percent"])}
      <p>{esc(item.get("resumo", ""))}</p>
    </article>
    """


def dependencia(item):
    deps = item.get("depende_de") or []
    if not deps:
        return "nao", "Sem dependência", "Não espera outra spec. Pode ser verificada sozinha."
    nomes = ", ".join(f"{d['id']} {d['titulo']}" for d in deps)
    return "sim", f"Depende de {len(deps)}", f"Depende de: {nomes}."


def feature(item):
    descartada = " descartada" if item.get("descartada") else ""
    nome = f"{item['titulo']} {item['slug']}".lower()
    marca, rotulo, frase = dependencia(item)
    return f"""
    <details class="feature{descartada}" data-repo="{esc(item['repo'])}" data-dep="{marca}" data-nome="{esc(nome)}">
      <summary>
        <span class="num">{esc(item["id"])}</span>
        <span class="nome">
          <b>{esc(item["titulo"])}</b>
          <small>{esc(item["repo"])} · {esc(item["status"])} <span class="selo {marca}">{esc(rotulo)}</span></small>
        </span>
        {barra(item["percent"])}
        <span class="pct {tom(item["percent"])}">{item["percent"]}%</span>
      </summary>
      <div class="corpo">
        <div>
          <h4>Pronto</h4>
          <ul>{itens(item.get("pronto", []))}</ul>
        </div>
        <div>
          <h4>Falta para produção</h4>
          <ul>{itens(item.get("falta", []))}</ul>
          <p class="dep">{esc(frase)}</p>
        </div>
      </div>
    </details>
    """


def render(dados):
    features = dados["features"]
    ativas = [f for f in features if not f.get("descartada")]
    media_features = media([f["percent"] for f in ativas])
    por_repo = {}
    for repo in ("app", "api", "web", "painel", "e2e"):
        grupo = [f["percent"] for f in ativas if f["repo"] == repo]
        por_repo[repo] = media(grupo) if grupo else 0

    plat = {p["id"]: p["percent"] for p in dados["plataformas"]}
    overall = round(
        0.50 * media_features
        + 0.15 * plat.get("infra", 0)
        + 0.10 * plat.get("arquitetura", 0)
        + 0.10 * plat.get("painel", 0)
        + 0.10 * plat.get("web", 0)
        + 0.05 * plat.get("e2e", 0)
    )

    cartoes = [
        {"nome": "Overall", "percent": overall, "resumo": "50% features, 15% infra, 10% arquitetura, 10% painel, 10% web, 5% e2e. Spec descartada fica de fora."},
        {"nome": "Features", "percent": media_features, "resumo": f"{len(ativas)} specs na média. {sum(1 for f in features if f.get('descartada'))} descartada, fora da conta."},
        {"nome": "App", "percent": por_repo["app"], "resumo": "Média das specs do Flutter. Tela mocada não chega a 40."},
        {"nome": "API", "percent": por_repo["api"], "resumo": "Média das specs do NestJS."},
        {"nome": "Web", "percent": plat.get("web", 0), "resumo": "Site de planos, além das specs."},
        {"nome": "Painel", "percent": plat.get("painel", 0), "resumo": "Operação interna, além das specs."},
        {"nome": "E2E", "percent": plat.get("e2e", 0), "resumo": "Jornada do viajante no Playwright."},
    ]
    for plataforma in dados["plataformas"]:
        if plataforma["id"] in ("infra", "arquitetura"):
            cartoes.append({"nome": plataforma["nome"], "percent": plataforma["percent"], "resumo": plataforma.get("resumo", "")})

    blocos_plat = []
    for plataforma in dados["plataformas"]:
        blocos_plat.append(
            f"""
            <details class="feature plataforma">
              <summary>
                <span class="nome"><b>{esc(plataforma["nome"])}</b><small>{esc(plataforma.get("resumo", ""))}</small></span>
                {barra(plataforma["percent"])}
                <span class="pct {tom(plataforma["percent"])}">{plataforma["percent"]}%</span>
              </summary>
              <div class="corpo">
                <div><h4>Pronto</h4><ul>{itens(plataforma.get("pronto", []))}</ul></div>
                <div><h4>Falta para produção</h4><ul>{itens(plataforma.get("falta", []))}</ul></div>
              </div>
            </details>
            """
        )

    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>MayahTrip — progresso para produção</title>
  <style>
    :root {{
      --pri: #2B207F;
      --ink: #15122E;
      --mut: #5E5A73;
      --bg: #F4F3F8;
      --card: #fff;
      --line: #E5E3EC;
      --soft: #EBE8FF;
      --lime: #C9FF27;
      --alta: #3A6B00;
      --media: #8A5A00;
      --baixa: #962A10;
      --fill-alta: #7CC243;
      --fill-media: #F2B84B;
      --fill-baixa: #D2462A;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      background: var(--bg);
      color: var(--ink);
      font: 16px/1.45 "Avenir Next", "Segoe UI", sans-serif;
    }}
    header.topo {{
      background: var(--pri);
      color: white;
      padding: 36px 28px 28px;
    }}
    header.topo p {{ color: #D9D4F2; max-width: 68ch; }}
    h1 {{ font-family: Palatino, "Iowan Old Style", Georgia, serif; font-weight: 600; font-size: 40px; margin: 0 0 8px; letter-spacing: -0.03em; }}
    h2 {{ font-family: Palatino, Georgia, serif; font-size: 28px; margin: 36px 0 12px; }}
    main {{ max-width: 1080px; margin: 0 auto; padding: 8px 20px 64px; }}
    .grade {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 12px; margin-top: -28px; }}
    .cartao {{ background: var(--card); border: 1px solid var(--line); border-radius: 18px; padding: 16px; }}
    .cartao header {{ display: flex; justify-content: space-between; align-items: baseline; gap: 8px; }}
    .cartao h3 {{ margin: 0; font-size: 15px; }}
    .cartao strong {{ font-variant-numeric: tabular-nums; font-size: 22px; }}
    .cartao p {{ color: var(--mut); font-size: 13px; margin: 8px 0 0; }}
    .ferramentas {{ display: flex; gap: 8px; flex-wrap: wrap; margin: 8px 0 16px; }}
    input, button {{
      border: 1px solid var(--line);
      background: white;
      color: var(--ink);
      border-radius: 999px;
      padding: 8px 14px;
      font: inherit;
    }}
    button[aria-pressed="true"] {{ background: var(--ink); color: white; border-color: var(--ink); }}
    .feature {{
      background: var(--card);
      border: 1px solid var(--line);
      border-radius: 16px;
      margin: 0 0 8px;
    }}
    .feature summary {{
      list-style: none;
      cursor: pointer;
      display: grid;
      grid-template-columns: auto 1fr auto;
      grid-template-areas: "num nome pct" "bar bar bar";
      gap: 8px 12px;
      align-items: center;
      padding: 12px 14px;
    }}
    .feature summary::-webkit-details-marker {{ display: none; }}
    .plataforma summary {{ grid-template-areas: "nome nome pct" "bar bar bar"; }}
    .num {{ grid-area: num; }}
    .nome {{ grid-area: nome; }}
    .feature summary .trilho {{ grid-area: bar; }}
    .pct {{ grid-area: pct; }}
    .num {{ font-variant-numeric: tabular-nums; color: var(--pri); font-weight: 700; }}
    .nome {{ display: flex; flex-direction: column; }}
    .nome small {{ color: var(--mut); }}
    .selo {{ display: inline-block; margin-left: 6px; padding: 1px 8px; border-radius: 99px; font-size: 12px; font-weight: 700; }}
    .selo.nao {{ background: var(--soft); color: var(--pri); }}
    .selo.sim {{ background: #F1FFD1; color: #2C3A00; }}
    .dep {{ margin: 12px 0 0; color: var(--ink); }}
    .pct {{ font-variant-numeric: tabular-nums; font-weight: 700; text-align: right; }}
    .pct.alta, .preenchimento.alta {{ color: var(--alta); }}
    .pct.media {{ color: var(--media); }}
    .pct.baixa {{ color: var(--baixa); }}
    .trilho {{ height: 8px; background: var(--soft); border-radius: 99px; overflow: hidden; }}
    .preenchimento {{ display: block; height: 100%; border-radius: 99px; }}
    .preenchimento.alta {{ background: var(--fill-alta); }}
    .preenchimento.media {{ background: var(--fill-media); }}
    .preenchimento.baixa {{ background: var(--fill-baixa); }}
    .corpo {{ display: grid; grid-template-columns: 1fr 1fr; gap: 16px; padding: 0 16px 16px 78px; }}
    .plataforma .corpo {{ padding-left: 16px; }}
    .corpo h4 {{ margin: 0 0 6px; font-size: 13px; letter-spacing: 0.04em; text-transform: uppercase; color: var(--mut); }}
    .corpo ul {{ margin: 0; padding-left: 18px; }}
    .descartada {{ opacity: 0.72; }}
    .nota {{ color: var(--mut); font-size: 14px; }}
    @media (max-width: 720px) {{
      .corpo, .plataforma .corpo {{ grid-template-columns: 1fr; padding-left: 16px; }}
    }}
  </style>
</head>
<body>
  <header class="topo">
    <h1>Progresso para produção</h1>
    <p>Leitura de {esc(dados["gerado_em"])}. Cada barra é o quanto a feature aguentaria um viajante de verdade, não o quanto a spec foi escrita. Expanda uma linha para ver a evidência.</p>
  </header>
  <main>
    <section class="grade">
      {"".join(cartao(c) for c in cartoes)}
    </section>
    <h2>Plataformas</h2>
    {"".join(blocos_plat)}
    <h2>Features</h2>
    <div class="ferramentas">
      <input id="busca" type="search" placeholder="Filtrar por nome" aria-label="Filtrar features">
      <button type="button" data-repo="" aria-pressed="true">Todas</button>
      <button type="button" data-repo="app">App</button>
      <button type="button" data-repo="api">API</button>
      <button type="button" data-repo="web">Web</button>
      <button type="button" data-dep="" aria-pressed="true">Qualquer dependência</button>
      <button type="button" data-dep="nao">Sem dependência</button>
      <button type="button" data-dep="sim">Com dependência</button>
    </div>
    <p class="nota" id="contagem"></p>
    <div id="lista">
      {"".join(feature(f) for f in features)}
    </div>
  </main>
  <script>
    const busca = document.querySelector("#busca");
    const porRepo = [...document.querySelectorAll("button[data-repo]")];
    const porDep = [...document.querySelectorAll("button[data-dep]")];
    const itens = [...document.querySelectorAll("#lista .feature")];
    const contagem = document.querySelector("#contagem");
    let repo = "";
    let dep = "";
    function aplicar() {{
      const q = busca.value.trim().toLowerCase();
      let visiveis = 0;
      for (const item of itens) {{
        const okRepo = !repo || item.dataset.repo === repo;
        const okDep = !dep || item.dataset.dep === dep;
        const okNome = !q || item.dataset.nome.includes(q);
        const mostra = okRepo && okDep && okNome;
        item.hidden = !mostra;
        if (mostra) visiveis += 1;
      }}
      contagem.textContent = visiveis + " de " + itens.length + " linhas";
    }}
    function grupo(botoes, atual, ler) {{
      for (const botao of botoes) {{
        botao.addEventListener("click", () => {{
          atual(ler(botao));
          for (const outro of botoes) outro.setAttribute("aria-pressed", outro === botao ? "true" : "false");
          aplicar();
        }});
      }}
    }}
    busca.addEventListener("input", aplicar);
    grupo(porRepo, (valor) => {{ repo = valor; }}, (botao) => botao.dataset.repo);
    grupo(porDep, (valor) => {{ dep = valor; }}, (botao) => botao.dataset.dep);
    aplicar();
  </script>
</body>
</html>
"""


def main():
    if len(sys.argv) != 3:
        print("uso: render_progresso.py <dados.json> <progresso.html>", file=sys.stderr)
        sys.exit(2)
    dados = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    Path(sys.argv[2]).write_text(render(dados), encoding="utf-8")


if __name__ == "__main__":
    main()
