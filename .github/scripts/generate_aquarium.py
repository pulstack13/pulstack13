import html
import json
import os
from pathlib import Path
from urllib.request import Request, urlopen


USERNAME = os.environ.get("GITHUB_REPOSITORY_OWNER", "pulstack13")
PROFILE_REPO = USERNAME.lower()
API_URL = f"https://api.github.com/users/{USERNAME}/repos?per_page=100&sort=updated"
OUTPUT = Path("dist/aquarium.svg")
PALETTE = ["#5eead4", "#7dd3fc", "#c4b5fd", "#f9a8d4", "#fde68a", "#86efac", "#fdba74", "#a5b4fc", "#67e8f9", "#fca5a5", "#bef264", "#d8b4fe"]


def get_repositories():
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "pulstack13-profile-aquarium"}
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    request = Request(API_URL, headers=headers)
    with urlopen(request, timeout=20) as response:
        repositories = json.load(response)
    return [repo for repo in repositories if repo["name"].lower() != PROFILE_REPO]


def fish(repo, index, y):
    name = html.escape(repo["name"])
    description = html.escape(repo.get("description") or repo["name"])
    language = html.escape(repo.get("language") or "Open source")
    color = PALETTE[index % len(PALETTE)]
    delay = -(index * 0.83)
    duration = 4.8 + (index % 4) * 0.65
    direction = -1 if index % 2 else 1
    distance = direction * (17 + index % 3 * 3)
    badge_width = min(max(105, len(repo["name"]) * 5.9 + 44), 720)
    badge_title = f"{repo['name']} — {description}"
    return f'''<g class="fish fish-{index}" transform="translate(0 {y})">
  <title>{html.escape(badge_title)}</title>
  <animateTransform attributeName="transform" type="translate" values="0 {y};{distance} {y - 2};0 {y}" keyTimes="0;0.5;1" dur="{duration:.1f}s" begin="{delay:.2f}s" repeatCount="indefinite"/>
  <rect x="42" y="-10" width="{badge_width}" height="20" rx="10" fill="#071b2b" fill-opacity=".74" stroke="{color}" stroke-opacity=".36"/>
  <path d="M18 -1 L8 -8 L8 7 Z" fill="{color}" opacity=".9">
    <animateTransform attributeName="transform" type="rotate" values="0 18 0;8 18 0;0 18 0" dur=".65s" repeatCount="indefinite"/>
  </path>
  <ellipse cx="21" cy="0" rx="12" ry="7.5" fill="{color}"/>
  <path d="M20 -5 Q25 0 20 5" fill="none" stroke="#083344" stroke-opacity=".55" stroke-width="1.2"/>
  <circle cx="26" cy="-2" r="1.2" fill="#082f49"/>
  <circle cx="26.35" cy="-2.35" r=".35" fill="#fff"/>
  <text x="53" y="3.5" fill="#e2f3f7" font-family="ui-monospace, SFMono-Regular, Consolas, monospace" font-size="9.5" letter-spacing=".1">{name}</text>
  <text x="{54 + badge_width - 39}" y="3.3" text-anchor="end" fill="{color}" font-family="Arial, sans-serif" font-size="8" opacity=".85">{language}</text>
</g>'''


def generate(repositories):
    repositories.sort(key=lambda repo: repo.get("pushed_at") or "", reverse=True)
    repositories = repositories[:12]
    count = len(repositories)
    height = max(292, 82 + max(0, count - 1) * 24 + 56)
    fish_rows = "\n".join(fish(repo, index, 82 + index * 24) for index, repo in enumerate(repositories))
    subtitle = f"{count} public project{'s' if count != 1 else ''} cruising the reef"
    empty_state = "<text x=\"440\" y=\"165\" text-anchor=\"middle\" fill=\"#b4c8d3\" font-family=\"Arial, sans-serif\" font-size=\"15\">Add a public repository and it will swim in here 🐠</text>" if not count else fish_rows

    bubbles = "\n".join(
        f'''<circle cx="{x}" cy="{bottom}" r="{radius}" fill="#8be9f5" opacity=".34">
      <animate attributeName="cy" values="{bottom};{top};{bottom}" dur="{duration}s" begin="-{delay}s" repeatCount="indefinite"/>
      <animate attributeName="opacity" values=".08;.42;.08" dur="{duration}s" begin="-{delay}s" repeatCount="indefinite"/>
    </circle>'''
        for x, bottom, top, radius, duration, delay in [
            (784, height - 52, 72, 3, 7, 2), (824, height - 45, 94, 2, 8, 4),
            (754, height - 44, 118, 2.5, 6, 1), (806, height - 48, 140, 1.8, 9, 3),
            (90, height - 50, 120, 2, 8, 5), (118, height - 46, 92, 3, 7, 2),
        ]
    )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="880" height="{height}" viewBox="0 0 880 {height}" role="img" aria-labelledby="title description">
<title id="title">pulstack13's project aquarium</title>
<desc id="description">An animated aquarium with one swimming fish for each public GitHub repository.</desc>
<defs>
  <linearGradient id="tank" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#061522"/><stop offset=".52" stop-color="#092438"/><stop offset="1" stop-color="#10334a"/></linearGradient>
  <linearGradient id="glass" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#a5f3fc" stop-opacity=".52"/><stop offset="1" stop-color="#67e8f9" stop-opacity=".08"/></linearGradient>
  <radialGradient id="glow"><stop stop-color="#14b8a6" stop-opacity=".19"/><stop offset="1" stop-color="#14b8a6" stop-opacity="0"/></radialGradient>
  <pattern id="sand" width="16" height="10" patternUnits="userSpaceOnUse"><circle cx="3" cy="3" r=".8" fill="#a7c7c5" opacity=".25"/><circle cx="12" cy="7" r=".65" fill="#a7c7c5" opacity=".18"/></pattern>
  <clipPath id="water"><rect x="11" y="58" width="858" height="{height - 73}" rx="13"/></clipPath>
</defs>
<style>
  .title{{font:700 16px Arial,sans-serif;letter-spacing:.7px;fill:#e6fbff}}
  .sub{{font:11px Arial,sans-serif;fill:#9bb8c8}}
  .light{{animation:glint 4s ease-in-out infinite}}
  @keyframes glint{{0%,100%{{opacity:.12}}50%{{opacity:.32}}}}
</style>
<rect x="4" y="4" width="872" height="{height - 8}" rx="20" fill="url(#tank)" stroke="url(#glass)" stroke-width="2"/>
<rect x="12" y="12" width="856" height="{height - 24}" rx="14" fill="url(#glow)"/>
<path d="M26 14 Q84 26 35 56" fill="none" stroke="#d9fbff" stroke-width="4" stroke-linecap="round" class="light"/>
<text x="30" y="34" class="title">PULSTACK13 <tspan fill="#5eead4">/</tspan> PROJECT AQUARIUM</text>
<text x="30" y="49" class="sub">{subtitle}</text>
<g clip-path="url(#water)">
  <path d="M16 71 Q170 64 310 72 T600 70 T864 72" fill="none" stroke="#67e8f9" stroke-opacity=".12" stroke-width="2"/>
  <rect x="12" y="{height - 34}" width="856" height="25" fill="url(#sand)"/>
  <path d="M12 {height - 33} Q150 {height - 39} 290 {height - 32} T570 {height - 34} T868 {height - 32}" fill="none" stroke="#4dd0c1" stroke-opacity=".25" stroke-width="2"/>
  {bubbles}
  <g fill="none" stroke="#26a69a" stroke-width="3" stroke-linecap="round" opacity=".58">
    <path d="M42 {height - 12} Q35 {height - 44} 48 {height - 62} Q57 {height - 76} 51 {height - 88}"/>
    <path d="M54 {height - 11} Q70 {height - 37} 62 {height - 54} Q59 {height - 66} 69 {height - 77}"/>
    <path d="M837 {height - 10} Q828 {height - 40} 842 {height - 58} Q850 {height - 70} 844 {height - 84}"/>
    <path d="M854 {height - 10} Q866 {height - 35} 858 {height - 52} Q851 {height - 66} 862 {height - 75}"/>
  </g>
  {empty_state}
</g>
<text x="850" y="34" text-anchor="end" fill="#5eead4" font-family="Arial,sans-serif" font-size="9" letter-spacing="1.1" opacity=".9">LIVE FROM GITHUB</text>
</svg>'''


def main():
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(generate(get_repositories()), encoding="utf-8")


if __name__ == "__main__":
    main()
