"""Gera assets/projects-dark.svg e projects-light.svg: titulo "Coming Soon" + card no mesmo
estilo do header, com "Loading" na fonte SDGlitch (glitch sincronizado), pontinhos e barra
de progresso animados, e o Benimaru (arte sentada) sentado na borda de cima do card, a direita.
As duas versoes so mudam as cores do titulo (que fica fora do card, sobre o fundo do GitHub).
Cores em tools/palette.py.

Card fora do README atual (guardado para reuso): nao faz parte do build_all.py. O titulo
(title_svg) e usado pelo build_cards.py.

Uso:  python tools/build_projects.py
"""
import base64
import sys
from pathlib import Path

from fontTools.ttLib import TTFont
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_header import DEFAULT_FONT, ROOT, W, embers, figure_glitch, text_path  # noqa: E402
from build_titles import THEMES  # noqa: E402
from glitch import FLICK_KT, anim, anim_move, burst  # noqa: E402
from palette import ASSETS, P  # noqa: E402

FIG = ROOT / "assets" / "benimaru-sentado.png"
FIG_SEAT = 0.615   # fracao da altura da arte onde ficam as palmas (prep_figure.py)
FIG_H = 280        # altura do Benimaru no SVG
TITLE = "Coming Soon"  # desenhado no espaco livre a esquerda do Benimaru
TITLE_SIZE = 58
SEAT_X = W - 150   # centro do Benimaru (perto do fim do card, a direita)
TOP_PAD = 12
CARD_H = 250
TEXT = "Loading"
SIZE = 120


def title_svg(font, theme, baseline, line_end, text=None):
    """Titulo igual aos outros titulos de secao (versao dark ou light)."""
    t = THEMES[theme]
    d, width, cap_h = text_path(font, text or TITLE, TITLE_SIZE, 34, baseline, 0.03)
    cap_top = baseline - cap_h
    end = 34 + width + 26
    g0, g1, g2 = t["grad"]
    defs = (f'<linearGradient id="thot" x1="0" y1="{cap_top:.0f}" x2="0" y2="{baseline:.0f}" gradientUnits="userSpaceOnUse">'
            f'<stop offset="0" stop-color="{g0}"/><stop offset="0.55" stop-color="{g1}"/><stop offset="1" stop-color="{g2}"/></linearGradient>'
            f'<linearGradient id="tfade" x1="{end:.0f}" y1="0" x2="{line_end:.0f}" y2="0" gradientUnits="userSpaceOnUse">'
            f'<stop offset="0" stop-color="{t["line"]}" stop-opacity="0.9"/><stop offset="1" stop-color="{t["line"]}" stop-opacity="0"/></linearGradient>'
            f'<path id="tt" d="{d}"/>')
    body = (f'<rect x="4" y="{cap_top:.0f}" width="10" height="{cap_h:.0f}" fill="{t["line"]}"/>'
            f'<rect x="18" y="{cap_top + cap_h * 0.55:.0f}" width="5" height="{cap_h * 0.45:.0f}" fill="{t["bar2"]}"/>'
            f'<use href="#tt" fill="{t["pink"]}" fill-opacity="{t["pink_op"]}" transform="translate(-3 0)">{anim_move(burst((-3, 0), (-9, 1), (5, -2), (-6, 1)))}</use>'
            f'<use href="#tt" fill="{t["amber"]}" fill-opacity="{t["amber_op"]}" transform="translate(3 0)">{anim_move(burst((3, 0), (8, -1), (-6, 2), (7, 0)))}</use>'
            f'<use href="#tt" fill="url(#thot)"/>'
            f'<rect x="{end:.0f}" y="{baseline - cap_h * 0.5 - 1.5:.1f}" width="{line_end - end:.0f}" height="3" fill="url(#tfade)"/>'
            f'<rect x="{end:.0f}" y="{baseline - cap_h * 0.5 + 7:.1f}" width="{(line_end - end) * 0.25:.0f}" height="1.5" fill="url(#tfade)" opacity="0.6"/>')
    return defs, body


def build():
    for theme in THEMES:
        build_theme(theme)


def build_theme(theme):
    font = TTFont(str(DEFAULT_FONT))
    im = Image.open(FIG)
    fw = FIG_H * im.width / im.height
    card_y = TOP_PAD + FIG_H * FIG_SEAT          # topo do card = linha do assento
    H = round(card_y + CARD_H)

    # texto + pontinhos centralizados no card
    _, tw, cap_h = text_path(font, TEXT, SIZE, 0, 0, 0.03)
    dot = cap_h * 0.16
    dots_w = dot * 0.7 + 3 * dot + 2 * dot * 0.9
    tx = (W - (tw + dots_w)) / 2
    baseline = card_y + CARD_H / 2 + cap_h / 2 - 16
    cap_top = baseline - cap_h
    d, _, _ = text_path(font, TEXT, SIZE, tx, baseline, 0.03)

    dots = []
    for k, begin in enumerate((-1.2, -1.0, -0.8)):
        x = tx + tw + dot * 0.7 + k * dot * 1.9
        dots.append(f'<rect x="{x:.1f}" y="{baseline - dot:.1f}" width="{dot:.1f}" height="{dot:.1f}" fill="{P["dots"]}">'
                    f'<animate attributeName="opacity" values="0.15;1;0.15" dur="1.2s" begin="{begin}s" repeatCount="indefinite"/></rect>')

    bar_w = tw + dots_w
    bar_y = baseline + 34
    bw = [f"{bar_w * f:.0f}" for f in (0, 0.35, 0.35, 0.62, 0.62, 0.9, 1, 1)]

    # faixa glitch no texto (copia deslocada com o degrade, igual ao header)
    on = burst(0, 1, 1, 1)
    ys = [f"{cap_top + f * cap_h:.0f}" for f in burst(0.55, 0.55, 0.18, 0.72)]
    srect = f'x="0" y="{ys[0]}" width="{W}" height="{cap_h * 0.18:.0f}"'

    # Benimaru sentado na borda do card
    data = base64.b64encode(FIG.read_bytes()).decode()
    fx, fy = SEAT_X - fw / 2, card_y - FIG_H * FIG_SEAT
    fig_defs, fig = figure_glitch(data, fx, fy, fw, FIG_H)
    # titulo da secao no espaco livre acima do card, a esquerda do Benimaru
    t_defs, t_body = title_svg(font, theme, card_y - 34, fx - 30)

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Projects: loading">
  <title>Projects: loading</title>
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="{P['bg0']}"/><stop offset="1" stop-color="{P['bg1']}"/>
    </linearGradient>
    <radialGradient id="fireGlow" cx="0.5" cy="1" r="0.75">
      <stop offset="0" stop-color="{P['glow0']}" stop-opacity="{P['glow0_op']}"/>
      <stop offset="0.45" stop-color="{P['glow1']}" stop-opacity="{P['glow1_op']}"/>
      <stop offset="1" stop-color="{P['glow1']}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="hot" x1="0" y1="{cap_top:.0f}" x2="0" y2="{baseline:.0f}" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="{P['hot'][0]}"/><stop offset="0.55" stop-color="{P['hot'][1]}"/><stop offset="1" stop-color="{P['hot'][2]}"/>
    </linearGradient>
    <linearGradient id="barGrad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{P['bar'][0]}"/><stop offset="1" stop-color="{P['bar'][1]}"/>
    </linearGradient>
    <pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse">
      <rect width="4" height="1" fill="#ffffff" fill-opacity="0.035"/>
    </pattern>
    <filter id="glow" x="-10%" y="-30%" width="120%" height="160%">
      <feGaussianBlur stdDeviation="9" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <filter id="emberGlow" x="-200%" y="-200%" width="500%" height="500%"><feGaussianBlur stdDeviation="1.6"/></filter>
    <filter id="figShadow" x="-20%" y="-20%" width="140%" height="140%">
      <feDropShadow dx="0" dy="6" stdDeviation="6" flood-color="#000" flood-opacity="0.6"/>
    </filter>
    <clipPath id="card"><rect y="{card_y:.1f}" width="{W}" height="{CARD_H}" rx="22"/></clipPath>
    <clipPath id="slice"><rect {srect}>{anim("y", ys)}</rect></clipPath>
    <mask id="tmask" maskUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{H}">
      <rect width="{W}" height="{H}" fill="#fff"/>
      <rect {srect} fill="#000" opacity="0">{anim("y", ys)}{anim("opacity", on)}</rect>
    </mask>
    {fig_defs}
    {t_defs}
    <path id="lt" d="{d}"/>
  </defs>

  <!-- titulo da secao -->
  {t_body}

  <g clip-path="url(#card)">
    <rect y="{card_y:.1f}" width="{W}" height="{CARD_H}" fill="url(#bg)"/>
    <rect y="{card_y:.1f}" width="{W}" height="{CARD_H}" fill="url(#fireGlow)"/>
    {embers(H, n=18, seed=11)}

    <g style="mix-blend-mode: screen">
      <use href="#lt" fill="{P['pink']}" fill-opacity="{P['pink_op']}" transform="translate(-4 0)">{anim_move(burst((-4, 0), (-12, 2), (6, -2), (-8, 1)))}</use>
      <use href="#lt" fill="{P['amber']}" fill-opacity="{P['amber_op']}" transform="translate(4 0)">{anim_move(burst((4, 0), (11, -2), (-7, 2), (9, 0)))}</use>
    </g>
    <use href="#lt" fill="{P['glowfill']}" opacity="{P['glowfill_op']}" filter="url(#glow)"/>
    <g mask="url(#tmask)"><g>{anim("opacity", [1, 0.55, 1, 0.7, 1, 1], FLICK_KT)}<use href="#lt" fill="url(#hot)"/></g></g>
    <g clip-path="url(#slice)"><g opacity="0">{anim("opacity", on)}<g>{anim_move(burst((0, 0), (-18, 0), (12, 0), (-14, 0)))}<use href="#lt" fill="url(#hot)"/></g></g></g>
    {"".join(dots)}

    <rect x="{tx:.1f}" y="{bar_y:.1f}" width="{bar_w:.1f}" height="6" rx="3" fill="#ffffff" fill-opacity="0.08"/>
    <rect x="{tx:.1f}" y="{bar_y:.1f}" width="0" height="6" rx="3" fill="url(#barGrad)">
      <animate attributeName="width" values="{";".join(bw)}" keyTimes="0;0.2;0.32;0.5;0.6;0.82;0.92;1" dur="3.2s" repeatCount="indefinite"/>
    </rect>

    <rect y="{card_y:.1f}" width="{W}" height="{CARD_H}" fill="url(#scan)"/>
    <rect x="1" y="{card_y + 1:.1f}" width="{W - 2}" height="{CARD_H - 2}" rx="21" fill="none" stroke="{P['accent']}" stroke-opacity="{P['border_op']}" stroke-width="2"/>
  </g>

  <!-- Benimaru sentado na borda de cima do card -->
  {fig}
</svg>
"""
    out = ASSETS / f"projects-{theme}.svg"
    out.write_text(svg, encoding="utf-8")
    print(f"ok -> {out}  ({out.stat().st_size / 1024:.0f} KB)  {W}x{H}  card_y={card_y:.0f}  text x={tx:.0f} w={tw:.0f}")


if __name__ == "__main__":
    build()
