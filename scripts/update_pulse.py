"""Generate a dependency-free profile card from public GitHub data only."""
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen
from xml.sax.saxutils import escape

USER = "MOJAMMELALI"
ROOT = Path(__file__).resolve().parents[1]


def get(path):
    headers = {"User-Agent": "rinvo-profile", "Accept": "application/vnd.github+json"}
    if os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    with urlopen(Request("https://api.github.com" + path, headers=headers), timeout=30) as response:
        return json.load(response)


def main():
    user = get(f"/users/{USER}")
    repos = []
    page = 1
    while True:
        batch = get(f"/users/{USER}/repos?type=owner&per_page=100&page={page}")
        repos.extend(repo for repo in batch if not repo["private"])
        if len(batch) < 100:
            break
        page += 1
    date = datetime.now(timezone.utc).strftime("%d %b %Y · UTC")
    values = [(user["public_repos"], "PUBLIC REPOSITORIES"),
              (user["followers"], "GITHUB FOLLOWERS"),
              (sum(repo["stargazers_count"] for repo in repos), "REPOSITORY STARS")]
    cells = []
    for i, (value, label) in enumerate(values):
        x = 40 + i * 380
        cells.append(f'<rect x="{x-15}" y="50" width="350" height="94" rx="14" fill="url(#glass)" stroke="#a6cbe0" stroke-opacity=".18"/>'
                     f'<text x="{x}" y="98" font-size="42" font-weight="700" fill="#eef5ff">{value}</text>'
                     f'<text x="{x}" y="129" font-size="13" letter-spacing="2" fill="#94aec8">{label}</text>')
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="190" viewBox="0 0 1200 190" role="img" aria-labelledby="title desc">
<title id="title">Public GitHub pulse</title><desc id="desc">{escape(', '.join(f'{v} {label.lower()}' for v, label in values))}. Updated {date}.</desc>
<defs><linearGradient id="glass" x2="1" y2="1"><stop stop-color="#bcdfff" stop-opacity=".1"/><stop offset="1" stop-color="#81e8ce" stop-opacity=".04"/></linearGradient></defs>
<rect width="1200" height="190" rx="22" fill="#091422"/>
<g font-family="Segoe UI,Arial,sans-serif"><circle cx="45" cy="29" r="4" fill="#48e5c2"/><text x="59" y="34" font-size="12" letter-spacing="2" fill="#48e5c2">PUBLIC SIGNAL</text>
{''.join(cells)}
<text x="40" y="167" font-size="12" fill="#8ca6c3">UPDATED {date} · SOURCE: GITHUB PUBLIC API</text></g></svg>'''
    (ROOT / "assets" / "pulse.svg").write_text(svg, encoding="utf-8")
    print("Public profile card updated:", date)


if __name__ == "__main__":
    main()
