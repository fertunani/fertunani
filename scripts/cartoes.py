#!/usr/bin/env python3
"""Gera os cartões do perfil (linguagens.svg e resumo.svg) contando também os repositórios privados.

Uso:  GH_TOKEN=<token> python3 scripts/cartoes.py <usuário> <pasta de saída> [org1,org2]
O token precisa ler os repositórios privados (token "classic" com repo e read:user, ou o do `gh auth token`).
Só usa a biblioteca padrão do Python.
"""
import json
import os
import sys
import urllib.request
from datetime import date
from xml.sax.saxutils import escape

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from estilo import C, svg, ponto_azul  # noqa: E402

API = "https://api.github.com"
TOKEN = os.environ.get("GH_TOKEN") or os.environ.get("ACCESS_TOKEN") or ""

# Linguagens que não dizem nada do trabalho (marcação, gerado, configuração)
IGNORAR = {"HTML", "CSS", "SCSS", "Less", "Makefile", "Dockerfile", "Shell", "Batchfile", "PowerShell",
           "Procfile", "Jupyter Notebook", "Roff", "Smarty", "Mustache", "Handlebars", "EJS", "ERB",
           "Nix", "CMake", "M4", "Meson", "GLSL", "HLSL", "ShaderLab", "Vim Script", "Inno Setup"}

# Repositórios que contam como repositório, mas cujo código é quase todo de outro projeto (patches em cima
# de código de terceiros): ficam fora da soma das linguagens para não distorcer o cartão.
SEM_LINGUAGENS = {"fertunani/strata-mi50"}

def api(caminho, graphql=None):
    url = caminho if caminho.startswith("http") else API + caminho
    dados = json.dumps({"query": graphql}).encode() if graphql else None
    req = urllib.request.Request(url, data=dados, headers={
        "Authorization": f"Bearer {TOKEN}", "Accept": "application/vnd.github+json", "User-Agent": "cartoes-perfil"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r), r.headers.get("Link", "")


def paginas(caminho):
    url = API + caminho
    while url:
        lote, link = api(url)
        yield from lote
        url = ""
        for parte in link.split(","):
            if 'rel="next"' in parte:
                url = parte[parte.find("<") + 1:parte.find(">")]


def repositorios(usuario, orgs):
    vistos = {}
    for r in paginas("/user/repos?per_page=100&affiliation=owner"):
        if not r["fork"] and not r["archived"] and r["full_name"].lower() != f"{usuario}/{usuario}".lower():
            vistos[r["full_name"]] = r
    for org in orgs:
        for r in paginas(f"/orgs/{org}/repos?per_page=100&type=all"):
            if r["fork"] or r["archived"]:
                continue
            # só conta repositório da organização em que o usuário tem commit
            try:
                com, _ = api(f"/repos/{r['full_name']}/commits?author={usuario}&per_page=1")
            except Exception:
                com = []
            if com:
                vistos[r["full_name"]] = r
    return list(vistos.values())


def linguagens(repos):
    total = {}
    for r in repos:
        if r["full_name"] in SEM_LINGUAGENS:
            continue
        try:
            langs, _ = api(f"/repos/{r['full_name']}/languages")
        except Exception:
            continue
        for nome, bytes_ in langs.items():
            if nome not in IGNORAR:
                total[nome] = total.get(nome, 0) + bytes_
    return dict(sorted(total.items(), key=lambda kv: -kv[1]))


def contribuicoes(usuario):
    """Total do ano, contribuições por mês (conta as privadas se o perfil mostra as privadas) e ano de entrada."""
    q = """query { user(login: "%s") { createdAt contributionsCollection { contributionCalendar {
        totalContributions weeks { contributionDays { date contributionCount } } } } } }""" % usuario
    d, _ = api("/graphql", q)
    u = d["data"]["user"]
    cal = u["contributionsCollection"]["contributionCalendar"]
    ano = date.today().year
    meses = [0] * 12
    dias = []
    for w in cal["weeks"]:
        for dia in w["contributionDays"]:
            dias.append((dia["date"], dia["contributionCount"]))
            if dia["date"].startswith(str(ano)):
                meses[int(dia["date"][5:7]) - 1] += dia["contributionCount"]
    dias.sort()
    # sequências: a atual conta para trás a partir de hoje (ou de ontem, se hoje ainda está zerado)
    atual, i = 0, len(dias) - 1
    if i >= 0 and dias[i][1] == 0:
        i -= 1
    while i >= 0 and dias[i][1] > 0:
        atual, i = atual + 1, i - 1
    maior = corrida = 0
    for _, n in dias:
        corrida = corrida + 1 if n > 0 else 0
        maior = max(maior, corrida)
    return {"ano": cal["totalContributions"], "meses": meses, "desde": int(u["createdAt"][:4]),
            "seq_atual": atual, "seq_maior": maior, "dias_ativos": sum(1 for _, n in dias if n > 0)}


def _num(n):
    return f"{n:,}".replace(",", ".")


def _cresce(attr, de, para, atraso, dur):
    """Animação SMIL que segura 'de' até o atraso e vai a 'para'. O atributo do elemento já tem o valor final,
    então quem não roda animação (app do celular, leitores) vê o cartão completo."""
    t = atraso + dur
    return (f'<animate attributeName="{attr}" values="{de:.1f};{de:.1f};{para:.1f}" keyTimes="0;{atraso / t:.4f};1" '
            f'dur="{t:.2f}s" fill="freeze"/>')



def svg_painel(dados, langs, meses):
    """Painel de 1000 px no estilo das outras peças: números num cartão, linguagens e atividade do ano lado a lado."""
    W, partes = 1000, []
    ano = date.today().year

    # 1) números, num cartão só com divisórias
    tiles = [("Repositórios", _num(dados["repos"])), ("Privados", _num(dados["privados"])),
             (f"Contribuições em {ano}", _num(dados["ano"])), ("Linguagens", _num(dados["n_langs"]))]
    tw = W / len(tiles)
    t = [f'<rect x=".5" y=".5" width="{W - 1}" height="129" rx="20" fill="{C["cartao"]}" stroke="{C["borda"]}"/>']
    for i, (rot, val) in enumerate(tiles):
        x = i * tw
        if i:
            t.append(f'<line x1="{x}" y1="28" x2="{x}" y2="102" stroke="{C["borda"]}"/>')
        t.append(f'<text x="{x + tw / 2}" y="72" class="g" font-size="44" font-weight="300" fill="{C["texto"]}" text-anchor="middle" letter-spacing="-1">{escape(val)}</text>'
                 f'<text x="{x + tw / 2}" y="100" class="g" font-size="13" font-weight="500" fill="{C["sec"]}" text-anchor="middle">{escape(rot)}</text>')
    partes.append(f'<g class="sobe" style="animation-delay:.1s">{"".join(t)}</g>')

    # 2) linguagens: barras azuis, a maior cheia e as outras mais apagadas
    soma = sum(langs.values()) or 1
    top = [(k, v) for k, v in list(langs.items())[:7] if v / soma >= 0.005]
    resto = soma - sum(v for _, v in top)
    if resto > 0:
        top.append(("Outras", resto))
    y0, pw, ph = 152, 485, 340
    maior = max(v for _, v in top) if top else 1
    lin = []
    for i, (nome, v) in enumerate(top):
        y = y0 + 84 + i * 30
        w = 230 * v / maior
        op = max(.25, 1 - i * .12)
        lin.append(f'<text x="28" y="{y + 11}" class="g" font-size="14" font-weight="500" fill="{C["texto2"]}">{escape(nome)}</text>'
                   f'<rect x="140" y="{y}" width="230" height="12" rx="6" fill="{C["cartao2"]}"/>'
                   f'<rect x="140" y="{y}" width="{w:.1f}" height="12" rx="6" fill="{C["azul"]}" fill-opacity="{op:.2f}">{_cresce("width", 0, w, .5 + i * .08, .9)}</rect>'
                   f'<text x="{pw - 28}" y="{y + 11}" class="m" font-size="12.5" fill="{C["sec"]}" text-anchor="end">{100 * v / soma:.1f}%</text>')
    partes.append(f'''<g class="sobe" style="animation-delay:.25s">
  <rect x=".5" y="{y0 + .5}" width="{pw - 1}" height="{ph - 1}" rx="20" fill="{C["cartao"]}" stroke="{C["borda"]}"/>
  <text x="28" y="{y0 + 44}" class="g" font-size="19" font-weight="500" fill="{C["texto"]}">Linguagens mais usadas</text>
  {ponto_azul(31.5, y0 + 61, 3)}
  <text x="40" y="{y0 + 65}" class="g" font-size="10.5" font-weight="600" fill="{C["azul"]}" letter-spacing="1">INCLUI REPOSITÓRIOS PRIVADOS</text>
  {"".join(lin)}
</g>''')

    # 3) atividade do ano, mês a mês (barras azuis, como a onda da abertura)
    x0 = pw + 30
    nomes = ["J", "F", "M", "A", "M", "J", "J", "A", "S", "O", "N", "D"]
    mx = max(meses) or 1
    base, alt_max, bw, passo = y0 + ph - 46, 186, 20, 35
    bar = []
    for i, n in enumerate(meses):
        h = max(2.0, alt_max * n / mx)
        bx = x0 + 34 + i * passo
        bar.append(f'<rect x="{bx}" y="{base - alt_max}" width="{bw}" height="{alt_max}" rx="5" fill="{C["cartao2"]}"/>'
                   f'<rect x="{bx}" y="{base - h:.1f}" width="{bw}" height="{h:.1f}" rx="5" fill="{C["azul"] if n == mx else C["azul2"]}" fill-opacity="{1 if n == mx else .75}">'
                   f'{_cresce("height", 0, h, .6 + i * .05, .8)}{_cresce("y", base, base - h, .6 + i * .05, .8)}</rect>'
                   f'<text x="{bx + bw / 2}" y="{base + 22}" class="m" font-size="11.5" fill="{C["apagado"]}" text-anchor="middle">{nomes[i]}</text>')
        if n == mx:
            bar.append(f'<text x="{bx + bw / 2}" y="{base - h - 10:.1f}" class="m" font-size="12" fill="{C["texto"]}" text-anchor="middle">{n}</text>')
    partes.append(f'''<g class="sobe" style="animation-delay:.4s">
  <rect x="{x0 + .5}" y="{y0 + .5}" width="{pw - 1}" height="{ph - 1}" rx="20" fill="{C["cartao"]}" stroke="{C["borda"]}"/>
  <text x="{x0 + 28}" y="{y0 + 44}" class="g" font-size="19" font-weight="500" fill="{C["texto"]}">Atividade em {ano}</text>
  {ponto_azul(x0 + 31.5, y0 + 61, 3)}
  <text x="{x0 + 40}" y="{y0 + 65}" class="g" font-size="10.5" font-weight="600" fill="{C["azul"]}" letter-spacing="1">CONTRIBUIÇÕES POR MÊS</text>
  {"".join(bar)}
</g>''')
    return svg(W, y0 + ph + 1, "\n".join(partes))

def main():
    usuario, saida = sys.argv[1], sys.argv[2]
    orgs = [o for o in (sys.argv[3] if len(sys.argv) > 3 else "").split(",") if o]
    os.makedirs(saida, exist_ok=True)
    repos = repositorios(usuario, orgs)
    langs = linguagens(repos)
    c = contribuicoes(usuario)
    dados = {"repos": len(repos), "privados": sum(1 for r in repos if r["private"]), "ano": c["ano"],
             "n_langs": len(langs), "desde": c["desde"]}
    with open(os.path.join(saida, "painel.svg"), "w") as f:
        f.write(svg_painel(dados, langs, c["meses"]))
    soma = sum(langs.values()) or 1
    print(json.dumps({**dados, "meses": c["meses"], "linguagens": {k: f"{100 * v / soma:.1f}%" for k, v in list(langs.items())[:8]}},
                     ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
