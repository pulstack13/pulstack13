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
OUTPUT_DIR = Path("dist/aquarium-v2")
README = Path("README.md")
START_MARKER = "<!-- AQUARIUM_FISHES_START -->"
END_MARKER = "<!-- AQUARIUM_FISHES_END -->"
PALETTE = ["#5eead4", "#7dd3fc", "#c4b5fd", "#f9a8d4", "#fde68a", "#86efac", "#fdba74", "#a5b4fc", "#67e8f9", "#fca5a5", "#bef264", "#d8b4fe"]
WIDTH = 880
HEIGHT = 48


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


def render_fish(repo, color, direction):
    name = repo["name"]
    seed = int.from_bytes(hashlib.sha256(name.encode("utf-8")).digest()[:4], "big")
    label = {
        "HomeMonitor-Agent-orchestrated-Monitor-Windows-Linux-Android-Devices-vitals-from-One-Dashboard": "HomeMonitor",
        "Closed-Per-App-Network-Kill-Switch-.NET-8-WFP-Toolkit": "Network Kill Switch",
        "Debian-Based-Server-from-amzn-fire-stick-PRroot-termux": "Fire Stick Debian",
        "GhostRelay-Hidden-communication-middleware": "GhostRelay",
        "ADOS-SMOKES": "ADOS SMOKES",
    }.get(name, name if len(name) <= 24 else name[:21] + "…")
    label_width = len(label) * 6.3
    left_edge = 22
    right_edge = WIDTH - 28 - 58 - label_width
    start_x, end_x = (left_edge, right_edge) if direction > 0 else (right_edge, left_edge)
    duration = 11 + (seed >> 5) % 12
    delay = (seed >> 16) % duration
    sway = 2 + (seed >> 25) % 3
    start_y, end_y = 24, 24 - sway
    flip = 'translate(42 0) scale(-1 1)' if direction < 0 else ''
    fish_transform = f' transform="{flip}"' if flip else ""
    safe_name = html.escape(name)
    safe_label = html.escape(label)
    safe_description = html.escape(repo.get("description") or name)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-labelledby="title description">
<title id="title">{safe_name} swimming in the project aquarium</title>
<desc id="description">Tap this fish to open the {safe_name} GitHub repository. {safe_description}</desc>
<defs>
  <linearGradient id="water" x1="0" y1="0" x2="1" y2="0"><stop stop-color="#0d1117"/><stop offset=".32" stop-color="#092333"/><stop offset=".7" stop-color="#0a2635"/><stop offset="1" stop-color="#0d1117"/></linearGradient>
  <linearGradient id="fishBody" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#fff" stop-opacity=".42"/><stop offset=".4" stop-color="{color}"/><stop offset="1" stop-color="{color}" stop-opacity=".78"/></linearGradient>
  <filter id="glow" x="-40%" y="-70%" width="180%" height="240%"><feGaussianBlur stdDeviation="3" result="blur"/><feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
</defs>
<rect width="{WIDTH}" height="{HEIGHT}" fill="url(#water)" opacity=".56"/>
<path d="M0 8 Q190 3 370 8 T730 8 T880 8" fill="none" stroke="#2c7180" stroke-opacity=".24" stroke-width="1.4"/>
<path d="M0 42 Q190 38 370 42 T730 42 T880 42" fill="none" stroke="#2c7180" stroke-opacity=".18" stroke-width="1.2"/>
<path d="M16 0 V48 M864 0 V48" stroke="#4dd0c1" stroke-opacity=".15" stroke-width="1"/>
<circle cx="{110 + seed % 120}" cy="{31 + seed % 8}" r="1.4" fill="#8be9f5" opacity=".46"><animate attributeName="cy" values="35;7;35" dur="{5 + seed % 5}s" begin="-{delay}s" repeatCount="indefinite"/></circle>
<circle cx="{630 + seed % 170}" cy="{32 + seed % 8}" r="1" fill="#8be9f5" opacity=".38"><animate attributeName="cy" values="38;11;38" dur="{7 + seed % 4}s" begin="-{delay + 2}s" repeatCount="indefinite"/></circle>
<g transform="translate({start_x} {start_y})">
  <animateTransform attributeName="transform" type="translate" values="{start_x} {start_y};{end_x} {end_y}" dur="{duration}s" begin="-{delay}s" repeatCount="indefinite"/>
  <circle cx="50" cy="0" r="2.2" fill="{color}" opacity=".9"/>
  <text x="59" y="4" fill="#e5f6fa" stroke="#0d1117" stroke-width="2.5" paint-order="stroke" font-family="ui-monospace, SFMono-Regular, Consolas, monospace" font-size="12" letter-spacing=".1">{safe_label}</text>
  <g{fish_transform} filter="url(#glow)">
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
</g>
</svg>'''


def update_readme(repositories):
    items = []
    for index, repo in enumerate(repositories):
        name = repo["name"]
        filename = quote(name, safe="-._") + ".svg"
        image_url = f"https://raw.githubusercontent.com/{USERNAME}/{PROFILE_REPO}/output/aquarium-v2/{filename}"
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
            render_fish(repo, PALETTE[index % len(PALETTE)], directions[name]),
            encoding="utf-8",
        )

    update_readme(repositories)


if __name__ == "__main__":
    main()
