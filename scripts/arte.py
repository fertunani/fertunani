#!/usr/bin/env python3
"""Desenha as peças fixas do perfil em assets/: abertura, títulos das seções, cartão de tecnologias, um cartão por
projeto e o rodapé. Estilo em estilo.py. Rodar de novo depois de mudar os textos aqui:
    python3 scripts/arte.py
Os ícones vêm de scripts/icones/*.svg (Simple Icons, CC0)."""
import os
import re
from xml.sax.saxutils import escape

from estilo import C, svg, largura, pilula_rotulo, ponto_azul

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ICONES = os.path.join(RAIZ, "scripts", "icones")
SAIDA = os.path.join(RAIZ, "assets")

# AWS e Heroku saíram do Simple Icons: desenhos próprios no mesmo traço (24×24)
EXTRA = {
    "aws": '<g fill="none" stroke="{cor}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
           '<path d="M2 8l1.6 5 1.6-4 1.6 4L8.4 8"/><path d="M10 8l1.3 5 1.4-4 1.4 4L15.4 8"/>'
           '<path d="M21.5 8.6c-.6-.5-1.4-.7-2.2-.6-1 .2-1.4 1.6-.4 2.1l1.4.6c1 .5.6 2-.5 2.2-.9.1-1.7-.1-2.3-.6"/>'
           '<path d="M2.5 17c5.5 3.4 13.5 3.4 19 0"/><path d="M18.5 16.2l3 .8-.6 3"/></g>',
    "heroku": '<path fill="{cor}" fill-rule="evenodd" d="M4 1h16a3 3 0 0 1 3 3v16a3 3 0 0 1-3 3H4a3 3 0 0 1-3-3V4a3 3 0 0 1 3-3zm3 3v16h2.6v-7.6c1-.5 2.6-1.1 3.8-1.1.8 0 1.1.4 1.1 1.2V20h2.6v-7.8c0-2.3-1.3-3.6-3.5-3.6-1.4 0-2.9.4-4 .9V4zm9.4 0c-.2 1.3-.9 2.6-1.9 3.6h2.7c.9-1 1.5-2.2 1.8-3.6z"/>',
}


def icone(slug, x, y, tam, cor):
    if slug in EXTRA:
        corpo = EXTRA[slug].format(cor=cor)
    else:
        txt = open(os.path.join(ICONES, slug + ".svg")).read()
        corpo = "".join(f'<path fill="{cor}" d="{d}"/>' for d in re.findall(r' d="([^"]+)"', txt))
    return f'<g transform="translate({x:.1f},{y:.1f}) scale({tam / 24:.4f})">{corpo}</g>'


def gravar(nome, conteudo):
    with open(os.path.join(SAIDA, nome), "w") as f:
        f.write(conteudo)


# ------------------------------------------------------------------ abertura
FRASES = ["sistemas web", "APIs em Rust", "servidores de jogo", "IA na própria GPU"]
PILULAS = [("Ruby on Rails", "rubyonrails"), ("Rust", "rust"), ("AWS", "aws"), ("Godot", "godotengine")]


def abertura():
    W, H = 1000, 466
    cx = W / 2
    p = []
    # moldura e barra de cima (como o menu do perssua)
    p.append(f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="22" fill="{C["fundo"]}" stroke="{C["borda"]}"/>')
    p.append(f'''<g class="sobe">
  <g transform="translate(36,26)"><path d="M0 0h16v4H4v5h10v4H4v9H0z" fill="{C["texto"]}"/></g>
  <text x="60" y="44" class="g" font-size="17" font-weight="600" fill="{C["texto"]}">fertunani</text>
  <rect x="{W - 198}" y="22" width="162" height="32" rx="16" fill="{C["cartao2"]}" stroke="{C["borda2"]}"/>
  {ponto_azul(W - 178, 38, 3.5, pulsa=True)}
  <text x="{W - 166}" y="43" class="g" font-size="13" font-weight="500" fill="{C["texto2"]}">construindo agora</text>
  <line x1="0" y1="76" x2="{W}" y2="76" stroke="{C["borda"]}"/>
</g>''')
    # título: "Fertunani [▮▮ constrói]" e, embaixo, a frase azul que troca
    nome_w, pil_w = largura("Fertunani", 60, .56), largura("constrói", 44, .54) + 70
    x_nome = cx - (nome_w + 16 + pil_w) / 2
    barras = (f'<path d="M-1 -8l-7 8 7 8M14 -8l7 8-7 8M9 -11l-5 22" fill="none" stroke="{C["texto"]}" '
              f'stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>')
    p.append(f'''<g class="sobe" style="animation-delay:.15s">
  <text x="{x_nome:.1f}" y="190" class="g" font-size="60" font-weight="400" fill="{C["texto"]}" letter-spacing="-1.5">Fertunani</text>
  <rect x="{x_nome + nome_w + 16:.1f}" y="140" width="{pil_w}" height="64" rx="32" fill="{C["cartao2"]}" stroke="{C["borda2"]}"/>
  <g transform="translate({x_nome + nome_w + 40:.1f},172)">{barras}</g>
  <text x="{x_nome + nome_w + 74:.1f}" y="187" class="g" font-size="44" font-weight="400" fill="{C["texto"]}" letter-spacing="-1">constrói</text>
</g>''')
    ciclo, n = 3.0, len(FRASES)
    frases = []
    for i, f in enumerate(FRASES):
        w = largura(f, 60, .56)
        # cada frase aparece na sua fatia do ciclo; a primeira fica visível se a animação não rodar
        a, b = i / n, (i + 1) / n
        vals = "0;0;1;1;0;0" if i else "1;1;0;0;1;1"
        kt = (f"0;{a:.4f};{a + .02:.4f};{b - .02:.4f};{b:.4f};1" if i else
              f"0;{b - .02:.4f};{b:.4f};{1 - .02:.4f};{1 - .0001:.4f};1")
        op = "1" if i == 0 else "0"
        frases.append(f'''<g opacity="{op}"><animate attributeName="opacity" values="{vals}" keyTimes="{kt}" dur="{ciclo * n}s" repeatCount="indefinite"/>
  <text x="{cx}" y="262" class="g" font-size="60" font-weight="400" fill="{C["azul"]}" text-anchor="middle" letter-spacing="-1.5">{escape(f)}</text>
  <rect x="{cx + w / 2 + 8:.1f}" y="214" width="3" height="58" fill="{C["azul"]}"><animate attributeName="opacity" values="1;0;1" dur="1s" repeatCount="indefinite"/></rect>
</g>''')
    p.append(f'<g class="sobe" style="animation-delay:.3s">{"".join(frases)}</g>')
    p.append(f'''<g class="sobe" style="animation-delay:.45s">
  <text x="{cx}" y="318" class="g" font-size="17" fill="{C["sec"]}" text-anchor="middle">Desenvolvedor de software. Construo sistemas web, APIs e servidores de jogo,</text>
  <text x="{cx}" y="343" class="g" font-size="17" fill="{C["sec"]}" text-anchor="middle">e ferramentas de IA que rodam no meu próprio hardware.</text>
</g>''')
    # pílulas brancas (como os botões de download do perssua)
    ws = [largura(t, 14.5, .56) + 64 for t, _ in PILULAS]
    x = cx - (sum(ws) + 14 * (len(ws) - 1)) / 2
    pil = []
    for (t, slug), w in zip(PILULAS, ws):
        pil.append(f'''<rect x="{x:.1f}" y="374" width="{w:.1f}" height="46" rx="23" fill="{C["texto"]}"/>
  {icone(slug, x + 20, 388, 18, "#000000")}
  <text x="{x + 46:.1f}" y="402" class="g" font-size="14.5" font-weight="500" fill="#000000">{escape(t)}</text>''')
        x += w + 14
    p.append(f'<g class="sobe" style="animation-delay:.6s">{"".join(pil)}</g>')
    gravar("abertura.svg", svg(W, H, "\n".join(p)))


# ------------------------------------------------------------------ títulos das seções
def titulo(nome, rotulo, frase):
    W = 1000
    corpo = f'''<g class="sobe">
  {pilula_rotulo(W / 2, 14, rotulo)}
  <text x="{W / 2}" y="98" class="g" font-size="44" font-weight="400" fill="{C["texto"]}" text-anchor="middle" letter-spacing="-1">{escape(frase)}</text>
</g>'''
    gravar(f"titulo-{nome}.svg", svg(W, 124, corpo, mono=False))


# ------------------------------------------------------------------ tecnologias (um cartão, 4 grupos de pílulas)
GRUPOS = [
    ("LINGUAGENS", [("Ruby", "ruby"), ("Rust", "rust"), ("TypeScript", "typescript"), ("JavaScript", "javascript"),
                    ("Lua", "lua"), ("Python", "python"), ("C++", "cplusplus"), ("Bash", "gnubash")]),
    ("WEB", [("Rails", "rubyonrails"), ("React", "react"), ("Next.js", "nextdotjs"), ("Node.js", "nodedotjs"),
             ("Vite", "vite"), ("Tailwind", "tailwindcss"), ("Three.js", "threedotjs"), ("HTML", "html5")]),
    ("DADOS, NUVEM E INFRA", [("PostgreSQL", "postgresql"), ("MySQL", "mysql"), ("Redis", "redis"), ("AWS", "aws"),
                              ("Heroku", "heroku"), ("Docker", "docker"), ("Nginx", "nginx"),
                              ("GitHub Actions", "githubactions")]),
    ("IA, JOGOS E SEGURANÇA", [("PyTorch", "pytorch"), ("Godot", "godotengine"), ("Unity", "unity"),
                               ("Blender", "blender"), ("Linux", "linux"), ("Arch", "archlinux"),
                               ("Kali", "kalilinux"), ("Git", "git")]),
]


def tecnologias():
    W, pad, linha = 1000, 36, 92
    H = pad * 2 + linha * len(GRUPOS) - 20
    p = [f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="20" fill="{C["cartao"]}" stroke="{C["borda"]}"/>']
    for i, (rot, itens) in enumerate(GRUPOS):
        y = pad + i * linha
        g = [ponto_azul(pad + 4, y + 6),
             f'<text x="{pad + 16}" y="{y + 10}" class="g" font-size="11" font-weight="600" fill="{C["azul"]}" letter-spacing="1.2">{escape(rot)}</text>']
        x = pad
        for nome, slug in itens:
            w = largura(nome, 13.5, .55) + 52
            g.append(f'''<rect x="{x:.1f}" y="{y + 24}" width="{w:.1f}" height="40" rx="20" fill="{C["cartao2"]}" stroke="{C["borda2"]}"/>
  {icone(slug, x + 16, y + 35, 18, C["texto"])}
  <text x="{x + 42:.1f}" y="{y + 49}" class="g" font-size="13.5" font-weight="500" fill="{C["texto2"]}">{escape(nome)}</text>''')
            x += w + 10
        if i < len(GRUPOS) - 1:
            g.append(f'<line x1="{pad}" y1="{y + linha - 14}" x2="{W - pad}" y2="{y + linha - 14}" stroke="{C["borda"]}" stroke-dasharray="2 4"/>')
        p.append(f'<g class="sobe" style="animation-delay:{.1 + i * .1:.2f}s">{"".join(g)}</g>')
    gravar("tecnologias.svg", svg(W, H, "\n".join(p), mono=False))


# ------------------------------------------------------------------ projetos (um SVG por cartão, cada um com link)
SIMBOLOS = {
    "catalogo": '<path d="M12 15h20l-2.5 13H14.5zM14.5 31h15" fill="none" stroke="{c}" stroke-width="2.4" stroke-linejoin="round" stroke-linecap="round"/><circle cx="16" cy="35" r="2" fill="{c}"/><circle cx="28" cy="35" r="2" fill="{c}"/>',
    "mascara": '<path d="M11 19a11 11 0 0 1 22 0v5a11 11 0 0 1-22 0z" fill="none" stroke="{c}" stroke-width="2.4"/><circle cx="18" cy="21" r="2" fill="{c}"/><circle cx="26" cy="21" r="2" fill="{c}"/><path d="M17.5 28q4.5 3 9 0" fill="none" stroke="{c}" stroke-width="2.2" stroke-linecap="round"/>',
    "brilho": '<path d="M22 10l3 7.5 7.5 3-7.5 3-3 7.5-3-7.5-7.5-3 7.5-3z" fill="{c}"/><circle cx="33" cy="33" r="2.4" fill="{c}"/>',
    "chip": '<rect x="13" y="13" width="18" height="18" rx="2.5" fill="none" stroke="{c}" stroke-width="2.4"/><rect x="18.5" y="18.5" width="7" height="7" fill="{c}"/><path d="M18 9v4M22 9v4M26 9v4M18 31v4M22 31v4M26 31v4M9 18h4M9 22h4M9 26h4M31 18h4M31 22h4M31 26h4" stroke="{c}" stroke-width="2" stroke-linecap="round"/>',
}
CADEADO = '<g fill="none" stroke="{cor}" stroke-width="1.6" stroke-linecap="round"><rect x="0" y="5" width="11" height="8" rx="2"/><path d="M2.8 5V3.4a2.7 2.7 0 0 1 5.4 0V5"/></g>'

PROJETOS = [
    {"arq": "projeto-catalogoja", "simbolo": "catalogo", "titulo": "CatalogoJá", "tag": "SAAS · CATÁLOGO ONLINE",
     "desc": ["Catálogo online para negócios, montado por", "blocos, com IA e integração MCP."],
     "stack": "Rails · PostgreSQL · Hotwire · Heroku", "status": "no ar", "botao": "catalogoja.com"},
    {"arq": "projeto-penumbra", "simbolo": "mascara", "titulo": "Penumbra RP", "tag": "GAME SERVER · FIVEM",
     "desc": ["Servidor de roleplay brasileiro no FiveM,", "com loja online e bot do Discord."],
     "stack": "Lua · Rust (Axum) · Docker · Discord", "status": "servidor privado", "botao": None},
    {"arq": "projeto-sakuga", "simbolo": "brilho", "titulo": "Sakuga Studio", "tag": "IA GENERATIVA · GPU LOCAL",
     "desc": ["Estúdio de criação com IA na própria GPU:", "anime em camadas, storyboard, vozes e 3D."],
     "stack": "TypeScript · Python", "status": "repositório privado", "botao": None},
    {"arq": "projeto-strata", "simbolo": "chip", "titulo": "Strata MI50", "tag": "GPU · KERNELS HIP",
     "desc": ["Patches para o Strata rodar na Radeon Instinct", "MI50 (gfx906): kernels HIP e rocBLAS ajustado."],
     "stack": "C++ · ROCm · HIP", "status": "fork privado · original aberto", "botao": "Niko1221/Strata"},
]


def projeto(p, i):
    W, H = 485, 300
    if p["botao"]:
        bw = largura(p["botao"], 13.5, .56) + 58
        bx = W - 28 - bw
        botao = (f'<rect x="{bx:.1f}" y="244" width="{bw:.1f}" height="36" rx="18" fill="{C["texto"]}"/>'
                 f'<text x="{bx + 20:.1f}" y="267" class="g" font-size="13.5" font-weight="600" fill="#000000">{escape(p["botao"])}</text>'
                 f'<path d="M{bx + bw - 30:.1f} 262h11M{bx + bw - 24:.1f} 256.5l5.5 5.5-5.5 5.5" fill="none" stroke="#000000" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>')
        status = (ponto_azul(32, 262, 3.5, pulsa=True) +
                  f'<text x="44" y="266.5" class="g" font-size="12.5" font-weight="500" fill="{C["sec"]}">{escape(p["status"])}</text>')
    else:
        botao = ""
        status = (f'<g transform="translate(28,254)">{CADEADO.format(cor=C["apagado"])}</g>'
                  f'<text x="46" y="266.5" class="g" font-size="12.5" font-weight="500" fill="{C["apagado"]}">{escape(p["status"])}</text>')
    corpo = f'''<g class="sobe" style="animation-delay:{.1 + i * .15:.2f}s">
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="20" fill="{C["cartao"]}" stroke="{C["borda"]}"/>
<g transform="translate(28,28)"><rect width="44" height="44" rx="12" fill="{C["cartao2"]}" stroke="{C["borda2"]}"/>{SIMBOLOS[p["simbolo"]].format(c=C["texto"])}</g>
<text x="88" y="48" class="g" font-size="21" font-weight="500" fill="{C["texto"]}" letter-spacing="-.3">{escape(p["titulo"])}</text>
{ponto_azul(91.5, 64, 3)}
<text x="100" y="68" class="g" font-size="10.5" font-weight="600" fill="{C["azul"]}" letter-spacing="1">{escape(p["tag"])}</text>
<text x="28" y="110" class="g" font-size="14.5" fill="{C["sec"]}">{escape(p["desc"][0])}</text>
<text x="28" y="132" class="g" font-size="14.5" fill="{C["sec"]}">{escape(p["desc"][1])}</text>
<rect x="28" y="152" width="{W - 56}" height="62" rx="12" fill="{C["azul_fundo"]}" stroke="{C["azul_borda"]}"/>
{ponto_azul(44, 171, 2.8)}
<text x="53" y="175" class="g" font-size="10" font-weight="700" fill="{C["azul"]}" letter-spacing="1">STACK</text>
<text x="40" y="200" class="g" font-size="15" font-weight="500" fill="{C["texto"]}">{escape(p["stack"])}</text>
<line x1="28" y1="230" x2="{W - 28}" y2="230" stroke="{C["borda"]}"/>
{status}
{botao}
</g>'''
    # 16 px vazios embaixo: no README os cartões ficam em linhas seguidas e, sem isso, encostam um no outro
    gravar(p["arq"] + ".svg", svg(W, H + 16, corpo, mono=False))


# ------------------------------------------------------------------ rodapé
def rodape():
    W = 1000
    corpo = f'''<g class="sobe">
  <line x1="0" y1="20" x2="{W}" y2="20" stroke="{C["borda"]}"/>
  <g transform="translate(0,40)"><path d="M0 0h11v3H3v3.5h7v3H3V16H0z" fill="{C["sec"]}"/></g>
  <text x="18" y="54" class="g" font-size="13" font-weight="600" fill="{C["sec"]}">fertunani</text>
  {ponto_azul(W - largura("números atualizados todo dia", 12.5, .5) - 12, 49.5, 3, pulsa=True)}
  <text x="{W}" y="54" class="g" font-size="12.5" fill="{C["apagado"]}" text-anchor="end">números atualizados todo dia</text>
</g>'''
    gravar("rodape.svg", svg(W, 70, corpo, mono=False))


# Biblioteca: textos, ícones e símbolos usados por perfil.py (que monta o cartão único).
