#!/usr/bin/env python3
"""Gera output/perfil.svg: a página inteira do perfil num cartão só (abertura, tecnologias, projetos, números,
sequência e a cobrinha). Roda todo dia na Action, porque os números mudam.

Uso:  GH_TOKEN=<token> python3 scripts/perfil.py <usuário> <pasta de saída> [org1,org2]
A cobrinha entra se <pasta de saída>/cobrinha-escura.svg já existir (a Action gera antes)."""
import base64
import json
import math
import os
import re
import sys
from datetime import date
from xml.sax.saxutils import escape

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from estilo import C, svg, largura, ponto_azul  # noqa: E402
from arte import FRASES, PILULAS, GRUPOS, PROJETOS, SIMBOLOS, CADEADO, icone  # noqa: E402
import cartoes  # noqa: E402

W, P = 1000, 48          # largura do cartão e margem interna
MESES = ["J", "F", "M", "A", "M", "J", "J", "A", "S", "O", "N", "D"]


def _num(n):
    return f"{n:,}".replace(",", ".")


def bloco(y, conteudo, atraso):
    """Posiciona um trecho em y. O translate fica num <g> de fora porque a animação .sobe mexe no transform."""
    return f'<g transform="translate(0,{y})"><g class="sobe" style="animation-delay:{atraso:.2f}s">{conteudo}</g></g>'


# ------------------------------------------------------------------ abertura (sem moldura: o cartão é a moldura)
def abertura():
    cx, p = W / 2, []
    p.append(f'''<g transform="translate({P - 12},26)"><path d="M0 0h16v4H4v5h10v4H4v9H0z" fill="{C["texto"]}"/></g>
<text x="{P + 12}" y="44" class="g" font-size="17" font-weight="600" fill="{C["texto"]}">fertunani</text>
<rect x="{W - P - 150}" y="22" width="162" height="32" rx="16" fill="{C["cartao2"]}" stroke="{C["borda2"]}"/>
{ponto_azul(W - P - 130, 38, 3.5, pulsa=True)}
<text x="{W - P - 118}" y="43" class="g" font-size="13" font-weight="500" fill="{C["texto2"]}">construindo agora</text>
<line x1="0" y1="76" x2="{W}" y2="76" stroke="{C["borda"]}"/>''')
    nome_w, pil_w = largura("Fertunani", 60, .56), largura("constrói", 44, .54) + 70
    x_nome = cx - (nome_w + 16 + pil_w) / 2
    codigo = (f'<path d="M-1 -8l-7 8 7 8M14 -8l7 8-7 8M9 -11l-5 22" fill="none" stroke="{C["texto"]}" '
              f'stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>')
    p.append(f'''<text x="{x_nome:.1f}" y="190" class="g" font-size="60" font-weight="400" fill="{C["texto"]}" letter-spacing="-1.5">Fertunani</text>
<rect x="{x_nome + nome_w + 16:.1f}" y="140" width="{pil_w:.1f}" height="64" rx="32" fill="{C["cartao2"]}" stroke="{C["borda2"]}"/>
<g transform="translate({x_nome + nome_w + 40:.1f},172)">{codigo}</g>
<text x="{x_nome + nome_w + 74:.1f}" y="187" class="g" font-size="44" font-weight="400" fill="{C["texto"]}" letter-spacing="-1">constrói</text>''')
    ciclo, n = 3.0, len(FRASES)
    for i, f in enumerate(FRASES):
        w = largura(f, 60, .56)
        a, b = i / n, (i + 1) / n
        vals = "0;0;1;1;0;0" if i else "1;1;0;0;1;1"
        kt = (f"0;{a:.4f};{a + .02:.4f};{b - .02:.4f};{b:.4f};1" if i else
              f"0;{b - .02:.4f};{b:.4f};{1 - .02:.4f};{1 - .0001:.4f};1")
        p.append(f'''<g opacity="{1 if i == 0 else 0}"><animate attributeName="opacity" values="{vals}" keyTimes="{kt}" dur="{ciclo * n}s" repeatCount="indefinite"/>
<text x="{cx}" y="262" class="g" font-size="60" font-weight="400" fill="{C["azul"]}" text-anchor="middle" letter-spacing="-1.5">{escape(f)}</text>
<rect x="{cx + w / 2 + 8:.1f}" y="214" width="3" height="58" fill="{C["azul"]}"><animate attributeName="opacity" values="1;0;1" dur="1s" repeatCount="indefinite"/></rect></g>''')
    p.append(f'''<text x="{cx}" y="318" class="g" font-size="17" fill="{C["sec"]}" text-anchor="middle">Desenvolvedor de software. Construo sistemas web, APIs e servidores de jogo,</text>
<text x="{cx}" y="343" class="g" font-size="17" fill="{C["sec"]}" text-anchor="middle">e ferramentas de IA que rodam no meu próprio hardware.</text>''')
    ws = [largura(t, 14.5, .56) + 64 for t, _ in PILULAS]
    x = cx - (sum(ws) + 14 * (len(ws) - 1)) / 2
    for (t, slug), w in zip(PILULAS, ws):
        p.append(f'''<rect x="{x:.1f}" y="374" width="{w:.1f}" height="46" rx="23" fill="{C["texto"]}"/>
{icone(slug, x + 20, 388, 18, "#000000")}
<text x="{x + 46:.1f}" y="402" class="g" font-size="14.5" font-weight="500" fill="#000000">{escape(t)}</text>''')
        x += w + 14
    return "\n".join(p), 470


# ------------------------------------------------------------------ cabeçalho de seção (dentro do cartão)
def cabecalho(numero, rotulo, frase):
    return (f'<line x1="0" y1="0" x2="{W}" y2="0" stroke="{C["borda"]}"/>'
            f'<text x="{P}" y="58" class="m" font-size="12" fill="{C["apagado"]}">{numero}</text>'
            f'{ponto_azul(P + 30, 54, 3)}'
            f'<text x="{P + 40}" y="58" class="g" font-size="11.5" font-weight="600" fill="{C["azul"]}" letter-spacing="1.2">{escape(rotulo)}</text>'
            f'<text x="{P}" y="104" class="g" font-size="36" font-weight="400" fill="{C["texto"]}" letter-spacing="-.8">{escape(frase)}</text>'), 136


# ------------------------------------------------------------------ tecnologias
def tecnologias():
    p, linha = [], 90
    for i, (rot, itens) in enumerate(GRUPOS):
        y = i * linha
        p.append(f'<text x="{P}" y="{y + 10}" class="g" font-size="11" font-weight="600" fill="{C["sec"]}" letter-spacing="1.2">{escape(rot)}</text>')
        x = P
        for nome, slug in itens:
            w = largura(nome, 13.5, .55) + 52
            p.append(f'''<rect x="{x:.1f}" y="{y + 24}" width="{w:.1f}" height="40" rx="20" fill="{C["cartao2"]}" stroke="{C["borda2"]}"/>
{icone(slug, x + 16, y + 35, 18, C["texto"])}
<text x="{x + 42:.1f}" y="{y + 49}" class="g" font-size="13.5" font-weight="500" fill="{C["texto2"]}">{escape(nome)}</text>''')
            x += w + 10
    return "\n".join(p), linha * len(GRUPOS) + 10


# ------------------------------------------------------------------ projetos (2×2 dentro do cartão)
def cartao_projeto(pj, x0, y0, cw, ch):
    p = [f'<rect x="{x0 + .5}" y="{y0 + .5}" width="{cw - 1}" height="{ch - 1}" rx="18" fill="{C["cartao"]}" stroke="{C["borda"]}"/>',
         f'<g transform="translate({x0 + 24},{y0 + 24})"><rect width="44" height="44" rx="12" fill="{C["cartao2"]}" stroke="{C["borda2"]}"/>{SIMBOLOS[pj["simbolo"]].format(c=C["texto"])}</g>',
         f'<text x="{x0 + 84}" y="{y0 + 44}" class="g" font-size="21" font-weight="500" fill="{C["texto"]}" letter-spacing="-.3">{escape(pj["titulo"])}</text>',
         ponto_azul(x0 + 87.5, y0 + 60, 3),
         f'<text x="{x0 + 96}" y="{y0 + 64}" class="g" font-size="10.5" font-weight="600" fill="{C["azul"]}" letter-spacing="1">{escape(pj["tag"])}</text>',
         f'<text x="{x0 + 24}" y="{y0 + 104}" class="g" font-size="14" fill="{C["sec"]}">{escape(pj["desc"][0])}</text>',
         f'<text x="{x0 + 24}" y="{y0 + 125}" class="g" font-size="14" fill="{C["sec"]}">{escape(pj["desc"][1])}</text>',
         f'<rect x="{x0 + 24}" y="{y0 + 144}" width="{cw - 48}" height="60" rx="12" fill="{C["azul_fundo"]}" stroke="{C["azul_borda"]}"/>',
         ponto_azul(x0 + 40, y0 + 162, 2.8),
         f'<text x="{x0 + 49}" y="{y0 + 166}" class="g" font-size="10" font-weight="700" fill="{C["azul"]}" letter-spacing="1">STACK</text>',
         f'<text x="{x0 + 36}" y="{y0 + 191}" class="g" font-size="14.5" font-weight="500" fill="{C["texto"]}">{escape(pj["stack"])}</text>',
         f'<line x1="{x0 + 24}" y1="{y0 + 222}" x2="{x0 + cw - 24}" y2="{y0 + 222}" stroke="{C["borda"]}"/>']
    if pj["botao"]:
        bw = largura(pj["botao"], 13, .56) + 54
        bx = x0 + cw - 24 - bw
        p.append(f'<rect x="{bx:.1f}" y="{y0 + 236}" width="{bw:.1f}" height="34" rx="17" fill="{C["texto"]}"/>'
                 f'<text x="{bx + 18:.1f}" y="{y0 + 258}" class="g" font-size="13" font-weight="600" fill="#000000">{escape(pj["botao"])}</text>'
                 f'<path d="M{bx + bw - 30:.1f} {y0 + 253}h11M{bx + bw - 24:.1f} {y0 + 247.5}l5.5 5.5-5.5 5.5" fill="none" stroke="#000000" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>')
        p.append(ponto_azul(x0 + 28, y0 + 253, 3.5, pulsa=True) +
                 f'<text x="{x0 + 40}" y="{y0 + 257.5}" class="g" font-size="12.5" font-weight="500" fill="{C["sec"]}">{escape(pj["status"])}</text>')
    else:
        p.append(f'<g transform="translate({x0 + 24},{y0 + 245})">{CADEADO.format(cor=C["apagado"])}</g>'
                 f'<text x="{x0 + 42}" y="{y0 + 257.5}" class="g" font-size="12.5" font-weight="500" fill="{C["apagado"]}">{escape(pj["status"])}</text>')
    return "\n".join(p)


def projetos():
    gap, ch = 24, 288
    cw = (W - 2 * P - gap) / 2
    p = [cartao_projeto(pj, P + (i % 2) * (cw + gap), (i // 2) * (ch + gap), cw, ch) for i, pj in enumerate(PROJETOS)]
    return "\n".join(p), 2 * ch + gap + 10


# ------------------------------------------------------------------ números
def numeros(dados, langs, meses):
    p, iw = [], W - 2 * P
    tiles = [("Repositórios", _num(dados["repos"])), ("Privados", _num(dados["privados"])),
             (f"Contribuições em {date.today().year}", _num(dados["ano"])), ("Linguagens", _num(dados["n_langs"])),
             ("Sequência atual", f'{dados["seq_atual"]} d'), ("Maior sequência", f'{dados["seq_maior"]} d')]
    tw = iw / len(tiles)
    p.append(f'<rect x="{P + .5}" y=".5" width="{iw - 1}" height="119" rx="18" fill="{C["cartao"]}" stroke="{C["borda"]}"/>')
    for i, (rot, val) in enumerate(tiles):
        x = P + i * tw
        if i:
            p.append(f'<line x1="{x:.1f}" y1="26" x2="{x:.1f}" y2="94" stroke="{C["borda"]}"/>')
        p.append(f'<text x="{x + tw / 2:.1f}" y="64" class="g" font-size="34" font-weight="300" fill="{C["texto"]}" text-anchor="middle" letter-spacing="-.8">{escape(val)}</text>'
                 f'<text x="{x + tw / 2:.1f}" y="91" class="g" font-size="12" font-weight="500" fill="{C["sec"]}" text-anchor="middle">{escape(rot)}</text>')
    # linguagens
    y0, gap = 144, 24
    pw, ph = (iw - gap) / 2, 330
    soma = sum(langs.values()) or 1
    top = [(k, v) for k, v in list(langs.items())[:7] if v / soma >= 0.005]
    resto = soma - sum(v for _, v in top)
    if resto > 0:
        top.append(("Outras", resto))
    maior = max(v for _, v in top) if top else 1
    p.append(f'<rect x="{P + .5}" y="{y0 + .5}" width="{pw - 1:.1f}" height="{ph - 1}" rx="18" fill="{C["cartao"]}" stroke="{C["borda"]}"/>'
             f'<text x="{P + 24}" y="{y0 + 42}" class="g" font-size="18" font-weight="500" fill="{C["texto"]}">Linguagens mais usadas</text>'
             f'{ponto_azul(P + 27.5, y0 + 59, 3)}'
             f'<text x="{P + 36}" y="{y0 + 63}" class="g" font-size="10.5" font-weight="600" fill="{C["azul"]}" letter-spacing="1">INCLUI REPOSITÓRIOS PRIVADOS</text>')
    for i, (nome, v) in enumerate(top):
        y = y0 + 84 + i * 29
        w = 200 * v / maior
        p.append(f'<text x="{P + 24}" y="{y + 11}" class="g" font-size="13.5" font-weight="500" fill="{C["texto2"]}">{escape(nome)}</text>'
                 f'<rect x="{P + 128}" y="{y}" width="200" height="12" rx="6" fill="{C["cartao2"]}"/>'
                 f'<rect x="{P + 128}" y="{y}" width="{w:.1f}" height="12" rx="6" fill="{C["azul"]}" fill-opacity="{max(.25, 1 - i * .12):.2f}">{cartoes._cresce("width", 0, w, .8 + i * .08, .9)}</rect>'
                 f'<text x="{P + pw - 24:.1f}" y="{y + 11}" class="m" font-size="12" fill="{C["sec"]}" text-anchor="end">{100 * v / soma:.1f}%</text>')
    # atividade mês a mês
    x0 = P + pw + gap
    mx = max(meses) or 1
    base, alt_max, bw, passo = y0 + ph - 46, 180, 18, (pw - 56) / 12
    p.append(f'<rect x="{x0 + .5:.1f}" y="{y0 + .5}" width="{pw - 1:.1f}" height="{ph - 1}" rx="18" fill="{C["cartao"]}" stroke="{C["borda"]}"/>'
             f'<text x="{x0 + 24:.1f}" y="{y0 + 42}" class="g" font-size="18" font-weight="500" fill="{C["texto"]}">Atividade em {date.today().year}</text>'
             f'{ponto_azul(x0 + 27.5, y0 + 59, 3)}'
             f'<text x="{x0 + 36:.1f}" y="{y0 + 63}" class="g" font-size="10.5" font-weight="600" fill="{C["azul"]}" letter-spacing="1">CONTRIBUIÇÕES POR MÊS</text>')
    for i, n in enumerate(meses):
        h = max(2.0, alt_max * n / mx)
        bx = x0 + 28 + i * passo + (passo - bw) / 2
        destaque = n == mx
        p.append(f'<rect x="{bx:.1f}" y="{base - alt_max}" width="{bw}" height="{alt_max}" rx="5" fill="{C["cartao2"]}"/>'
                 f'<rect x="{bx:.1f}" y="{base - h:.1f}" width="{bw}" height="{h:.1f}" rx="5" fill="{C["azul"] if destaque else C["azul2"]}" fill-opacity="{1 if destaque else .75}">'
                 f'{cartoes._cresce("height", 0, h, .9 + i * .05, .8)}{cartoes._cresce("y", base, base - h, .9 + i * .05, .8)}</rect>'
                 f'<text x="{bx + bw / 2:.1f}" y="{base + 22}" class="m" font-size="11" fill="{C["apagado"]}" text-anchor="middle">{MESES[i]}</text>')
        if destaque:
            p.append(f'<text x="{bx + bw / 2:.1f}" y="{base - h - 10:.1f}" class="m" font-size="12" fill="{C["texto"]}" text-anchor="middle">{n}</text>')
    return "\n".join(p), y0 + ph + 10


# ------------------------------------------------------------------ cobrinha (o SVG do Platane/snk embutido)
def cobrinha(pasta):
    arq = os.path.join(pasta, "cobrinha-escura.svg")
    if not os.path.exists(arq):
        return "", 0
    txt = open(arq).read()
    vb = re.search(r'viewBox="([-\d.]+) ([-\d.]+) ([\d.]+) ([\d.]+)"', txt)
    vw, vh = (float(vb.group(3)), float(vb.group(4))) if vb else (880.0, 192.0)
    iw = W - 2 * P
    ih = iw * vh / vw
    b64 = base64.b64encode(txt.encode()).decode()
    return (f'<rect x="{P + .5}" y=".5" width="{iw - 1}" height="{ih + 47:.1f}" rx="18" fill="{C["cartao"]}" stroke="{C["borda"]}"/>'
            f'<image x="{P + 12}" y="12" width="{iw - 24}" height="{ih:.1f}" href="data:image/svg+xml;base64,{b64}"/>'
            f'{ponto_azul(P + 27.5, ih + 26, 3)}'
            f'<text x="{P + 36}" y="{ih + 30:.1f}" class="g" font-size="10.5" font-weight="600" fill="{C["azul"]}" letter-spacing="1">CONTRIBUIÇÕES DOS ÚLTIMOS 12 MESES</text>'), ih + 58


# ------------------------------------------------------------------ rodapé
def rodape():
    t = "números atualizados todo dia"
    return (f'<line x1="0" y1="0" x2="{W}" y2="0" stroke="{C["borda"]}"/>'
            f'<g transform="translate({P},28)"><path d="M0 0h11v3H3v3.5h7v3H3V16H0z" fill="{C["sec"]}"/></g>'
            f'<text x="{P + 18}" y="42" class="g" font-size="13" font-weight="600" fill="{C["sec"]}">fertunani</text>'
            f'{ponto_azul(W - P - largura(t, 12.5, .5) - 12, 37.5, 3, pulsa=True)}'
            f'<text x="{W - P}" y="42" class="g" font-size="12.5" fill="{C["apagado"]}" text-anchor="end">{t}</text>'), 70


def montar(dados, langs, meses, pasta):
    partes, y, atraso = [], 0, .05
    def poe(conteudo_alt, espaco_depois=0):
        nonlocal y, atraso
        conteudo, alt = conteudo_alt
        if alt:
            partes.append(bloco(y, conteudo, atraso))
            y += alt + espaco_depois
            atraso += .12
    poe(abertura())
    poe(cabecalho("01", "TECNOLOGIAS", "Com o que eu construo"))
    poe(tecnologias(), 30)
    poe(cabecalho("02", "PROJETOS", "O que estou construindo"))
    poe(projetos(), 30)
    poe(cabecalho("03", "EM NÚMEROS", "Um ano de código"))
    poe(numeros(dados, langs, meses), 14)
    poe(cobrinha(pasta), 30)
    poe(rodape())
    H = y
    moldura = f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="24" fill="{C["fundo"]}" stroke="{C["borda"]}"/>'
    return svg(W, H, moldura + "\n" + "\n".join(partes))


def main():
    usuario, saida = sys.argv[1], sys.argv[2]
    orgs = [o for o in (sys.argv[3] if len(sys.argv) > 3 else "").split(",") if o]
    os.makedirs(saida, exist_ok=True)
    repos = cartoes.repositorios(usuario, orgs)
    langs = cartoes.linguagens(repos)
    c = cartoes.contribuicoes(usuario)
    dados = {"repos": len(repos), "privados": sum(1 for r in repos if r["private"]), "ano": c["ano"],
             "n_langs": len(langs), "seq_atual": c["seq_atual"], "seq_maior": c["seq_maior"]}
    with open(os.path.join(saida, "perfil.svg"), "w") as f:
        f.write(montar(dados, langs, c["meses"], saida))
    print(json.dumps({**dados, "meses": c["meses"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
