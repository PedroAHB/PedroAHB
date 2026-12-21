"""Gera assets/terminal.svg: janela de terminal no estilo do perfil para a secao whoami,
com os comandos sendo digitados e as respostas aparecendo (toca uma vez e para).
Gera tambem assets/terminal-mobile.svg, mais estreito e com as linhas quebradas, que o
README usa em telas de ate 600 px (no celular o texto do largo ficava com uns 6 px).

Edite SESSION para mudar o conteudo.  Uso:  python tools/build_terminal.py
"""
import sys
import textwrap
from html import escape
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from palette import ASSETS, P  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent

# (comando, [linhas de saida]). Linha que comeca com "dir:" sai em ambar (pastas).
SESSION = [
    ("whoami", ["Pedro Hackner · Information Systems student @ UFVJM (2021 - 2027) · Brazil"]),
    ("cat about.txt", [
        "Aspiring cybersecurity professional focused on cloud security and ethical",
        "hacking. Background in systems development, process automation (n8n)",
        "and IT support: hardware, operating systems and networks.",
    ]),
    ("ls ~/interests", ["dir:blue-team/   cloud-security/   ethical-hacking/   networks/"]),
    ("echo $LANG", ["pt_BR (native) · en_US (Cambridge FCE B2) · de_DE (basic)"]),
]

FS = 22             # tamanho da fonte
LH = 34             # altura da linha
PAD_X, TOP = 34, 82
CHAR_W = FS * 0.62  # estimativa de largura do caractere monoespacado
PROMPT_USER, PROMPT_PATH = "pedro@hackner", ":~$ "
TYPE_S = 0.055      # segundos por caractere digitado
FONT = "'JetBrains Mono','Fira Code','Cascadia Code',Consolas,'Courier New',monospace"


MOBILE_W = 600


def wrap_session(cols):
    """Quebra cada saida em linhas de ate cols caracteres (mantendo o "dir:" das pastas)."""
    out = []
    for cmd, outs in SESSION:
        is_dir = outs and outs[0].startswith("dir:")
        text = " ".join(o[4:] if is_dir else o for o in outs)
        lines = textwrap.wrap(" ".join(text.split()) if not is_dir else text, cols, break_on_hyphens=False)
        out.append((cmd, ["dir:" + line for line in lines] if is_dir else lines))
    return out


def build(w=1200, name="terminal.svg"):
    W = w
    session = SESSION if w >= 1200 else wrap_session(int((w - 2 * PAD_X) / CHAR_W))
    # Animacao em CSS (atrasos por elemento): funciona quando o SVG e exibido como <img>,
    # como no README do GitHub.
    lines = []
    t = 0.4
    y = TOP
    prompt_w = len(PROMPT_USER + PROMPT_PATH) * CHAR_W
    for cmd, outs in session + [("", [])]:
        # prompt
        lines.append(
            f'<text x="{PAD_X}" y="{y}" class="t show" style="animation-delay:{t:.2f}s">'
            f'<tspan fill="{P["accent"]}" font-weight="700">{PROMPT_USER}</tspan><tspan fill="{P["accent2"]}">{PROMPT_PATH}</tspan></text>')
        if not cmd:  # ultima linha: cursor piscando
            cx = PAD_X + prompt_w + 2
            lines.append(f'<rect x="{cx:.1f}" y="{y - FS + 3}" width="{CHAR_W:.1f}" height="{FS + 3}" fill="{P["accent"]}" '
                         f'class="cursor" style="animation-delay:{t:.2f}s"/>')
            break
        # comando digitado (revelado letra a letra)
        dur = TYPE_S * len(cmd)
        lines.append(
            f'<text x="{PAD_X + prompt_w:.1f}" y="{y}" class="t type" fill="{P["bright"]}" '
            f'style="animation-delay:{t + 0.25:.2f}s;animation-duration:{dur:.2f}s;animation-timing-function:steps({len(cmd)},end)">'
            f'{escape(cmd)}</text>')
        t += 0.25 + dur + 0.2
        y += LH
        # saida
        for out in outs:
            color, txt = (P["accent2"], out[4:]) if out.startswith("dir:") else (P["soft"], out)
            lines.append(f'<text x="{PAD_X}" y="{y}" class="t show" fill="{color}" xml:space="preserve" '
                         f'style="animation-delay:{t:.2f}s">{escape(txt)}</text>')
            y += LH
        t += 0.35
        y += 8
    H = y + 30

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="whoami terminal">
  <title>whoami</title>
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="{P['bg0']}"/><stop offset="1" stop-color="{P['bg1']}"/>
    </linearGradient>
    <radialGradient id="glow" cx="1" cy="1" r="0.9">
      <stop offset="0" stop-color="{P['glow0']}" stop-opacity="{P['term_glow_op']}"/><stop offset="1" stop-color="{P['glow1']}" stop-opacity="0"/>
    </radialGradient>
    <pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="#fff" fill-opacity="0.03"/></pattern>
    <clipPath id="card"><rect width="{W}" height="{H}" rx="18"/></clipPath>
  </defs>
  <style>
    .t {{ font: 500 {FS}px {FONT}; }}
    .show {{ opacity: 0; animation: show 0.01s linear forwards; }}
    .type {{ clip-path: inset(0 100% 0 0); animation-name: type; animation-fill-mode: forwards; }}
    .cursor {{ opacity: 0; animation: blink 1s steps(1) infinite; }}
    @keyframes show {{ to {{ opacity: 1; }} }}
    @keyframes type {{ to {{ clip-path: inset(0 0 0 0); }} }}
    @keyframes blink {{ 0% {{ opacity: 1; }} 50% {{ opacity: 0; }} }}
    @media (prefers-reduced-motion: reduce) {{
      .show, .type {{ animation: none; opacity: 1; clip-path: none; }}
    }}
  </style>
  <g clip-path="url(#card)">
    <rect width="{W}" height="{H}" fill="url(#bg)"/>
    <rect width="{W}" height="{H}" fill="url(#glow)"/>
    <rect width="{W}" height="46" fill="#ffffff" fill-opacity="0.04"/>
    <circle cx="30" cy="23" r="7" fill="{P['accent']}"/><circle cx="54" cy="23" r="7" fill="{P['accent2']}"/><circle cx="78" cy="23" r="7" fill="{P['dim']}"/>
    <text x="{W / 2}" y="29" text-anchor="middle" class="t" style="font-size:17px" fill="{P['muted']}">pedro@hackner: ~</text>
    {chr(10).join("    " + l for l in lines)}
    <rect width="{W}" height="{H}" fill="url(#scan)"/>
    <rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="17" fill="none" stroke="{P['accent']}" stroke-opacity="{P['border_op']}" stroke-width="2"/>
  </g>
</svg>
"""
    out = ASSETS / name
    out.write_text(svg, encoding="utf-8")
    print(f"ok -> {out}  {W}x{H}  anima por {t:.1f}s")


if __name__ == "__main__":
    build()
    build(MOBILE_W, "terminal-mobile.svg")
