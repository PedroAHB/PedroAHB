"""Baixa os badges do Credly (lista CREDLY do build_readme.py) e guarda em assets/badges/
com 176 px de largura (2x os 88 px do README), em vez de o README puxar a imagem original,
que chega a 116 KB cada. Rode de novo ao adicionar um badge.

Uso:  python tools/fetch_badges.py
"""
import io
import sys
import urllib.request
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_readme import CREDLY  # noqa: E402
from palette import ROOT  # noqa: E402

SIZE = 176
OUT = ROOT / "assets" / "badges"


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for bid, img, name in CREDLY:
        req = urllib.request.Request(f"https://images.credly.com/images/{img}", headers={"User-Agent": "profile-readme"})
        with urllib.request.urlopen(req, timeout=30) as res:
            im = Image.open(io.BytesIO(res.read())).convert("RGBA")
        im = im.resize((SIZE, round(im.height * SIZE / im.width)), Image.LANCZOS)
        out = OUT / f"{bid}.png"
        im.save(out, optimize=True)
        print(f"ok -> {out.name}  {im.size[0]}x{im.size[1]}  {out.stat().st_size / 1024:.0f} KB  ({name})")


if __name__ == "__main__":
    main()
