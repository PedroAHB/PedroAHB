"""Gera o README.md (na pasta OUT_DIR) com as cores da paleta escolhida nos badges e cards.
O conteudo do perfil fica todo aqui. Uso: python tools/build_readme.py  (ou build_all.py)
"""
import sys
from pathlib import Path
from string import Template

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_cards import PROJECTS, filename, variants  # noqa: E402
from build_resume import DESC, REPO  # noqa: E402
from palette import NAME, OUT, P  # noqa: E402

GH = "PedroAHB"
THM = "https://tryhackme.com/p/pedroaugusto626"
CREDLY = [  # (id do badge publico, imagem no Credly, nome); tools/fetch_badges.py baixa em assets/badges/
    ("dc0e4224-0c9b-482d-85f4-d558a650f6fc", "242902b5-f527-42ad-865e-977c9e1b5b58/image.png", "Cisco Ethical Hacker"),
    ("6ebdb725-8821-421a-8a1f-190a0cba201f", "ddcc63a4-8ee9-42ef-8a68-cb7e39cfbfef/blob", "Google Cybersecurity Professional Certificate"),
    ("513d4db8-0df6-4dbb-895c-1d8bf64dd107", "978f88dc-c247-4093-9d39-6efac3651297/image.png", "Cisco Network Technician Career Path"),
    ("4a41c097-5e20-4558-8d5d-7879ee40ae3c", "92d90000-9c96-4dbd-a37d-8c47bf338bca/blob", "Cisco Digital Safety and Security Awareness"),
    ("2b0b9b73-4db7-4fc4-a466-777871fcb870", "7bf55491-f0df-488f-84bf-4d51ada45316/blob", "Cisco Networking Academy Learn-A-Thon 2026"),
]

STACK = [  # (icone no skillicons.dev, nome); sem icone la: arquivo em assets/icons/
    ("linux", "Linux"), ("kali", "Kali Linux"), ("windows", "Windows"), ("py", "Python"), ("java", "Java"),
    ("js", "JavaScript"), ("cpp", "C++"), ("cs", "C#"), ("html", "HTML"), ("css", "CSS"), ("sql.svg", "SQL"),
    ("git", "Git"), ("github", "GitHub"), ("aws", "AWS"),
]


def title(slug, alt):
    return (f'<picture>\n<source media="(prefers-color-scheme: dark)" srcset="assets/titles/{slug}-dark.svg" />\n'
            f'<img src="assets/titles/{slug}-light.svg" width="100%" alt="{alt}" />\n</picture>')


def theme_icon(name, size=22):
    """Icone preto e branco (assets/icons/<nome>-dark|light.svg) que segue o tema do GitHub."""
    return (f'<picture><source media="(prefers-color-scheme: dark)" srcset="assets/icons/{name}-dark.svg" />'
            f'<img src="assets/icons/{name}-light.svg" width="{size}" alt="" /></picture>')


def stack_icon(icon, name):
    src = f"assets/icons/{icon}" if icon.endswith(".svg") else f"https://skillicons.dev/icons?i={icon}&theme=dark"
    return f'<img src="{src}" width="48" alt="{name}" title="{name}" />'


def project_link(i, p):
    dark, light = (variants(i) * 2)[:2]
    img = f'<img src="assets/cards/{filename(p, light)}" width="415" alt="{p["repo"]}: {p["desc"]} Highlights: {', '.join(p["tags"])}." />'
    if dark != light:
        img = (f'<picture><source media="(prefers-color-scheme: dark)" srcset="assets/cards/{filename(p, dark)}" />'
               f'{img}</picture>')
    url = p.get("url", f"https://github.com/{GH}/{p['repo']}")
    return f'<a href="{url}">{img}</a>'


TEMPLATE = Template("""<div align="center">
<img src="assets/header.svg" width="100%" alt="Pedro Hackner: Cybersecurity / Cloud Security / Ethical Hacker" />
<p>
<a href="https://www.linkedin.com/in/pedrohackner"><img src="https://img.shields.io/badge/-LinkedIn-$b1?style=for-the-badge&logo=linkedin&logoColor=white" alt="LinkedIn" /></a>
<a href="mailto:pedroaugusto626@gmail.com"><img src="https://img.shields.io/badge/-Email-$b2?style=for-the-badge&logo=gmail&logoColor=white" alt="Email" /></a>
<a href="$thm"><img src="https://img.shields.io/badge/-TryHackMe-$b1?style=for-the-badge&logo=tryhackme&logoColor=white" alt="TryHackMe" /></a>
<a href="https://www.credly.com/users/pedro-augusto-hackner-bittencourt"><img src="https://img.shields.io/badge/-Credly-$b2?style=for-the-badge&logo=credly&logoColor=white" alt="Credly" /></a>
</p>
</div>

$t_whoami

<p><picture>
<source media="(max-width: 600px)" srcset="assets/terminal-mobile.svg" />
<img src="assets/terminal.svg" width="100%" alt="$$ whoami: Pedro Hackner, Information Systems student at UFVJM (2021-2027), Brazil. Aspiring cybersecurity professional focused on cloud security and ethical hacking, with a background in systems development, process automation (n8n) and IT support. Interests: blue team, cloud security, ethical hacking, networks. Languages: Portuguese (native), English (Cambridge FCE B2), German (basic)." />
</picture></p>

$t_resume

<a href="https://github.com/$gh/$resume"><img src="assets/cards/resume.svg" width="100%" alt="$resume: $resume_desc" /></a>

$t_certs

<p align="center">
$credly
</p>

<p align="center">
<a href="$thm"><img src="https://img.shields.io/badge/TryHackMe_Path-Security_Engineer-$b1?style=for-the-badge&logo=tryhackme&logoColor=white&labelColor=$blabel" alt="TryHackMe Security Engineer path" /></a>
<a href="$thm"><img src="https://img.shields.io/badge/TryHackMe_Path-DevSecOps-$b1?style=for-the-badge&logo=tryhackme&logoColor=white&labelColor=$blabel" alt="TryHackMe DevSecOps path" /></a>
<br />
<a href="$thm"><img src="https://img.shields.io/badge/TryHackMe-Top_8%25-$b2?style=flat-square&logo=tryhackme&logoColor=white&labelColor=$blabel" alt="TryHackMe top 8%" /></a>
<a href="$thm"><img src="https://img.shields.io/badge/Level-8-$b2?style=flat-square&labelColor=$blabel" alt="TryHackMe level 8" /></a>
<a href="$thm"><img src="https://img.shields.io/badge/Rooms-47-$b2?style=flat-square&labelColor=$blabel" alt="47 rooms completed" /></a>
<a href="$thm"><img src="https://img.shields.io/badge/Badges-12-$b2?style=flat-square&labelColor=$blabel" alt="12 TryHackMe badges" /></a>
</p>

$t_stack

<p align="center">
$stack
</p>

$t_studying

<table align="center">
<tr>
<td width="50%" valign="top">

$i_cloud **Cloud Security · AWS**<br />
Securing cloud workloads: identity and access management, hardening, logging and monitoring.

</td>
<td width="50%" valign="top">

$i_blueteam **Blue Team · SOC**<br />
Threat detection, SIEM, log analysis and incident response.

</td>
</tr>
</table>

$t_stats

<p align="center">
<img src="https://raw.githubusercontent.com/$gh/$gh/output/stats-$palette.svg" width="415" alt="GitHub stats" />
<img src="https://raw.githubusercontent.com/$gh/$gh/output/langs-$palette.svg" width="415" alt="Top languages" />
</p>

<p align="center">
<img src="https://streak-stats.demolab.com?user=$gh&background=$s_bg&border=$s_border&stroke=$s_border&ring=$s_ring&fire=$k_fire&currStreakNum=$k_num&sideNums=$k_num&currStreakLabel=$k_label&sideLabels=$k_side&dates=$k_dates" alt="GitHub streak" />
</p>

<picture>
<source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/$gh/$gh/output/$snake-dark.svg" />
<img src="https://raw.githubusercontent.com/$gh/$gh/output/$snake-light.svg" width="100%" alt="Snake eating my contribution graph" />
</picture>

<p align="center">
$projects
</p>
""")


def main():
    credly = "\n".join(
        f'<a href="https://www.credly.com/badges/{bid}/public_url"><img src="assets/badges/{bid}.png" width="88" alt="{name}" /></a>'
        for bid, img, name in CREDLY)
    # largura fixa: lado a lado no desktop, um embaixo do outro no celular
    projects = "\n".join(project_link(i, p) for i, p in enumerate(PROJECTS))
    text = TEMPLATE.substitute(
        P["readme"], gh=GH, thm=THM, palette=NAME, credly=credly, projects=projects,
        stack="&nbsp;\n".join(stack_icon(*s) for s in STACK),
        i_cloud=theme_icon("cloud-security"), i_blueteam=theme_icon("blue-team"),
        t_whoami=title("whoami", "whoami"), t_resume=title("resume", "Resume"),
        resume=REPO, resume_desc=" ".join(DESC), t_certs=title("certifications", "Certifications"),
        t_stack=title("stack", "Tech Stack"), t_studying=title("studying", "Studying Now"),
        t_stats=title("stats", "GitHub Stats"))
    out = OUT / "README.md"
    out.write_text(text, encoding="utf-8", newline="\n")
    print("ok ->", out)


if __name__ == "__main__":
    main()
