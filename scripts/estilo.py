"""Estilo comum das peças do perfil (inspirado no perssua.com): fundo preto, cartões quase pretos com borda sutil,
Space Grotesk, azul #007aff só nos detalhes e botões brancos em pílula. Usado por arte.py e cartoes.py."""
import base64
import os
from xml.sax.saxutils import escape

AQUI = os.path.dirname(os.path.abspath(__file__))

C = {
    "fundo": "#000000", "cartao": "#0a0b0d", "cartao2": "#111418", "borda": "#1f2329", "borda2": "#2a2f37",
    "texto": "#ffffff", "texto2": "#d4d7dc", "sec": "#8a919c", "apagado": "#5b6370",
    "azul": "#007aff", "azul2": "#1863dc", "azul_fundo": "#06111f", "azul_borda": "#12305a",
}


def _fonte(arquivo, familia, peso):
    caminho = os.path.join(AQUI, "fontes", arquivo)
    if not os.path.exists(caminho):
        return ""
    b64 = base64.b64encode(open(caminho, "rb").read()).decode()
    return (f"@font-face{{font-family:'{familia}';font-weight:{peso};"
            f"src:url(data:font/woff2;base64,{b64}) format('woff2')}}")


def css(pesos=None, mono=True):
    """CSS com as fontes embutidas. A Space Grotesk é variável: um arquivo cobre os pesos de 300 a 700."""
    partes = [_fonte("SpaceGrotesk.woff2", "SG", "300 700")]
    if mono:
        partes.append(_fonte("SpaceMono-400.woff2", "SM", 400))
    partes.append("""
.g{font-family:'SG','Space Grotesk','Segoe UI',Ubuntu,Arial,sans-serif}
.m{font-family:'SM','Space Mono','JetBrains Mono',Consolas,monospace}
.sobe{animation:sobe .8s cubic-bezier(.2,.8,.2,1) both}
@keyframes sobe{from{opacity:0;transform:translateY(16px)}to{opacity:1;transform:none}}
""")
    return "".join(partes)


def svg(larg, alt, corpo, defs="", pesos=None, mono=True):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{larg}" height="{alt}" viewBox="0 0 {larg} {alt}">\n'
            f'<defs>{defs}<style>{css(pesos, mono)}</style></defs>\n{corpo}\n</svg>\n')


def largura(texto, px, fator=0.58):
    """Largura aproximada do texto em Space Grotesk (para pílulas e botões)."""
    return len(texto) * px * fator


def pilula_rotulo(cx, y, texto):
    """Etiqueta pequena de seção (como o "CASOS DE USO" do perssua), centrada em cx."""
    w = largura(texto, 11, .68) + 28
    return (f'<rect x="{cx - w / 2:.1f}" y="{y}" width="{w:.1f}" height="26" rx="13" fill="{C["cartao2"]}" stroke="{C["borda2"]}"/>'
            f'<text x="{cx}" y="{y + 17.5}" class="g" font-size="11" font-weight="500" fill="{C["texto2"]}" '
            f'text-anchor="middle" letter-spacing="1">{escape(texto)}</text>')


def ponto_azul(x, y, r=3.5, pulsa=False):
    anim = ('<animate attributeName="opacity" values="1;.3;1" dur="2s" repeatCount="indefinite"/>' if pulsa else "")
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{C["azul"]}">{anim}</circle>'
