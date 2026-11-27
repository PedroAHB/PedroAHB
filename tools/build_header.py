"""Gera assets/header.svg: nome na fonte SDGlitch (convertido em paths), subtitulo e,
abaixo dele, a logo do GitHub com o mesmo visual glitch, em paleta "fogo cyber", com o
Benimaru sentado no chao encostado na logo.

Versao anterior (Benimaru sentado em cima da logo, ao lado do nome):
art/header-v1-sentado-na-logo.svg  |  arte: assets/benimaru-sentado.png

A fonte NAO e copiada para o repositorio (licenca 1001Fonts FFP proibe
redistribuir o .ttf). Apenas o contorno do texto vira <path> no SVG.
A logo e o octicon "mark-github" (Primer Octicons, licenca MIT).

Uso:
  python tools/build_header.py
  python tools/build_header.py --logo-scale 1.7 --fig-ratio 1.06
  python tools/build_header.py --no-figure
"""
import argparse
import base64
import random
import sys
from pathlib import Path

import numpy as np
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.svgLib.path import parse_path
from fontTools.ttLib import TTFont
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from palette import ASSETS, P, tint  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_FONT = Path.home() / "Documents" / "Fontes" / "SdGlitch" / "SDGlitch_Demo.ttf"
DEFAULT_FIG = ROOT / "assets" / "benimaru-encostado.png"

W = 1200
NAME = "Pedro Hackner"
TAGLINE = "CYBERSECURITY  /  CLOUD SECURITY  /  ETHICAL HACKER"
NAME_SIZE = 150
TRACKING = 0.03     # em
TOP_MARGIN = 40     # topo -> topo das letras
TAG_GAP = 52        # linha de base do nome -> linha de base do subtitulo
LOGO_TOP_GAP = 44   # subtitulo -> topo da logo
BOTTOM_MARGIN = 30  # base da logo -> fim do banner
LEAN_OVERLAP = 0.015  # quanto as costas do Benimaru encostam/invadem a borda da logo (fracao de D)

# octicon mark-github (16x16, MIT)
MARK_D = ("M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49"
          "-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82"
          ".72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15"
          "-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82"
          " 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48"
          " 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.013 8.013 0 0016 8c0-4.42-3.58-8-8-8z")

# "cortes" glitch da logo, imitando os da fonte (fracoes do diametro)
BANDS = [(0.13, 0.045, 0.035), (0.33, 0.03, -0.05), (0.50, 0.055, 0.04), (0.69, 0.03, -0.035), (0.84, 0.045, 0.05)]
CUTS = [0.255, 0.445, 0.62, 0.785]
DASHES = [(0.15, -0.07, 0.11), (0.345, 0.97, 0.12), (0.52, -0.09, 0.13), (0.705, 0.95, 0.09), (0.86, -0.04, 0.08)]

# Relogio unico do glitch (tudo em SMIL, para nome, logo e Benimaru ficarem em sincronia exata).
# Ciclo de 4s; rajada de 3.44s a 3.88s em 3 estados (s1, s2, s3); fora disso, tudo parado.
KT = "0;0.86;0.9;0.94;0.97;1"          # base | s1 | s2 | s3 | base | base
FLICK_KT = "0;0.87;0.88;0.93;0.94;1"   # piscadas curtas dentro da rajada


def anim(attr, vals, kt=KT):
    return (f'<animate attributeName="{attr}" dur="4s" repeatCount="indefinite" calcMode="discrete" '
            f'values="{";".join(str(v) for v in vals)}" keyTimes="{kt}"/>')


def anim_move(vals):
    """vals: 6 pares (dx, dy), um por keyTime."""
    v = ";".join(f"{dx} {dy}" for dx, dy in vals)
    return (f'<animateTransform attributeName="transform" type="translate" dur="4s" repeatCount="indefinite" '
            f'calcMode="discrete" values="{v}" keyTimes="{KT}"/>')


def burst(base, s1, s2, s3):
    return [base, s1, s2, s3, base, base]


def text_path(font, text, size, x0, baseline, tracking):
    gs = font.getGlyphSet()
    cmap = font.getBestCmap()
    s = size / font["head"].unitsPerEm
    advances = [gs[cmap[ord(c)]].width * s + tracking * size for c in text]
    pen = SVGPathPen(gs)
    x = x0
    for c, adv in zip(text, advances):
        gs[cmap[ord(c)]].draw(TransformPen(pen, (s, 0, 0, -s, x, baseline)))
        x += adv
    total = sum(advances) - tracking * size
    bp = BoundsPen(gs)
    gs[cmap[ord("H")]].draw(bp)
    cap_h = bp.bounds[3] * s
    return pen.getCommands(), total, cap_h


def name_metrics(font):
    return text_path(font, NAME, NAME_SIZE, 0, 0, TRACKING)[1:]


def mark_svg(x, y, D):
    """Logo do GitHub com faixas deslocadas, cortes finos e tracos, como a SDGlitch."""
    s = D / 16
    # coordenadas ja transformadas (sem transform="scale"), para o degrade userSpaceOnUse funcionar
    pen = SVGPathPen(None)
    parse_path(MARK_D, TransformPen(pen, (s, 0, 0, s, x, y)))
    base = f'<path d="{pen.getCommands()}"/>'
    defs, body = [], []
    # faixas deslocadas
    edges = [0.0]
    for i, (fy, fh, fdx) in enumerate(BANDS):
        defs.append(f'<clipPath id="mb{i}"><rect x="0" y="{y + fy * D:.2f}" width="{W}" height="{fh * D:.2f}"/></clipPath>')
        body.append(f'<g transform="translate({fdx * D:.2f},0)"><g clip-path="url(#mb{i})">{base}</g></g>')
        edges += [fy, fy + fh]
    edges.append(1.0)
    keep = "".join(f'<rect x="0" y="{y + a * D:.2f}" width="{W}" height="{(b - a) * D:.2f}"/>'
                   for a, b in zip(edges[::2], edges[1::2]))
    defs.append(f'<clipPath id="mkeep">{keep}</clipPath>')
    body.insert(0, f'<g clip-path="url(#mkeep)">{base}</g>')
    # cortes finos (mascara)
    cuts = "".join(f'<rect x="{x - D:.1f}" y="{y + c * D:.2f}" width="{3 * D:.1f}" height="{0.012 * D:.2f}" fill="#000"/>' for c in CUTS)
    defs.append(f'<mask id="mcut" maskUnits="userSpaceOnUse" x="{x - D:.1f}" y="{y - D:.1f}" width="{3 * D:.1f}" height="{3 * D:.1f}">'
                f'<rect x="{x - D:.1f}" y="{y - D:.1f}" width="{3 * D:.1f}" height="{3 * D:.1f}" fill="#fff"/>{cuts}</mask>')
    # tracos que escapam para fora
    dashes = "".join(f'<rect x="{x + fx * D:.2f}" y="{y + fy * D:.2f}" width="{fw * D:.2f}" height="{0.016 * D:.2f}"/>'
                     for fy, fx, fw in DASHES)
    group = f'<g mask="url(#mcut)">{"".join(body)}</g>{dashes}'
    return "\n    ".join(defs), group


def lean_metrics(path):
    """(x das costas, y do chao) da arte encostada, em fracao da largura/altura.
    Costas = borda direita mediana entre 35% e 80% da altura (ignora a mao no chao)."""
    a = np.asarray(Image.open(path).convert("RGBA"))[..., 3]
    h, w = a.shape
    rights = [np.nonzero(a[y] > 128)[0].max() for y in range(int(h * 0.35), int(h * 0.8)) if (a[y] > 128).any()]
    rows = np.nonzero((a > 128).any(axis=1))[0]
    return float(np.median(rights)) / w, (rows.max() + 1) / h


def figure_glitch(data, fx, fy, fw, fh):
    """Benimaru com o MESMO glitch do nome (mesmo relogio KT): copias rosa/ambar que se
    separam, faixas horizontais deslocadas e piscada. Fora da rajada, imagem limpa."""
    bands = [  # (y em fracao da altura nos estados s1,s2,s3 | altura | dx em s1,s2,s3)
        ((0.46, 0.27, 0.62), 0.06, (-14, 9, -11)),
        ((0.22, 0.56, 0.36), 0.04, (10, -12, 7)),
    ]
    pad = 30
    defs = [
        f'<image id="beni" href="data:image/png;base64,{data}" x="{fx:.1f}" y="{fy:.1f}" width="{fw:.1f}" height="{fh:.1f}" preserveAspectRatio="none"/>',
        f'<filter id="tintPink"><feColorMatrix type="matrix" values="{tint(P["pink"], round(0.9 * P["pink_op"] / 0.85, 2))}"/></filter>',
        f'<filter id="tintAmber"><feColorMatrix type="matrix" values="{tint(P["amber"], round(0.9 * P["amber_op"] / 0.85, 2))}"/></filter>',
    ]
    on = burst(0, 1, 1, 1)
    holes, slices = [], []
    for i, (ys, hf, dxs) in enumerate(bands):
        yv = [f"{fy + f * fh:.1f}" for f in burst(ys[0], *ys)]
        rect = f'x="{fx - pad:.1f}" y="{yv[0]}" width="{fw + 2 * pad:.1f}" height="{hf * fh:.1f}"'
        defs.append(f'<clipPath id="fslice{i}"><rect {rect}>{anim("y", yv)}</rect></clipPath>')
        holes.append(f'<rect {rect} fill="#000" opacity="0">{anim("y", yv)}{anim("opacity", on)}</rect>')
        moves = burst((0, 0), *[(d, 0) for d in dxs])
        slices.append(f'<g clip-path="url(#fslice{i})"><g id="fBand{i}" opacity="0">{anim("opacity", on)}'
                      f'<use href="#beni">{anim_move(moves)}</use></g></g>')
    box = f'x="{fx - pad:.1f}" y="{fy - pad:.1f}" width="{fw + 2 * pad:.1f}" height="{fh + 2 * pad:.1f}"'
    defs.append(f'<mask id="fmask" maskUnits="userSpaceOnUse" {box}><rect {box} fill="#fff"/>{"".join(holes)}</mask>')
    pink = anim_move(burst((0, 0), (-10, 2), (6, -2), (-8, 1)))
    amber = anim_move(burst((0, 0), (10, -2), (-7, 2), (8, 0)))
    flick = anim("opacity", [1, 0.82, 1, 0.88, 1, 1], FLICK_KT)
    body = (
        f'<use id="fPink" href="#beni" filter="url(#tintPink)">{pink}</use>\n    '
        f'<use href="#beni" filter="url(#tintAmber)">{amber}</use>\n    '
        f'<g mask="url(#fmask)"><g>{flick}<use href="#beni" filter="url(#figShadow)"/></g></g>\n    '
        + "\n    ".join(slices)
    )
    return "\n    ".join(defs), body


def embers(H, n=26, seed=7):
    rnd = random.Random(seed)
    colors = list(P["embers"])
    out = []
    for _ in range(n):
        x = rnd.uniform(40, W - 40)
        y0 = rnd.uniform(H - 40, H + 10)
        rise = rnd.uniform(160, 320)
        r = rnd.uniform(1.2, 3.2)
        dur = rnd.uniform(3.5, 7.5)
        beg = -rnd.uniform(0, dur)
        drift = rnd.uniform(-30, 30)
        c = rnd.choice(colors)
        out.append(
            f'<circle cx="{x:.1f}" cy="{y0:.1f}" r="{r:.1f}" fill="{c}" filter="url(#emberGlow)">'
            f'<animate attributeName="cy" from="{y0:.1f}" to="{y0 - rise:.1f}" dur="{dur:.2f}s" begin="{beg:.2f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="cx" from="{x:.1f}" to="{x + drift:.1f}" dur="{dur:.2f}s" begin="{beg:.2f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;1;0.8;0" dur="{dur:.2f}s" begin="{beg:.2f}s" repeatCount="indefinite"/>'
            f"</circle>"
        )
    return "\n    ".join(out)


def build(args):
    font = TTFont(args.font)
    use_fig = not args.no_figure and Path(args.figure).exists()

    name_w, cap_h = name_metrics(font)
    D = cap_h * args.logo_scale
    nx = (W - name_w) / 2

    # vertical: nome -> subtitulo -> logo centralizada, com o Benimaru encostado a esquerda dela
    baseline = TOP_MARGIN + cap_h
    cap_top = baseline - cap_h
    tag_y = baseline + TAG_GAP
    logo_top = tag_y + LOGO_TOP_GAP
    logo_bot = logo_top + D
    lx = W / 2 - D / 2

    d, _, _ = text_path(font, NAME, NAME_SIZE, nx, baseline, TRACKING)
    mark_defs, mark_body = mark_svg(lx, logo_top, D)

    fig = fig_defs = ""
    if use_fig:
        fh = D * args.fig_ratio
        im = Image.open(args.figure)
        fw = fh * im.width / im.height
        back, ground = lean_metrics(args.figure)
        # costas encostadas na borda esquerda da logo; chao = base da logo
        fx = (lx + LEAN_OVERLAP * D) - back * fw
        fy = logo_bot - ground * fh
        data = base64.b64encode(Path(args.figure).read_bytes()).decode()
        if args.no_fig_glitch:
            fig = (f'<image href="data:image/png;base64,{data}" x="{fx:.1f}" y="{fy:.1f}" '
                   f'width="{fw:.1f}" height="{fh:.1f}" preserveAspectRatio="none" filter="url(#figShadow)"/>')
        else:
            fig_defs, fig = figure_glitch(data, fx, fy, fw, fh)
    H = round(logo_bot + BOTTOM_MARGIN)
    # faixas glitch (uma no nome, uma na logo): copia deslocada COM o mesmo degrade
    on = burst(0, 1, 1, 1)
    slice_clip = slice_holes = ""
    for y0, size, fr, hf in ((cap_top, cap_h, (0.55, 0.18, 0.72), 0.17), (logo_top, D, (0.6, 0.3, 0.78), 0.11)):
        ys = [f"{y0 + f * size:.0f}" for f in burst(fr[0], *fr)]
        rect = f'x="0" y="{ys[0]}" width="{W}" height="{hf * size:.0f}"'
        slice_clip += f'<rect {rect}>{anim("y", ys)}</rect>'
        slice_holes += f'<rect {rect} fill="#000" opacity="0">{anim("y", ys)}{anim("opacity", on)}</rect>'
    word_slice = (f'<g clip-path="url(#slice)"><g id="sliceN" opacity="0">{anim("opacity", on)}'
                  f'<g>{anim_move(burst((0, 0), (-22, 0), (14, 0), (-16, 0)))}'
                  f'<use href="#namew" fill="url(#hot)"/><use href="#markw" fill="url(#hotLogo)"/></g></g></g>')

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{NAME}: {TAGLINE.replace('  ', ' ')}">
  <title>{NAME}</title>
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="{P['bg0']}"/>
      <stop offset="1" stop-color="{P['bg1']}"/>
    </linearGradient>
    <radialGradient id="fireGlow" cx="0.5" cy="1" r="0.75">
      <stop offset="0" stop-color="{P['glow0']}" stop-opacity="{P['glow0_op']}"/>
      <stop offset="0.45" stop-color="{P['glow1']}" stop-opacity="{P['glow1_op']}"/>
      <stop offset="1" stop-color="{P['glow1']}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="hot" x1="0" y1="{cap_top:.0f}" x2="0" y2="{baseline:.0f}" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="{P['hot'][0]}"/>
      <stop offset="0.55" stop-color="{P['hot'][1]}"/>
      <stop offset="1" stop-color="{P['hot'][2]}"/>
    </linearGradient>
    <linearGradient id="hotLogo" href="#hot" y1="{logo_top:.0f}" y2="{logo_bot:.0f}"/>
    <pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse">
      <rect width="4" height="1" fill="#ffffff" fill-opacity="0.035"/>
    </pattern>
    <filter id="glow" x="-10%" y="-30%" width="120%" height="160%">
      <feGaussianBlur stdDeviation="9" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <filter id="emberGlow" x="-200%" y="-200%" width="500%" height="500%">
      <feGaussianBlur stdDeviation="1.6"/>
    </filter>
    <filter id="figShadow" x="-20%" y="-20%" width="140%" height="140%">
      <feDropShadow dx="0" dy="6" stdDeviation="6" flood-color="#000" flood-opacity="0.6"/>
    </filter>
    <clipPath id="card"><rect width="{W}" height="{H}" rx="22"/></clipPath>
    <clipPath id="slice">{slice_clip}</clipPath>
    <mask id="wmask" maskUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{H}">
      <rect width="{W}" height="{H}" fill="#fff"/>
      {slice_holes}
    </mask>
    {mark_defs}
    {fig_defs}
    <path id="namew" d="{d}"/>
    <g id="markw">
      {mark_body}
    </g>
    <g id="word"><use href="#namew"/><use href="#markw"/></g>
  </defs>

  <style>
    .tag   {{ font: 600 19px 'JetBrains Mono','Fira Code','Cascadia Code',Consolas,'Courier New',monospace; letter-spacing: 3px; fill: {P['soft']}; }}
    .cursor {{ animation: blink 1s infinite steps(1); }}
    @keyframes blink {{ 0% {{ opacity: 1 }} 50% {{ opacity: 0 }} }}
    @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
  </style>

  <g clip-path="url(#card)">
    <rect width="{W}" height="{H}" fill="url(#bg)"/>
    <rect width="{W}" height="{H}" fill="url(#fireGlow)"/>
    {embers(H)}

    <!-- nome + logo: camadas glitch -->
    <g style="mix-blend-mode: screen">
      <use id="rgbPinkN" href="#word" fill="{P['pink']}" fill-opacity="{P['pink_op']}" transform="translate(-4 0)">{anim_move(burst((-4, 0), (-13, 2), (7, -3), (-9, 1)))}</use>
      <use href="#word" fill="{P['amber']}" fill-opacity="{P['amber_op']}" transform="translate(4 0)">{anim_move(burst((4, 0), (12, -2), (-8, 2), (10, 0)))}</use>
    </g>
    <use href="#word" fill="{P['glowfill']}" opacity="{P['glowfill_op']}" filter="url(#glow)"/>
    <g mask="url(#wmask)"><g>{anim("opacity", [1, 0.55, 1, 0.7, 1, 1], FLICK_KT)}
      <use href="#namew" fill="url(#hot)"/>
      <use href="#markw" fill="url(#hotLogo)"/>
    </g></g>
    {word_slice}

    <!-- Benimaru sentado em cima da logo -->
    {fig}

    <!-- tagline (fonte profissional) -->
    <text x="{W / 2}" y="{tag_y:.0f}" text-anchor="middle" class="tag">{TAGLINE}<tspan class="cursor" fill="{P['accent']}">_</tspan></text>

    <rect width="{W}" height="{H}" fill="url(#scan)"/>
    <rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="21" fill="none" stroke="{P['accent']}" stroke-opacity="{P['border_op']}" stroke-width="2"/>
  </g>
</svg>
"""
    out = ASSETS / "header.svg"
    out.write_text(svg, encoding="utf-8")
    print(f"ok -> {out}  ({out.stat().st_size / 1024:.0f} KB)  {W}x{H}  name x={nx:.0f} w={name_w:.0f}  logo x={lx:.0f} D={D:.0f}"
          + (f"  fig x={fx:.0f} y={fy:.0f} w={fw:.0f} h={fh:.0f} back={back:.3f}" if use_fig else ""))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--font", default=str(DEFAULT_FONT))
    ap.add_argument("--figure", default=str(DEFAULT_FIG), help="PNG transparente do Benimaru sentado")
    ap.add_argument("--no-figure", action="store_true")
    ap.add_argument("--no-fig-glitch", action="store_true", help="Benimaru sem efeito glitch")
    ap.add_argument("--logo-scale", type=float, default=1.75, help="diametro da logo / altura das letras")
    ap.add_argument("--fig-ratio", type=float, default=1.1, help="altura do Benimaru (sentado) / diametro da logo")
    build(ap.parse_args())
