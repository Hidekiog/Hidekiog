import json, os, urllib.request
from html import escape

USER = os.environ.get("GH_USER", "Hidekiog")

def api(url):
    req = urllib.request.Request(url, headers={"Authorization": "Bearer " + os.environ["GH_TOKEN"]})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)

def coletar():
    total, page = {}, 1
    while True:
        repos = api(f"https://api.github.com/users/{USER}/repos?per_page=100&type=owner&page={page}")
        for repo in repos:
            if not repo["fork"]:
                for lang, n in api(repo["languages_url"]).items():
                    total[lang] = total.get(lang, 0) + n
        if len(repos) < 100:
            return total
        page += 1

def desenhar(total):
    cores = {"Rust": "#dea584", "Python": "#5b93c4", "C#": "#9b72cf", "C++": "#f06595", "JavaScript": "#e8d44d"}
    top = sorted(total.items(), key=lambda x: -x[1])[:6]
    soma = sum(total.values()) or 1
    h = 66 + 30 * max(len(top), 1)
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="420" height="{h}" font-family="Segoe UI,Arial,sans-serif">',
         f'<rect width="420" height="{h}" rx="12" fill="#161b26"/>',
         '<text x="24" y="34" font-size="16" font-weight="600" fill="#c9d1d9">Linguagens mais usadas</text>']
    if not top:
        s.append('<text x="24" y="70" font-size="13" fill="#8b949e">Sem dados ainda</text>')
    for i, (lang, n) in enumerate(top):
        y, p = 66 + i * 30, n / soma
        s.append(f'<text x="24" y="{y}" font-size="13" fill="#c9d1d9">{escape(lang)}</text>'
                 f'<rect x="130" y="{y-9}" width="210" height="8" rx="4" fill="#2a3142"/>'
                 f'<rect x="130" y="{y-9}" width="{max(210*p, 8):.0f}" height="8" rx="4" fill="{cores.get(lang, "#8b949e")}"/>'
                 f'<text x="396" y="{y}" font-size="12" text-anchor="end" fill="#8b949e">{p:.1%}</text>')
    s.append("</svg>")
    return "".join(s)

if __name__ == "__main__":
    with open("langs.svg", "w", encoding="utf-8") as f:
        f.write(desenhar(coletar()))
