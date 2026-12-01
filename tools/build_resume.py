"""Gera assets/cards/resume.svg: card largo da secao Resume, que leva ao repositorio do
curriculo em LaTeX (versao em ingles). O Benimaru (arte da capa do proprio repositorio) segura o curriculo.

Uso:  python tools/build_resume.py   (ou build_all.py)
"""
import base64
import sys
from html import escape
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_header import ROOT, figure_glitch  # noqa: E402
from glitch import anim_move, burst  # noqa: E402
from palette import ASSETS, P  # noqa: E402

REPO = "Curriculum_Pedro_Latex"
DESC = ["My resume as code: written in LaTeX with the moderncv",
        "class, versioned with Git and edited in Overleaf."]
TAGS = ["LaTeX", "moderncv", "Overleaf", "English"]

W, H = 1000, 236
PAD = 40
FONT = "'JetBrains Mono','Fira Code','Cascadia Code',Consolas,'Courier New',monospace"
NAME_FS, DESC_FS, TAG_FS = 24, 18, 15

FIG = ROOT / "assets" / "benimaru-curriculo.png"
FIG_H = 226          # encosta na base do card (a arte e cortada na cintura)
FIG_RIGHT = 36       # distancia ate a borda direita


def main():
    tags, x = "", PAD
    for t in TAGS:
        w = len(t) * TAG_FS * 0.62 + 26
        tags += (f'<rect x="{x:.0f}" y="158" width="{w:.0f}" height="28" rx="6" fill="{P["accent"]}" fill-opacity="0.07" '
                 f'stroke="{P["accent"]}" stroke-opacity="{P["border_op"]}"/>'
                 f'<text x="{x + w / 2:.0f}" y="177" text-anchor="middle" class="g">{escape(t)}</text>')
        x += w + 12
    desc = "".join(f'<text x="{PAD}" y="{108 + i * 26}" class="d">{escape(line)}</text>' for i, line in enumerate(DESC))
    move_a = anim_move(burst((0, 0), (-6, 1), (4, -1), (-5, 0)))
    move_b = anim_move(burst((0, 0), (6, -1), (-4, 1), (5, 0)))

    im = Image.open(FIG)
    fw = FIG_H * im.width / im.height
    data = base64.b64encode(FIG.read_bytes()).decode()
    fig_defs, figure = figure_glitch(data, W - FIG_RIGHT - fw, H - FIG_H, fw, FIG_H)

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{REPO}: {escape(' '.join(DESC))}">
  <title>{REPO}</title>
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="{P['bg0']}"/><stop offset="1" stop-color="{P['bg1']}"/>
    </linearGradient>
    <radialGradient id="glow" cx="1" cy="1" r="0.9">
      <stop offset="0" stop-color="{P['glow0']}" stop-opacity="{P['term_glow_op']}"/><stop offset="1" stop-color="{P['glow1']}" stop-opacity="0"/>
    </radialGradient>
    <pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="#fff" fill-opacity="0.03"/></pattern>
    <filter id="figShadow" x="-20%" y="-20%" width="140%" height="140%">
      <feDropShadow dx="0" dy="4" stdDeviation="6" flood-color="#000" flood-opacity="0.6"/>
    </filter>
    <clipPath id="card"><rect width="{W}" height="{H}" rx="16"/></clipPath>
    {fig_defs}
  </defs>
  <style>
    .n {{ font: 700 {NAME_FS}px {FONT}; }}
    .d {{ font: 400 {DESC_FS}px {FONT}; fill: {P['soft']}; }}
    .g {{ font: 600 {TAG_FS}px {FONT}; fill: {P['accent']}; }}
  </style>
  <g clip-path="url(#card)">
    <rect width="{W}" height="{H}" fill="url(#bg)"/>
    <rect width="{W}" height="{H}" fill="url(#glow)"/>
    <text x="{PAD}" y="68" class="n" fill="{P['pink']}" fill-opacity="{P['pink_op']}">{REPO}{move_a}</text>
    <text x="{PAD}" y="68" class="n" fill="{P['amber']}" fill-opacity="{P['amber_op']}">{REPO}{move_b}</text>
    <text x="{PAD}" y="68" class="n" fill="{P['bright']}">{REPO}</text>
    {desc}
    {tags}
    {figure}
    <rect width="{W}" height="{H}" fill="url(#scan)"/>
    <rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="15" fill="none" stroke="{P['accent']}" stroke-opacity="{P['border_op']}" stroke-width="2"/>
  </g>
</svg>
"""
    out = ASSETS / "cards" / "resume.svg"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(svg, encoding="utf-8")
    print(f"ok -> {out}  {W}x{H}  ({out.stat().st_size / 1024:.0f} KB)")


if __name__ == "__main__":
    main()
