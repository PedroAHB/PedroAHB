"""Gera os cards de projeto em assets/cards/, no estilo do perfil, um link por card.

A ordem de PROJECTS e a ordem no README. Os dois primeiros ficam lado a lado e tem uma
faixa transparente em cima: no 1o ela traz o titulo "Projects" (versao clara e escura);
no 2o, o Benimaru sentado na borda do card. Do 3o em diante, o card e simples.

Uso:  python tools/build_cards.py   (ou build_all.py)
"""
import sys
import textwrap
from html import escape
from pathlib import Path

from fontTools.ttLib import TTFont
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_header import DEFAULT_FONT, ROOT, embed_image, figure_glitch  # noqa: E402
from build_projects import title_svg  # noqa: E402
from glitch import anim_move, burst  # noqa: E402
from palette import ASSETS, P  # noqa: E402

PROJECTS = [  # tags = provas (seguranca, testes); confira nos repositorios antes de mudar
    {"repo": "guia-ciberseguranca",
     "url": "https://pedroahb.github.io/guia-ciberseguranca/",   # sem url, o card abre o repositorio
     "desc": "Guide to 48 cybersecurity tools on Kali Linux, in 11 categories, published as a site with MkDocs.",
     "tags": ["CodeQL", "gitleaks", "Dependabot", "OpenSSF Scorecard"]},
    {"repo": "sistema-locacao",
     "desc": "Offline management system for equipment rental companies, in Python, FastAPI and SQLite.",
     "tags": ["4,900+ tests", "PBKDF2 passwords", "CSP headers"]},
    {"repo": "lab-deteccao-siem",
     "desc": "SIEM detection lab with Wazuh: 8 attacks on Windows, custom Sigma rules and a simulated incident.",
     "tags": ["MITRE ATT&CK", "Sigma rules", "Sysmon"]},
    {"repo": "analisador-phishing",
     "desc": "Analyzes suspicious emails (.eml) offline in Python: links, attachments and sender checks.",
     "tags": ["SPF / DKIM / DMARC", "157 tests", "No dependencies"]},
]

W, CARD_H = 600, 226
PAD = 32
FONT = "'JetBrains Mono','Fira Code','Cascadia Code',Consolas,'Courier New',monospace"
NAME_FS, DESC_FS, TAG_FS = 26, 20, 16
DESC_COLS = 33       # o texto termina antes das pernas do Benimaru

FIG = ROOT / "assets" / "benimaru-sentado.png"
FIG_SEAT = 0.615     # fracao da altura da arte onde ficam as palmas (prep_figure.py)
FIG_H = 310.5        # altura do Benimaru no SVG
SEAT_X = 492         # centro dele, perto do fim do card
STRIP = round(10 + FIG_H * FIG_SEAT)   # faixa acima dos dois primeiros cards


def variants(index):
    """Sufixos de arquivo do card: so o 1o (titulo sobre o fundo do GitHub) muda com o tema."""
    return ("dark", "light") if index == 0 else (None,)


def filename(p, variant):
    return f"{p['repo']}-{variant}.svg" if variant else f"{p['repo']}.svg"


def card(index, p, variant):
    strip = STRIP if index < 2 else 0
    H = strip + CARD_H
    name = escape(p["repo"])
    desc = "".join(
        f'<text x="{PAD}" y="{98 + i * 29}" class="d">{escape(line)}</text>'
        for i, line in enumerate(textwrap.wrap(p["desc"], DESC_COLS)))
    tags, x = "", PAD
    for t in p["tags"]:
        w = len(t) * TAG_FS * 0.62 + 24
        tags += (f'<rect x="{x:.0f}" y="178" width="{w:.0f}" height="28" rx="6" fill="{P["accent"]}" fill-opacity="0.07" '
                 f'stroke="{P["accent"]}" stroke-opacity="{P["border_op"]}"/>'
                 f'<text x="{x + w / 2:.0f}" y="197" text-anchor="middle" class="g">{escape(t)}</text>')
        x += w + 10
    move_a = anim_move(burst((0, 0), (-6, 1), (4, -1), (-5, 0)))
    move_b = anim_move(burst((0, 0), (6, -1), (-4, 1), (5, 0)))

    extra_defs = above = figure = ""
    if index == 0:
        extra_defs, above = title_svg(TTFont(str(DEFAULT_FONT)), variant, strip - 30, W - 6, "Projects")
    elif index == 1:
        im = Image.open(FIG)
        fw = FIG_H * im.width / im.height
        href = embed_image(FIG)
        extra_defs, figure = figure_glitch(href, SEAT_X - fw / 2, strip - FIG_H * FIG_SEAT, fw, FIG_H)

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{name}: {escape(p['desc'])}">
  <title>{name}</title>
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="{P['bg0']}"/><stop offset="1" stop-color="{P['bg1']}"/>
    </linearGradient>
    <radialGradient id="glow" cx="1" cy="1" r="0.9">
      <stop offset="0" stop-color="{P['glow0']}" stop-opacity="{P['term_glow_op']}"/><stop offset="1" stop-color="{P['glow1']}" stop-opacity="0"/>
    </radialGradient>
    <pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="#fff" fill-opacity="0.03"/></pattern>
    <filter id="figShadow" x="-20%" y="-20%" width="140%" height="140%">
      <feDropShadow dx="0" dy="6" stdDeviation="6" flood-color="#000" flood-opacity="0.6"/>
    </filter>
    <clipPath id="card"><rect width="{W}" height="{CARD_H}" rx="16"/></clipPath>
    {extra_defs}
  </defs>
  <style>
    .n {{ font: 700 {NAME_FS}px {FONT}; }}
    .d {{ font: 400 {DESC_FS}px {FONT}; fill: {P['soft']}; }}
    .g {{ font: 600 {TAG_FS}px {FONT}; fill: {P['accent']}; }}
  </style>
  {above}
  <g transform="translate(0 {strip})"><g clip-path="url(#card)">
    <rect width="{W}" height="{CARD_H}" fill="url(#bg)"/>
    <rect width="{W}" height="{CARD_H}" fill="url(#glow)"/>
    <text x="{PAD}" y="54" class="n" fill="{P['pink']}" fill-opacity="{P['pink_op']}">{name}{move_a}</text>
    <text x="{PAD}" y="54" class="n" fill="{P['amber']}" fill-opacity="{P['amber_op']}">{name}{move_b}</text>
    <text x="{PAD}" y="54" class="n" fill="{P['bright']}">{name}</text>
    {desc}
    {tags}
    <rect width="{W}" height="{CARD_H}" fill="url(#scan)"/>
    <rect x="1" y="1" width="{W - 2}" height="{CARD_H - 2}" rx="15" fill="none" stroke="{P['accent']}" stroke-opacity="{P['border_op']}" stroke-width="2"/>
  </g></g>
  {figure}
</svg>
"""
    out = ASSETS / "cards" / filename(p, variant)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(svg, encoding="utf-8")
    print(f"ok -> {out}  {W}x{H}")


if __name__ == "__main__":
    for i, project in enumerate(PROJECTS):
        for v in variants(i):
            card(i, project, v)
