"""Paletas de cor do perfil.

Escolha a paleta com a variavel de ambiente PALETTE (fogo | sobrio) e a pasta de saida com
OUT_DIR (padrao: raiz do projeto). O mais facil e usar o build_all.py:
  python tools/build_all.py                      # sobrio -> README.md + assets/ na raiz (publicado)
  python tools/build_all.py fogo versoes/fogo    # fogo cyber guardada em versoes/fogo
"""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

PALETTES = {
    # preto + rosa dos olhos do Benimaru + laranja de chamas
    "fogo": {
        "bg0": "#0a0a0e", "bg1": "#140a0c",
        "glow0": "#ff5a1f", "glow0_op": 0.55, "glow1": "#ff2e63", "glow1_op": 0.18, "term_glow_op": 0.22,
        "hot": ("#fff7e8", "#ffd08a", "#ff7a3d"),          # degrade do nome/logo/Loading
        "pink": "#ff2e63", "pink_op": 0.85,                # camadas glitch
        "amber": "#ff8a1f", "amber_op": 0.85,
        "glowfill": "#ff7a3d", "glowfill_op": 0.35,        # brilho desfocado atras do texto
        "accent": "#ff3d6e", "accent2": "#ff8a1f",         # bordas, cursor, prompt
        "soft": "#f3c9b8", "bright": "#fff7e8", "muted": "#8a6a72", "dim": "#5a3a42",
        "border_op": 0.25,
        "embers": ("#ffb347", "#ff7a2f", "#ff3d6e", "#ffd27a"),
        "bar": ("#ff2e63", "#ff8a1f"), "dots": "#ff7a3d",
        "title_dark": {"grad": ("#fff7e8", "#ffd08a", "#ff7a3d"), "pink": "#ff2e63", "pink_op": 0.85,
                       "amber": "#ff8a1f", "amber_op": 0.85, "line": "#ff3d6e", "bar2": "#ff8a1f"},
        "title_light": {"grad": ("#ff2e63", "#ff5a1f", "#c2410c"), "pink": "#ff2e63", "pink_op": 0.35,
                        "amber": "#ff8a1f", "amber_op": 0.35, "line": "#ff2e63", "bar2": "#ff8a1f"},
        "readme": {"b1": "ff3d6e", "b2": "ff8a1f", "blabel": "1a0f14",
                   "s_bg": "0a0a0e", "s_title": "ff3d6e", "s_text": "f3c9b8", "s_icon": "ff8a1f",
                   "s_border": "3a1a22", "s_ring": "ff3d6e",
                   "k_fire": "ff8a1f", "k_num": "fff7e8", "k_label": "ff3d6e", "k_side": "f3c9b8", "k_dates": "b38b8b",
                   "snake": "snake"},
    },
    # preto, grafite e tons de cinza; o unico ponto de cor e o proprio Benimaru
    "sobrio": {
        "bg0": "#09090b", "bg1": "#131316",
        "glow0": "#d4d4d8", "glow0_op": 0.13, "glow1": "#71717a", "glow1_op": 0.06, "term_glow_op": 0.10,
        "hot": ("#ffffff", "#e4e4e7", "#9f9fa9"),
        "pink": "#f4f4f5", "pink_op": 0.40,
        "amber": "#52525b", "amber_op": 0.90,
        "glowfill": "#a1a1aa", "glowfill_op": 0.20,
        "accent": "#e4e4e7", "accent2": "#a1a1aa",
        "soft": "#b4b4bc", "bright": "#fafafa", "muted": "#71717a", "dim": "#3f3f46",
        "border_op": 0.18,
        "embers": ("#e4e4e7", "#a1a1aa", "#71717a", "#d4d4d8"),
        "bar": ("#52525b", "#f4f4f5"), "dots": "#d4d4d8",
        "title_dark": {"grad": ("#ffffff", "#e4e4e7", "#9f9fa9"), "pink": "#f4f4f5", "pink_op": 0.40,
                       "amber": "#52525b", "amber_op": 0.90, "line": "#d4d4d8", "bar2": "#71717a"},
        "title_light": {"grad": ("#52525b", "#27272a", "#09090b"), "pink": "#a1a1aa", "pink_op": 0.50,
                        "amber": "#d4d4d8", "amber_op": 0.80, "line": "#27272a", "bar2": "#a1a1aa"},
        "readme": {"b1": "3f3f46", "b2": "27272a", "blabel": "18181b",
                   "s_bg": "09090b", "s_title": "e4e4e7", "s_text": "a1a1aa", "s_icon": "d4d4d8",
                   "s_border": "27272a", "s_ring": "e4e4e7",
                   "k_fire": "d4d4d8", "k_num": "fafafa", "k_label": "e4e4e7", "k_side": "a1a1aa", "k_dates": "71717a",
                   "snake": "snake-sobrio"},
    },
}

NAME = os.environ.get("PALETTE", "sobrio")  # a raiz (perfil publicado) usa a sobria
P = PALETTES[NAME]
OUT = ROOT / os.environ.get("OUT_DIR", ".")
ASSETS = OUT / "assets"
ASSETS.mkdir(parents=True, exist_ok=True)


def tint(hex_color, alpha=0.9):
    """Matriz do feColorMatrix que pinta a imagem inteira com uma cor (mantendo o alfa)."""
    r, g, b = (int(hex_color[i:i + 2], 16) / 255 for i in (1, 3, 5))
    return f"0 0 0 0 {r:.2f}  0 0 0 0 {g:.2f}  0 0 0 0 {b:.2f}  0 0 0 {alpha} 0"
