#!/usr/bin/env python3
"""Build a small, public-data-only GitHub project card using the standard library."""
import argparse
import json
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from xml.sax.saxutils import escape

OWNER = "Jas-sre"
PROJECTS = (
    ("smart-pdf-analyser", "Smart PDF Analyser", "Solo project"),
    ("BillShield", "BillShield", "Team project"),
    ("Jaswant", "Interactive portfolio", "Personal website"),
)
OUT = Path(__file__).resolve().parents[1] / "assets" / "metrics.svg"


def repo_list():
    # Read only the official public API. No PAT, secrets, or private activity.
    repos = []
    for page in range(1, 101):
        query = urlencode({"type": "owner", "per_page": 100, "page": page})
        req = Request(f"https://api.github.com/users/{OWNER}/repos?{query}", headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": "Jas-sre-public-profile-card",
            "X-GitHub-Api-Version": "2022-11-28",
        })
        with urlopen(req, timeout=20) as response:
            batch = json.load(response)
        if not isinstance(batch, list):
            raise ValueError("Expected public repository list")
        repos.extend(batch)
        if len(batch) < 100:
            return repos
    raise RuntimeError("Pagination limit exceeded; refusing to publish partial counts")


def public_owned(repo):
    return repo.get("private") is False and repo.get("owner", {}).get("login", "").casefold() == OWNER.casefold()


def render(items):
    repos = {r["name"].casefold(): r for r in items if public_owned(r)}
    original = [r for r in repos.values() if not r.get("fork") and not r.get("archived") and r["name"].casefold() != OWNER.casefold()]
    stars = sum(r["stargazers_count"] for r in original)
    rows = [(label, role, repos[name.casefold()].get("language") or "Not classified")
            for name, label, role in PROJECTS if name.casefold() in repos and not repos[name.casefold()].get("archived")]

    def t(x, y, value, size=16, color="#f9f7ee", weight=400):
        return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{color}">{escape(str(value))}</text>'

    height = 182 + max(1, len(rows)) * 40
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="900" height="{height}" viewBox="0 0 900 {height}" role="img" aria-labelledby="title desc">',
        '<title id="title">Jaswant Sreram — Public project metrics</title>',
        '<desc id="desc">Active original public repo count, total stars across those repos, and primary languages of selected public projects. No private activity is included.</desc>',
        f'<rect x="1" y="1" width="898" height="{height-2}" rx="18" fill="#151c1d" stroke="#a5d3af" stroke-opacity=".35"/>',
        '<g font-family="system-ui, Arial, sans-serif">',
        t(28, 38, "PUBLIC PROJECT METRICS", 16, "#a5d3af", 700),
        t(28, 85, len(original), 42, weight=700),
        t(28, 110, "Active original public repositories", 16, "#a5d3af"),
        t(520, 85, stars, 42, weight=700),
        t(520, 110, "Stars across those repositories", 16, "#a5d3af"),
        '<path d="M28 131 H872" stroke="#a5d3af" stroke-opacity=".28"/>',
    ]
    for i, (label, role, language) in enumerate(rows):
        y = 159 + i * 40
        parts.extend([t(28, y, label, 18, weight=600), t(310, y, role, 16, "#a5d3af"), t(680, y, language, 16)])
    if not rows:
        parts.append(t(28, 159, "No selected public projects available", 16))
    parts.extend([t(28, height-16, "Public GitHub API · repository language, not proficiency · automatic refresh", 13, "#a5d3af"), "</g></svg>"])
    return "\n".join(parts) + "\n"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, help="Local JSON fixture, for tests only")
    parser.add_argument("--output", type=Path, default=OUT)
    args = parser.parse_args()
    if args.input and args.output.resolve() == OUT.resolve():
        parser.error("Fixture data must not be written to the live metrics file")
    items = json.loads(args.input.read_text(encoding="utf-8")) if args.input else repo_list()
    if not isinstance(items, list):
        raise ValueError("Expected list of repository objects")
    svg = render(items)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    temp = args.output.with_suffix(".svg.tmp")
    temp.write_text(svg, encoding="utf-8")
    temp.replace(args.output)


if __name__ == "__main__":
    main()
