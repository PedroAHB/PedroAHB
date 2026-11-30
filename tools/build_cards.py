"""Gera assets/cards/<repo>.svg: um card por projeto, no estilo do perfil.
A ordem de PROJECTS e a ordem em que os cards aparecem no README.

Uso:  python tools/build_cards.py   (ou build_all.py)
"""
import sys
import textwrap
from html import escape
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_header import anim_move, burst  # noqa: E402
from palette import ASSETS, P  # noqa: E402

PROJECTS = [
    {"repo": "guia-ciberseguranca",
     "desc": "Guide to cybersecurity tools for the Kali Linux operating system.",
     "tags": ["Kali Linux", "MkDocs"]},
    {"repo": "sistema-locacao",
     "desc": "Offline management system for equipment rental companies, built with Python, FastAPI and SQLite.",
     "tags": ["Python", "FastAPI", "SQLite"]},
]

W, H = 600, 226
PAD = 32
FONT = "'JetBrains Mono','Fira Code','Cascadia Code',Consolas,'Courier New',monospace"
NAME_FS, DESC_FS, TAG_FS = 26, 20, 16
DESC_COLS = 42      # largura segura mesmo com a fonte monoespacada mais larga


def card(p):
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
    <clipPath id="card"><rect width="{W}" height="{H}" rx="16"/></clipPath>
  </defs>
  <style>
    .n {{ font: 700 {NAME_FS}px {FONT}; }}
    .d {{ font: 400 {DESC_FS}px {FONT}; fill: {P['soft']}; }}
    .g {{ font: 600 {TAG_FS}px {FONT}; fill: {P['accent']}; }}
  </style>
  <g clip-path="url(#card)">
    <rect width="{W}" height="{H}" fill="url(#bg)"/>
    <rect width="{W}" height="{H}" fill="url(#glow)"/>
    <text x="{PAD}" y="54" class="n" fill="{P['pink']}" fill-opacity="{P['pink_op']}">{name}{move_a}</text>
    <text x="{PAD}" y="54" class="n" fill="{P['amber']}" fill-opacity="{P['amber_op']}">{name}{move_b}</text>
    <text x="{PAD}" y="54" class="n" fill="{P['bright']}">{name}</text>
    {desc}
    {tags}
    <rect width="{W}" height="{H}" fill="url(#scan)"/>
    <rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="15" fill="none" stroke="{P['accent']}" stroke-opacity="{P['border_op']}" stroke-width="2"/>
  </g>
</svg>
"""
    out = ASSETS / "cards" / f"{p['repo']}.svg"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(svg, encoding="utf-8")
    print("ok ->", out)


if __name__ == "__main__":
    for project in PROJECTS:
        card(project)
