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
CORTAS = {
    "borjita": "Una enciclopedia interactiva que crece junto a un niño, desde sus primeros años hasta el liceo. <br><sub><i>\"No te conozco, pero te sueño.\"</i></sub>",
    "unsplash-collection": "Colecciones de imágenes de Unsplash.",
    "notecode": "App para compartir código con un link único.",
    "flip-the-coin": "Juego para lanzar una moneda.",
    "mantenedor-calificaciones-nuam": "Mantenedor de calificaciones tributarias.",
    "IoTSolutions": "App Android para una bodega inteligente.",
    "ecoenergy-fase1-ti3041": "Monitoreo de consumo energético.",
    "typing-speed-test": "Test de velocidad de escritura.",
}
MAX_DESC = 70


def corta(r):
    if r["name"] in CORTAS:
        return CORTAS[r["name"]]
    d = (r.get("description") or "—").replace("|", "/")
    d = d.split(". ")[0].split(":")[0].strip()
    return d if len(d) <= MAX_DESC else d[:MAX_DESC].rsplit(" ", 1)[0] + "…"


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
    fijos = [r for r in repos if r["name"] == "borjita"]
    repos = (fijos + [r for r in repos if r["name"] != "borjita"])[:LIMIT]
    lines = ["| Repositorio | Descripción | Lenguaje | Actualizado |", "|---|---|---|---|"]
    for r in repos:
        fecha = datetime.strptime(r["pushed_at"][:10], "%Y-%m-%d")
        lenguaje = r.get("language") or "—"
        nombre = f"[**{r['name']}**]({r['html_url']})"
        if r.get("homepage"):
            nombre += f" · [demo]({r['homepage']})"
        lines.append(f"| {nombre} | {corta(r)} | {lenguaje} | {fecha.day} {MESES[fecha.month - 1]} {fecha.year} |")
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
