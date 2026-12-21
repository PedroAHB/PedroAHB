"""Gera os cards da secao Studying Now (assets/cards/studying-*.svg), no mesmo estilo dos
cards de projeto: fundo escuro, nome com glitch, descricao e tags. Cada card traz um icone
de traco fino alinhado pelo centro com a altura das maiusculas do titulo.

Uso:  python tools/build_studying.py   (ou build_all.py)
"""
import sys
import textwrap
from html import escape
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glitch import anim_move, burst  # noqa: E402
from palette import ASSETS, P  # noqa: E402

# icones em grade 24x24, so traco (sem preenchimento)
ICONS = {
    # nuvem com cadeado: seguranca em nuvem
    "cloud": ('<path d="M7 18.5a4.5 4.5 0 0 1-.5-8.97A6 6 0 0 1 18 9a4.75 4.75 0 0 1-.25 9.5Z"/>'
              '<rect x="9.25" y="12.25" width="5.5" height="4.25" rx="1"/>'
              '<path d="M10.5 12.25v-1.25a1.5 1.5 0 0 1 3 0v1.25"/>'),
    # escudo com linha de monitoramento: blue team / SOC
    "shield": ('<path d="M12 2.75 19 5.5v5.25c0 4.6-2.95 8.55-7 10-4.05-1.45-7-5.4-7-10V5.5Z"/>'
               '<path d="M7.75 12.5h2.25l1.25-2.75 1.75 5.25 1.25-2.5h2"/>'),
}

STUDIES = [  # a ordem e a do README
    {"slug": "studying-cloud", "icon": "cloud", "title": "Cloud Security · AWS",
     "desc": "Securing cloud workloads: identity and access management, hardening, logging and monitoring.",
     "tags": ["IAM", "Hardening", "Monitoring"]},
    {"slug": "studying-blueteam", "icon": "shield", "title": "Blue Team · SOC",
     "desc": "Threat detection, SIEM, log analysis and incident response.",
     "tags": ["SIEM", "Log analysis", "Incident response"]},
]

W = 600
PAD = 32
FONT = "'JetBrains Mono','Fira Code','Cascadia Code',Consolas,'Courier New',monospace"
NAME_FS, DESC_FS, TAG_FS = 26, 20, 16
DESC_COLS = 42
BASE = 54                 # linha de base do titulo
CAP = NAME_FS * 0.70      # altura das maiusculas (medida: 18 px no Consolas, 19 no JetBrains Mono)
ICON = 30                 # lado do icone
GAP = 12                  # espaco entre icone e titulo
ICON_MID = 11.73          # centro vertical do desenho dos icones na grade 24 (medido)


def card(s):
    # icone centrado na altura das maiusculas do titulo (nao na caixa da linha inteira)
    iy = BASE - CAP / 2 - ICON_MID * ICON / 24
    icon = (f'<g transform="translate({PAD} {iy:.1f}) scale({ICON / 24})" fill="none" stroke="{P["accent"]}" '
            f'stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">{ICONS[s["icon"]]}</g>')
    tx = PAD + ICON + GAP
    name = escape(s["title"])
    move_a = anim_move(burst((0, 0), (-6, 1), (4, -1), (-5, 0)))
    move_b = anim_move(burst((0, 0), (6, -1), (-4, 1), (5, 0)))
    lines = textwrap.wrap(s["desc"], DESC_COLS)
    desc = "".join(f'<text x="{PAD}" y="{98 + i * 29}" class="d">{escape(line)}</text>' for i, line in enumerate(lines))
    tags, x = "", PAD
    # os dois cards ficam lado a lado: tags e altura seguem o card com mais linhas
    rows = max(len(textwrap.wrap(x["desc"], DESC_COLS)) for x in STUDIES)
    ty = 98 + (rows - 1) * 29 + 28
    for t in s["tags"]:
        w = len(t) * TAG_FS * 0.62 + 24
        tags += (f'<rect x="{x:.0f}" y="{ty}" width="{w:.0f}" height="28" rx="6" fill="{P["accent"]}" fill-opacity="0.07" '
                 f'stroke="{P["accent"]}" stroke-opacity="{P["border_op"]}"/>'
                 f'<text x="{x + w / 2:.0f}" y="{ty + 19}" text-anchor="middle" class="g">{escape(t)}</text>')
        x += w + 10
    h = ty + 28 + 32

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}" role="img" aria-label="{name}: {escape(s['desc'])}">
  <title>{name}</title>
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="{P['bg0']}"/><stop offset="1" stop-color="{P['bg1']}"/>
    </linearGradient>
    <radialGradient id="glow" cx="1" cy="1" r="0.9">
      <stop offset="0" stop-color="{P['glow0']}" stop-opacity="{P['term_glow_op']}"/><stop offset="1" stop-color="{P['glow1']}" stop-opacity="0"/>
    </radialGradient>
    <pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="#fff" fill-opacity="0.03"/></pattern>
    <clipPath id="card"><rect width="{W}" height="{h}" rx="16"/></clipPath>
  </defs>
  <style>
    .n {{ font: 700 {NAME_FS}px {FONT}; }}
    .d {{ font: 400 {DESC_FS}px {FONT}; fill: {P['soft']}; }}
    .g {{ font: 600 {TAG_FS}px {FONT}; fill: {P['accent']}; }}
  </style>
  <g clip-path="url(#card)">
    <rect width="{W}" height="{h}" fill="url(#bg)"/>
    <rect width="{W}" height="{h}" fill="url(#glow)"/>
    {icon}
    <text x="{tx}" y="{BASE}" class="n" fill="{P['pink']}" fill-opacity="{P['pink_op']}">{name}{move_a}</text>
    <text x="{tx}" y="{BASE}" class="n" fill="{P['amber']}" fill-opacity="{P['amber_op']}">{name}{move_b}</text>
    <text x="{tx}" y="{BASE}" class="n" fill="{P['bright']}">{name}</text>
    {desc}
    {tags}
    <rect width="{W}" height="{h}" fill="url(#scan)"/>
    <rect x="1" y="1" width="{W - 2}" height="{h - 2}" rx="15" fill="none" stroke="{P['accent']}" stroke-opacity="{P['border_op']}" stroke-width="2"/>
  </g>
</svg>
"""
    out = ASSETS / "cards" / f"{s['slug']}.svg"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(svg, encoding="utf-8")
    print(f"ok -> {out}  {W}x{h}")
    return h


if __name__ == "__main__":
    for study in STUDIES:
        card(study)
