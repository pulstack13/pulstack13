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
OUTPUT_DIR = Path("dist/fish")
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
    badge_width = min(max(136, len(name) * 6.6 + 24), 660)
    left_edge = 18
    right_edge = WIDTH - 18 - 48 - badge_width
    start_x, end_x = (left_edge, right_edge) if direction > 0 else (right_edge, left_edge)
    duration = 11 + (seed >> 5) % 12
    delay = (seed >> 16) % duration
    sway = 1 + (seed >> 25) % 3
    start_y, end_y = 24, 24 - sway
    flip = 'translate(42 0) scale(-1 1)' if direction < 0 else ''
    fish_transform = f' transform="{flip}"' if flip else ""
    safe_name = html.escape(name)
    safe_description = html.escape(repo.get("description") or name)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-labelledby="title description">
<title id="title">{safe_name} swimming in the project aquarium</title>
<desc id="description">Tap this fish to open the {safe_name} GitHub repository. {safe_description}</desc>
<defs>
  <linearGradient id="water" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#071927"/><stop offset=".55" stop-color="#0b2637"/><stop offset="1" stop-color="#12384a"/></linearGradient>
  <linearGradient id="fish" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#ffffff" stop-opacity=".35"/><stop offset=".48" stop-color="{color}"/><stop offset="1" stop-color="{color}" stop-opacity=".72"/></linearGradient>
  <radialGradient id="shine"><stop stop-color="#b8f6f5" stop-opacity=".18"/><stop offset="1" stop-color="#b8f6f5" stop-opacity="0"/></radialGradient>
</defs>
<rect x="3" y="2" width="874" height="44" rx="15" fill="url(#water)" stroke="#76c5d1" stroke-opacity=".18"/>
<ellipse cx="770" cy="15" rx="95" ry="31" fill="url(#shine)"/>
<path d="M12 8 Q210 4 390 8 T760 8 T868 8" fill="none" stroke="#7de3e0" stroke-opacity=".13" stroke-width="1.2"/>
<path d="M12 42 Q210 38 390 42 T760 42 T868 42" fill="none" stroke="#7de3e0" stroke-opacity=".10" stroke-width="1"/>
<g fill="#b7f4ff" opacity=".35">
  <circle cx="{90 + seed % 90}" cy="37" r="1.5"><animate attributeName="cy" values="37;8;37" dur="{5 + seed % 4}s" begin="-{delay}s" repeatCount="indefinite"/></circle>
  <circle cx="{690 + seed % 110}" cy="38" r="1"><animate attributeName="cy" values="38;10;38" dur="{6 + seed % 5}s" begin="-{delay + 2}s" repeatCount="indefinite"/></circle>
</g>
<g transform="translate({start_x} {start_y})">
  <animateTransform attributeName="transform" type="translate" values="{start_x} {start_y};{end_x} {end_y}" dur="{duration}s" begin="-{delay}s" repeatCount="indefinite"/>
  <rect x="48" y="-13" width="{badge_width}" height="26" rx="13" fill="#061521" fill-opacity=".78" stroke="{color}" stroke-opacity=".38"/>
  <circle cx="59" cy="0" r="2" fill="{color}" opacity=".9"/>
  <text x="68" y="3.8" fill="#e9f8fc" font-family="ui-monospace, SFMono-Regular, Consolas, monospace" font-size="10.5" letter-spacing=".1">{safe_name}</text>
  <g{fish_transform}>
    <path d="M18 0 L5 -10 L7 10 Z" fill="url(#fish)" stroke="{color}" stroke-opacity=".6" stroke-width=".8">
      <animateTransform attributeName="transform" type="rotate" values="0 18 0;13 18 0;0 18 0;-11 18 0;0 18 0" dur=".8s" repeatCount="indefinite"/>
    </path>
    <path d="M18 -6 Q20 -12 26 -7" fill="{color}" opacity=".82"/>
    <path d="M18 6 Q22 12 27 7" fill="{color}" opacity=".68"/>
    <ellipse cx="23" cy="0" rx="14" ry="8.5" fill="url(#fish)" stroke="{color}" stroke-opacity=".55" stroke-width=".8"/>
    <path d="M18 -4 Q24 -8 31 -4" fill="none" stroke="#ffffff" stroke-opacity=".62" stroke-width="1.3" stroke-linecap="round"/>
    <path d="M24 -5 Q29 0 24 5" fill="none" stroke="#073047" stroke-opacity=".6" stroke-width="1.1"/>
    <circle cx="32" cy="-2" r="1.8" fill="#f8fafc"/>
    <circle cx="32.4" cy="-2" r=".8" fill="#062033"/>
  </g>
</g>
</svg>'''


def update_readme(repositories):
    items = []
    for index, repo in enumerate(repositories):
        name = repo["name"]
        filename = quote(name, safe="-._") + ".svg"
        image_url = f"https://raw.githubusercontent.com/{USERNAME}/{PROFILE_REPO}/output/fish/{filename}"
        repo_url = repo.get("html_url") or f"https://github.com/{USERNAME}/{quote(name, safe='-._')}"
        items.append(
            f'<a href="{html.escape(repo_url, quote=True)}" title="Open {html.escape(name, quote=True)}">'
            f'<img src="{html.escape(image_url, quote=True)}" width="100%" alt="Tap the swimming {html.escape(name, quote=True)} fish to open its repository"></a>'
        )
    aquarium = "<br />\n".join(items)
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
