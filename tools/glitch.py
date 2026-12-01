"""Relogio unico do glitch (tudo em SMIL, para todas as pecas ficarem em sincronia exata).
Ciclo de 4s; rajada de 3.44s a 3.88s em 3 estados (s1, s2, s3); fora disso, tudo parado.

So usa a biblioteca padrao: o build_stats.py importa isto dentro do GitHub Actions.
"""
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
