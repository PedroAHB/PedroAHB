"""Gera os titulos de secao na fonte SDGlitch (texto convertido em paths), com o mesmo
degrade e glitch do header, em duas versoes: assets/titles/<slug>-dark.svg e -light.svg
(o README escolhe pelo tema do GitHub com <picture>).

Uso:  python tools/build_titles.py
"""
import sys
from pathlib import Path

from fontTools.ttLib import TTFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_header import DEFAULT_FONT, ROOT, text_path  # noqa: E402
from glitch import anim_move, burst  # noqa: E402
from palette import ASSETS, P  # noqa: E402

TITLES = {
    "whoami": "whoami",
    "resume": "Resume",
    "certifications": "Certifications",
    "stack": "Tech Stack",
    "studying": "Studying Now",
    "stats": "GitHub Stats",
    # "Projects" fica na imagem do primeiro card (tools/build_cards.py)
}
W, H = 1200, 84
SIZE = 58
X0 = 34
BASELINE = 64

THEMES = {"dark": P["title_dark"], "light": P["title_light"]}  # cores em tools/palette.py


def build_title(font, slug, text, theme):
    t = THEMES[theme]
    d, width, cap_h = text_path(font, text, SIZE, X0, BASELINE, 0.03)
    cap_top = BASELINE - cap_h
    end = X0 + width + 26
    g0, g1, g2 = t["grad"]
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{text}">
  <title>{text}</title>
  <defs>
    <linearGradient id="hot" x1="0" y1="{cap_top:.0f}" x2="0" y2="{BASELINE}" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="{g0}"/><stop offset="0.55" stop-color="{g1}"/><stop offset="1" stop-color="{g2}"/>
    </linearGradient>
    <linearGradient id="fade" x1="{end:.0f}" y1="0" x2="{W}" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="{t['line']}" stop-opacity="0.9"/><stop offset="1" stop-color="{t['line']}" stop-opacity="0"/>
    </linearGradient>
    <path id="t" d="{d}"/>
  </defs>
  <rect x="4" y="{cap_top:.0f}" width="10" height="{cap_h:.0f}" fill="{t['line']}"/>
  <rect x="18" y="{cap_top + cap_h * 0.55:.0f}" width="5" height="{cap_h * 0.45:.0f}" fill="{t['bar2']}"/>
  <use href="#t" fill="{t['pink']}" fill-opacity="{t['pink_op']}" transform="translate(-3 0)">{anim_move(burst((-3, 0), (-9, 1), (5, -2), (-6, 1)))}</use>
  <use href="#t" fill="{t['amber']}" fill-opacity="{t['amber_op']}" transform="translate(3 0)">{anim_move(burst((3, 0), (8, -1), (-6, 2), (7, 0)))}</use>
  <use href="#t" fill="url(#hot)"/>
  <rect x="{end:.0f}" y="{BASELINE - cap_h * 0.5 - 1.5:.1f}" width="{W - end:.0f}" height="3" fill="url(#fade)"/>
  <rect x="{end:.0f}" y="{BASELINE - cap_h * 0.5 + 7:.1f}" width="{(W - end) * 0.25:.0f}" height="1.5" fill="url(#fade)" opacity="0.6"/>
</svg>
"""
    out = ASSETS / "titles" / f"{slug}-{theme}.svg"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(svg, encoding="utf-8")
    return out


def main():
    font = TTFont(str(DEFAULT_FONT))
    for slug, text in TITLES.items():
        for theme in THEMES:
            print("ok ->", build_title(font, slug, text, theme))


if __name__ == "__main__":
    main()
