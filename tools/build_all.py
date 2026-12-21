"""Gera o perfil inteiro (header, titulos, terminal, cards e README) numa paleta.

  python tools/build_all.py                          # sobrio -> raiz do projeto (o que vai pro GitHub)
  python tools/build_all.py fogo versoes/fogo        # versao fogo cyber, guardada em versoes/fogo
"""
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
STEPS = ["build_header.py", "build_titles.py", "build_terminal.py", "build_cards.py", "build_resume.py", "build_studying.py",
         "build_readme.py"]


def main():
    palette = sys.argv[1] if len(sys.argv) > 1 else "sobrio"
    out_dir = sys.argv[2] if len(sys.argv) > 2 else "."
    env = dict(os.environ, PALETTE=palette, OUT_DIR=out_dir)
    for step in STEPS:
        subprocess.run([sys.executable, str(HERE / step)], check=True, env=env)
    print(f"\npaleta '{palette}' gerada em: {out_dir}")


if __name__ == "__main__":
    main()
