"""Gera os dois cards de estatisticas (GitHub Stats e linguagens) com dados da API do GitHub,
um par por paleta: stats-sobrio.svg, langs-sobrio.svg, stats-fogo.svg e langs-fogo.svg.

Roda todo dia no GitHub Actions (.github/workflows/snake.yml), que publica os SVGs no branch
"output"; por isso so usa a biblioteca padrao do Python. So entram dados publicos, para o
resultado ser o mesmo no Actions e no computador. Se a API falhar, o script para com erro e o
branch "output" fica com os cards do dia anterior.

Uso:  GITHUB_TOKEN=... python tools/build_stats.py dist
"""
import json
import os
import sys
import urllib.parse
import urllib.request
from html import escape
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glitch import anim_move, burst  # noqa: E402
from palette import PALETTES  # noqa: E402

USER = "PedroAHB"
TOP_LANGS = 6

W, H, PAD = 600, 304, 32
FONT = "'JetBrains Mono','Fira Code','Cascadia Code',Consolas,'Courier New',monospace"

QUERY = """
query($login: String!, $prs: String!) {
  user(login: $login) {
    contributionsCollection { contributionCalendar {
      totalContributions weeks { contributionDays { contributionCount } } } }
    # shortcut: le so os primeiros 100 repositorios publicos; paginar se passar disso
    repositories(first: 100, ownerAffiliations: OWNER, privacy: PUBLIC) {
      totalCount
      nodes { isFork stargazerCount
        languages(first: 20, orderBy: {field: SIZE, direction: DESC}) { edges { size node { name } } } } }
  }
  prs: search(type: ISSUE, query: $prs) { issueCount }
}"""


# --- dados ----------------------------------------------------------------------------------

def request(url, body=None):
    req = urllib.request.Request(url, data=json.dumps(body).encode() if body else None, headers={
        "Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}",
        "Accept": "application/vnd.github+json",
        "User-Agent": "profile-readme-stats",
    })
    with urllib.request.urlopen(req, timeout=30) as res:
        return json.load(res)


def fetch():
    res = request("https://api.github.com/graphql", {
        "query": QUERY, "variables": {"login": USER, "prs": f"author:{USER} is:pr is:public"}})
    if res.get("errors"):
        raise SystemExit(f"erro na API do GitHub: {res['errors']}")
    q = urllib.parse.quote(f"author:{USER} is:public")
    commits = request(f"https://api.github.com/search/commits?q={q}&per_page=1")
    if commits["incomplete_results"]:
        raise SystemExit("a busca de commits voltou incompleta; rode de novo")

    user = res["data"]["user"]
    repos = user["repositories"]
    calendar = user["contributionsCollection"]["contributionCalendar"]
    sizes = {}
    for repo in repos["nodes"]:
        if not repo["isFork"]:
            for e in repo["languages"]["edges"]:
                sizes[e["node"]["name"]] = sizes.get(e["node"]["name"], 0) + e["size"]
    total = sum(sizes.values()) or 1
    return {
        "contributions": calendar["totalContributions"],
        "active_days": sum(d["contributionCount"] > 0 for w in calendar["weeks"] for d in w["contributionDays"]),
        "commits": commits["total_count"],
        "prs": res["data"]["prs"]["issueCount"],
        "repos": repos["totalCount"],
        "stars": sum(r["stargazerCount"] for r in repos["nodes"]),
        "langs": [(n, s / total) for n, s in sorted(sizes.items(), key=lambda i: -i[1])[:TOP_LANGS]],
    }


# --- desenho --------------------------------------------------------------------------------

def frame(p, title, label, body):
    """Card no mesmo estilo dos cards de projeto (build_cards.py)."""
    move_a = anim_move(burst((0, 0), (-6, 1), (4, -1), (-5, 0)))
    move_b = anim_move(burst((0, 0), (6, -1), (-4, 1), (5, 0)))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{escape(label)}">
  <title>{escape(title)}</title>
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="{p['bg0']}"/><stop offset="1" stop-color="{p['bg1']}"/>
    </linearGradient>
    <radialGradient id="glow" cx="1" cy="1" r="0.9">
      <stop offset="0" stop-color="{p['glow0']}" stop-opacity="{p['term_glow_op']}"/><stop offset="1" stop-color="{p['glow1']}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="hot" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="{p['hot'][0]}"/><stop offset="0.5" stop-color="{p['hot'][1]}"/><stop offset="1" stop-color="{p['hot'][2]}"/>
    </linearGradient>
    <pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="#fff" fill-opacity="0.03"/></pattern>
    <clipPath id="card"><rect width="{W}" height="{H}" rx="16"/></clipPath>
  </defs>
  <style>
    .n {{ font: 700 26px {FONT}; }}
    .d {{ font: 400 20px {FONT}; fill: {p['soft']}; }}
    .v {{ font: 700 20px {FONT}; fill: {p['bright']}; }}
    .big {{ font: 700 46px {FONT}; }}
    .s {{ font: 400 16px {FONT}; fill: {p['soft']}; }}
  </style>
  <g clip-path="url(#card)">
    <rect width="{W}" height="{H}" fill="url(#bg)"/>
    <rect width="{W}" height="{H}" fill="url(#glow)"/>
    <text x="{PAD}" y="54" class="n" fill="{p['pink']}" fill-opacity="{p['pink_op']}">{title}{move_a}</text>
    <text x="{PAD}" y="54" class="n" fill="{p['amber']}" fill-opacity="{p['amber_op']}">{title}{move_b}</text>
    <text x="{PAD}" y="54" class="n" fill="{p['bright']}">{title}</text>
    {body}
    <rect width="{W}" height="{H}" fill="url(#scan)"/>
    <rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="15" fill="none" stroke="{p['accent']}" stroke-opacity="{p['border_op']}" stroke-width="2"/>
  </g>
</svg>
"""


def stats_card(p, d):
    rows = [("Public commits", d["commits"]), ("Public pull requests", d["prs"]),
            ("Public repositories", d["repos"]), ("Active days (1 year)", d["active_days"])]
    if d["stars"]:
        rows.insert(0, ("Stars", d["stars"]))
    step = 168 / (len(rows) - 1)
    body = "".join(
        f'<text x="{PAD}" y="{106 + i * step:.0f}" class="d">{k}</text>'
        f'<text x="350" y="{106 + i * step:.0f}" text-anchor="end" class="v">{v:,}</text>'
        for i, (k, v) in enumerate(rows))
    # destaque: contribuicoes do ultimo ano dentro do anel, com o glitch no mesmo relogio
    cx, cy, r = 476, 152, 84
    num = f"{d['contributions']:,}"
    layers = "".join(
        f'<text x="{cx}" y="{cy + 8}" text-anchor="middle" class="big" fill="{fill}" fill-opacity="{op}">{num}{move}</text>'
        for fill, op, move in (
            (p["pink"], p["pink_op"], anim_move(burst((0, 0), (-5, 1), (4, -1), (-4, 0)))),
            (p["amber"], p["amber_op"], anim_move(burst((0, 0), (5, -1), (-4, 1), (4, 0)))),
            ("url(#hot)", 1, "")))
    body += (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="url(#hot)" stroke-width="6"/>'
             f'{layers}<text x="{cx}" y="{cy + 38}" text-anchor="middle" class="s">last year</text>'
             f'<text x="{cx}" y="274" text-anchor="middle" class="d">Contributions</text>')
    label = f"GitHub stats: {num} contributions in the last year, " + ", ".join(f"{k} {v}" for k, v in rows)
    return frame(p, "GitHub Stats", label, body)


def langs_card(p, d):
    x0, x1 = 178, 474     # trilho das barras (a escala vai de 0 a 100%)
    step = 168 / max(TOP_LANGS - 1, 1)
    body = ""
    for i, (name, share) in enumerate(d["langs"]):
        y = 106 + i * step
        w = max((x1 - x0) * share, 4)
        body += (f'<text x="{PAD}" y="{y:.0f}" class="d">{escape(name)}</text>'
                 f'<rect x="{x0}" y="{y - 12:.0f}" width="{x1 - x0}" height="10" rx="4" fill="{p["accent"]}" fill-opacity="0.08"/>'
                 f'<rect x="{x0}" y="{y - 12:.0f}" width="{w:.1f}" height="10" rx="{min(4, w / 2):.1f}" fill="{p["accent"]}"/>'
                 f'<text x="{W - PAD}" y="{y:.0f}" text-anchor="end" class="v">{share:.1%}</text>')
    label = "Most used languages in public repositories: " + ", ".join(f"{n} {s:.1%}" for n, s in d["langs"])
    return frame(p, "Top Languages", label, body)


def main():
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "dist")
    out.mkdir(parents=True, exist_ok=True)
    data = fetch()
    for name, p in PALETTES.items():
        for kind, draw in (("stats", stats_card), ("langs", langs_card)):
            (out / f"{kind}-{name}.svg").write_text(draw(p, data), encoding="utf-8", newline="\n")
    print("ok ->", out, {**data, "langs": [f"{n} {s:.1%}" for n, s in data["langs"]]})


if __name__ == "__main__":
    main()
