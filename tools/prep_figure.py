"""Remove o fundo verde (chroma key) da arte do Benimaru, recorta e reduz
para embutir no header.

Uso:
  python tools/prep_figure.py art/benimaru-retocado.png --seat-y 1250 --out assets/benimaru-sentado.png
  python tools/prep_figure.py art/benimaru-encostado-gemini.jpg --height 600 --out assets/benimaru-encostado.png
    --seat-y: altura (px, na imagem original) da beirada da mureta, onde
              ficam as palmas das mãos (só para a arte sentada).
"""
import argparse
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent


def chroma(img):
    a = np.asarray(img.convert("RGB")).astype(float)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    # cor do fundo = mediana dos cantos
    corners = np.concatenate([a[:20, :20].reshape(-1, 3), a[:20, -20:].reshape(-1, 3)])
    bg = np.median(corners, axis=0)
    green = g - np.maximum(r, b)
    full = bg[1] - max(bg[0], bg[2])
    alpha = np.clip(1 - (green - 12) / (full - 30), 0, 1)
    alpha[alpha < 0.04] = 0
    # "des-mistura" o verde das bordas: c = (px - (1-a)*bg) / a
    al = np.maximum(alpha, 1e-3)[..., None]
    rgb = np.clip((a - (1 - al) * bg) / al, 0, 255)
    # despill final: nenhum pixel do personagem deve puxar pro verde
    rgb[..., 1] = np.minimum(rgb[..., 1], np.maximum(rgb[..., 0], rgb[..., 2]) + 6)
    out = np.dstack([rgb, alpha * 255]).astype(np.uint8)
    return Image.fromarray(out, "RGBA")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("--seat-y", type=float, help="opcional: altura do assento na imagem original")
    ap.add_argument("--height", type=int, default=760, help="altura final do PNG")
    ap.add_argument("--out", default="assets/benimaru-sentado.png", help="arquivo de saida (relativo a raiz)")
    args = ap.parse_args()

    rgba = chroma(Image.open(args.src))
    bbox = rgba.getchannel("A").point(lambda v: 255 if v > 25 else 0).getbbox()
    pad = 4
    x0, y0 = max(bbox[0] - pad, 0), max(bbox[1] - pad, 0)
    x1, y1 = min(bbox[2] + pad, rgba.width), min(bbox[3] + pad, rgba.height)
    crop = rgba.crop((x0, y0, x1, y1))

    w = round(crop.width * args.height / crop.height)
    small = crop.resize((w, args.height), Image.LANCZOS)
    out = ROOT / args.out
    small.save(out, optimize=True)
    print(f"ok -> {out}  {w}x{args.height}  {out.stat().st_size / 1024:.0f} KB  aspect={w / args.height:.4f}")
    if args.seat_y is not None:
        seat = (args.seat_y - y0) / crop.height
        print(f"seat={seat:.4f}  (use --fig-seat {seat:.3f})")


if __name__ == "__main__":
    main()
