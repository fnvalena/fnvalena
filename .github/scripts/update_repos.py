"""Actualiza el bloque de últimos repositorios del README."""
import json
import os
import re
import sys
import urllib.request
from datetime import datetime

USER = "fnvalena"
LIMIT = 6
START = "<!--LATEST_REPOS:START-->"
END = "<!--LATEST_REPOS:END-->"
MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]


def fetch_repos():
    url = f"https://api.github.com/users/{USER}/repos?per_page=100&sort=pushed&type=owner"
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json"})
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req) as resp:
        return json.load(resp)


def build_block(repos):
    repos = [r for r in repos if not r["fork"] and not r["private"] and r["name"] != USER]
    repos = repos[:LIMIT]
    lines = ["| Repositorio | Descripción | Lenguaje | Actualizado |", "|---|---|---|---|"]
    for r in repos:
        fecha = datetime.strptime(r["pushed_at"][:10], "%Y-%m-%d")
        desc = (r.get("description") or "—").replace("|", "/")
        lenguaje = r.get("language") or "—"
        nombre = f"[**{r['name']}**]({r['html_url']})"
        if r.get("homepage"):
            nombre += f" · [demo]({r['homepage']})"
        lines.append(f"| {nombre} | {desc} | {lenguaje} | {fecha.day} {MESES[fecha.month - 1]} {fecha.year} |")
    return "\n".join(lines)


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "README.md"
    repos = json.load(open(sys.argv[2])) if len(sys.argv) > 2 else fetch_repos()
    readme = open(path, encoding="utf-8").read()
    block = f"{START}\n{build_block(repos)}\n{END}"
    nuevo = re.sub(re.escape(START) + ".*?" + re.escape(END), lambda _: block, readme, flags=re.S)
    open(path, "w", encoding="utf-8").write(nuevo)


if __name__ == "__main__":
    main()
