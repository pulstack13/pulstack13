import hashlib
import html
import json
import os
import re
from pathlib import Path
from urllib.parse import quote
from urllib.request import Request, urlopen


USERNAME = os.environ.get("GITHUB_REPOSITORY_OWNER", "pulstack13")
PROFILE_REPO = USERNAME.lower()
API_URL = f"https://api.github.com/users/{USERNAME}/repos?per_page=100&sort=updated"
OUTPUT_DIR = Path("dist/aquarium-v5")
README = Path("README.md")
START_MARKER = "<!-- AQUARIUM_FISHES_START -->"
END_MARKER = "<!-- AQUARIUM_FISHES_END -->"
PALETTE = ["#5eead4", "#7dd3fc", "#c4b5fd", "#f9a8d4", "#fde68a", "#86efac", "#fdba74", "#a5b4fc", "#67e8f9", "#fca5a5", "#bef264", "#d8b4fe"]
WIDTH = 880
HEIGHT = 80


def get_repositories():
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "pulstack13-profile-aquarium"}
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    request = Request(API_URL, headers=headers)
    with urlopen(request, timeout=20) as response:
        repositories = json.load(response)
    repositories = [repo for repo in repositories if repo["name"].lower() != PROFILE_REPO]
    repositories.sort(key=lambda repo: repo.get("pushed_at") or "", reverse=True)
    return repositories[:12]


def render_fish(repo, color, direction, first, last):
    name = repo["name"]
    seed = int.from_bytes(hashlib.sha256(name.encode("utf-8")).digest()[:4], "big")
    label = {
        "HomeMonitor-Agent-orchestrated-Monitor-Windows-Linux-Android-Devices-vitals-from-One-Dashboard": "HomeMonitor",
        "Closed-Per-App-Network-Kill-Switch-.NET-8-WFP-Toolkit": "Network Kill Switch",
        "Debian-Based-Server-from-amzn-fire-stick-PRroot-termux": "Fire Stick Debian",
        "GhostRelay-Hidden-communication-middleware": "GhostRelay",
        "ADOS-SMOKES": "ADOS SMOKES",
    }.get(name, name if len(name) <= 24 else name[:21] + "…")
    label_width = len(label) * 9.6
    left_edge = 24
    right_edge = WIDTH - 26 - 76 - label_width
    start_x, end_x = (left_edge, right_edge) if direction > 0 else (right_edge, left_edge)
    duration = 11 + (seed >> 5) % 12
    delay = (seed >> 16) % duration
    sway = 2 + (seed >> 25) % 4
    start_y, end_y = 40, 40 - sway
    scale = 1.7 + (seed % 3) * 0.06
    flip = f'translate({43 * scale:.1f} 0) scale(-{scale:.2f} {scale:.2f})' if direction < 0 else f'scale({scale:.2f})'
    safe_name = html.escape(name)
    safe_label = html.escape(label)
    safe_description = html.escape(repo.get("description") or name)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-labelledby="title description">
<title id="title">{safe_name} swimming in the project aquarium</title>
<desc id="description">Tap this fish to open the {safe_name} GitHub repository. {safe_description}</desc>
<defs>
  <linearGradient id="fishBody" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#fff" stop-opacity=".42"/><stop offset=".4" stop-color="{color}"/><stop offset="1" stop-color="{color}" stop-opacity=".78"/></linearGradient>
  <filter id="glow" x="-40%" y="-70%" width="180%" height="240%"><feGaussianBlur stdDeviation="3" result="blur"/><feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
</defs>
<circle cx="{110 + seed % 120}" cy="70" r="2" fill="#8be9f5" opacity=".5"><animate attributeName="cy" values="70;10;70" dur="{5 + seed % 5}s" begin="-{delay}s" repeatCount="indefinite"/></circle>
<circle cx="{630 + seed % 170}" cy="74" r="1.6" fill="#8be9f5" opacity=".4"><animate attributeName="cy" values="74;14;74" dur="{7 + seed % 4}s" begin="-{delay + 2}s" repeatCount="indefinite"/></circle>
<circle cx="{300 + seed % 190}" cy="72" r="1.3" fill="#b4f4ff" opacity=".34"><animate attributeName="cy" values="72;18;72" dur="{6 + seed % 3}s" begin="-{delay + 1}s" repeatCount="indefinite"/></circle>
{'<path d="M16 72 V18 Q16 4 30 4 H850 Q864 4 864 18 V72" fill="none" stroke="#79dbe4" stroke-opacity=".34" stroke-width="1.6"/><path d="M24 14 Q220 8 430 14 T856 14" fill="none" stroke="#bcfbff" stroke-opacity=".2" stroke-width="2"/>' if first else ''}
<g transform="translate({start_x} {start_y})">
  <animateTransform attributeName="transform" type="translate" values="{start_x} {start_y};{end_x} {end_y}" dur="{duration}s" begin="-{delay}s" repeatCount="indefinite"/>
  <g transform="{flip}" filter="url(#glow)">
    <path d="M14 0 C10 -4 6 -8 2 -9 C4 -3 4 3 2 9 C7 7 11 3 14 0 Z" fill="url(#fishBody)" stroke="{color}" stroke-opacity=".62" stroke-width=".8">
      <animateTransform attributeName="transform" type="rotate" values="0 14 0;13 14 0;0 14 0;-11 14 0;0 14 0" dur=".8s" repeatCount="indefinite"/>
    </path>
    <path d="M16 -5 Q20 -12 27 -8 L25 -4 Z" fill="{color}" opacity=".8"/>
    <path d="M17 5 Q22 11 28 7 L25 4 Z" fill="{color}" opacity=".72"/>
    <path d="M12 0 C17 -7 25 -9 33 -6 C38 -4 41 -1 43 0 C40 2 37 5 32 6 C24 9 16 7 12 0 Z" fill="url(#fishBody)" stroke="{color}" stroke-opacity=".65" stroke-width=".9"/>
    <path d="M23 -4 Q27 0 23 4" fill="none" stroke="#15394a" stroke-opacity=".65" stroke-width="1.2"/>
    <path d="M21 -4 Q28 -8 35 -4" fill="none" stroke="#fff" stroke-opacity=".66" stroke-width="1.4" stroke-linecap="round"/>
    <circle cx="35" cy="-2.2" r="1.8" fill="#f8fafc"/>
    <circle cx="35.5" cy="-2.2" r=".78" fill="#071927"/>
  </g>
  <circle cx="68" cy="-10" r="2.1" fill="none" stroke="{color}" stroke-opacity=".7"/>
    <text x="82" y="6" fill="#e7f7fa" stroke="#0d1117" stroke-width="4" paint-order="stroke" font-family="ui-monospace, SFMono-Regular, Consolas, monospace" font-size="18" font-weight="600" letter-spacing=".25">{safe_label}</text>
</g>
{'<path d="M16 8 V62 Q16 76 30 76 H850 Q864 76 864 62 V8" fill="none" stroke="#79dbe4" stroke-opacity=".34" stroke-width="1.6"/><path d="M16 65 Q160 61 300 66 T580 65 T864 66" fill="none" stroke="#7de3e0" stroke-opacity=".24" stroke-width="2"/><path d="M45 78 Q37 55 49 42 Q58 32 54 24 M60 78 Q74 60 68 45 Q63 33 73 24 M828 78 Q820 57 832 42 Q839 32 835 24 M844 78 Q859 62 852 47 Q846 35 855 26" fill="none" stroke="#26a69a" stroke-width="2.5" stroke-linecap="round" stroke-opacity=".62"/>' if last else ''}
</svg>'''


def update_readme(repositories):
    items = []
    for index, repo in enumerate(repositories):
        name = repo["name"]
        filename = quote(name, safe="-._") + ".svg"
        image_url = f"https://raw.githubusercontent.com/{USERNAME}/{PROFILE_REPO}/output/aquarium-v5/{filename}"
        repo_url = repo.get("html_url") or f"https://github.com/{USERNAME}/{quote(name, safe='-._')}"
        items.append(
            f'<a href="{html.escape(repo_url, quote=True)}" title="Open {html.escape(name, quote=True)}">'
            f'<img src="{html.escape(image_url, quote=True)}" width="100%" alt="Tap the swimming {html.escape(name, quote=True)} fish to open its repository"></a>'
        )
    aquarium = "\n".join(items)
    content = README.read_text(encoding="utf-8")
    marker_pattern = re.compile(f"{re.escape(START_MARKER)}.*?{re.escape(END_MARKER)}", re.DOTALL)
    replacement = f"{START_MARKER}\n{aquarium}\n{END_MARKER}"
    updated, count = marker_pattern.subn(replacement, content, count=1)
    if count != 1:
        raise RuntimeError("README aquarium markers are missing or duplicated")
    README.write_text(updated, encoding="utf-8")


def main():
    repositories = get_repositories()
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    direction_order = sorted(repositories, key=lambda repo: hashlib.sha256(repo["name"].encode("utf-8")).digest())
    directions = {repo["name"]: (1 if index % 2 == 0 else -1) for index, repo in enumerate(direction_order)}

    for index, repo in enumerate(repositories):
        name = repo["name"]
        filename = quote(name, safe="-._") + ".svg"
        OUTPUT_DIR.joinpath(filename).write_text(
            render_fish(repo, PALETTE[index % len(PALETTE)], directions[name], index == 0, index == len(repositories) - 1),
            encoding="utf-8",
        )

    update_readme(repositories)


if __name__ == "__main__":
    main()
