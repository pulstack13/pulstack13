import hashlib
import html
import json
import math
import os
from pathlib import Path
from urllib.request import Request, urlopen


USERNAME = os.environ.get("GITHUB_REPOSITORY_OWNER", "pulstack13")
PROFILE_REPO = USERNAME.lower()
API_URL = f"https://api.github.com/users/{USERNAME}/repos?per_page=100&sort=updated"
OUTPUT = Path("dist/repository-radar-v3.svg")
README = Path("README.md")
START_MARKER = "<!-- PROJECT_RADAR_START -->"
END_MARKER = "<!-- PROJECT_RADAR_END -->"
COLORS = ["#69e2c2", "#74d8c3", "#82d5c5", "#90d7c6"]
WIDTH, HEIGHT = 720, 176


def get_repositories():
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "pulstack13-profile-radar"}
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    request = Request(API_URL, headers=headers)
    with urlopen(request, timeout=20) as response:
        repositories = json.load(response)
    repositories = [repo for repo in repositories if repo["name"].lower() != PROFILE_REPO]
    repositories.sort(key=lambda repo: repo.get("pushed_at") or "", reverse=True)
    return repositories[:8]


def short_name(name):
    aliases = {
        "HomeMonitor-Agent-orchestrated-Monitor-Windows-Linux-Android-Devices-vitals-from-One-Dashboard": "HomeMonitor",
        "Closed-Per-App-Network-Kill-Switch-.NET-8-WFP-Toolkit": "Network Kill Switch",
        "Debian-Based-Server-from-amzn-fire-stick-PRroot-termux": "Fire Stick Debian",
        "GhostRelay-Hidden-communication-middleware": "GhostRelay",
    }
    return aliases.get(name, name if len(name) <= 28 else name[:25] + "…")


def render_radar(repositories):
    dots = []
    rows = []
    for index, repo in enumerate(repositories):
        color = COLORS[index % len(COLORS)]
        digest = hashlib.sha256(repo["name"].encode("utf-8")).digest()
        angle = int.from_bytes(digest[:2], "big") / 65535 * 6.28318 - 1.5708
        radius = 17 + digest[2] / 255 * 34
        x, y = 94 + radius * math.cos(angle), 104 + radius * math.sin(angle)
        delay = int.from_bytes(digest[3:5], "big") % 3200 / 1000
        dots.append(
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.4" fill="{color}" filter="url(#ping-glow)"><animate attributeName="opacity" values=".5;1;.5" dur="2.4s" begin="-{delay:.2f}s" repeatCount="indefinite"/></circle>'
        )
        col, row = index // 4, index % 4
        left = 210 + col * 248
        top = 71 + row * 21
        name = html.escape(short_name(repo["name"]))
        language = html.escape(repo.get("language") or "Project")
        rows.append(
            f'<g><circle cx="{left}" cy="{top - 3}" r="2.4" fill="{color}"/><text x="{left + 9}" y="{top}" class="repo">{name}</text><text x="{left + 9}" y="{top + 9}" class="language">{language}</text></g>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-labelledby="title desc">
<title id="title">Public repository radar</title>
<desc id="desc">A compact animated radar showing {len(repositories)} public GitHub repositories as glowing signals.</desc>
<defs>
  <linearGradient id="panel" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#10171b"/><stop offset="1" stop-color="#0d1117"/></linearGradient>
  <radialGradient id="scope"><stop stop-color="#10231f" stop-opacity=".52"/><stop offset="1" stop-color="#0d1117" stop-opacity=".96"/></radialGradient>
  <linearGradient id="sweep" x1="0" y1="0" x2="1" y2="0"><stop stop-color="#65dec1" stop-opacity="0"/><stop offset="1" stop-color="#65dec1" stop-opacity=".2"/></linearGradient>
  <filter id="ping-glow" x="-150%" y="-150%" width="400%" height="400%"><feGaussianBlur stdDeviation="2" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  <clipPath id="scope-clip"><circle cx="94" cy="104" r="53"/></clipPath>
</defs>
<style>.repo{{fill:#dce9e7;font:500 9px ui-monospace,Consolas,monospace}}.language{{fill:#71817f;font:8px ui-monospace,Consolas,monospace}}</style>
<rect x="1" y="1" width="718" height="174" rx="13" fill="url(#panel)" stroke="#26343a"/>
<text x="22" y="27" fill="#dce9e7" font-family="ui-monospace,Consolas,monospace" font-size="11" font-weight="700" letter-spacing="1.6">PROJECT RADAR</text>
<text x="698" y="27" text-anchor="end" fill="#69e2c2" font-family="ui-monospace,Consolas,monospace" font-size="9" letter-spacing="1">{len(repositories):02d} REPOS</text>
<circle cx="94" cy="104" r="53" fill="url(#scope)" stroke="#33554e" stroke-width=".9"/>
<g clip-path="url(#scope-clip)" fill="none" stroke="#29433e" stroke-opacity=".78">
  <circle cx="94" cy="104" r="14"/><circle cx="94" cy="104" r="27"/><circle cx="94" cy="104" r="40"/>
  <path d="M41 104H147M94 51V157M56.5 66.5L131.5 141.5M56.5 141.5L131.5 66.5" stroke-opacity=".38"/>
  <path d="M94 104L147 104A53 53 0 0 0 125 66Z" fill="url(#sweep)" stroke="none"><animateTransform attributeName="transform" type="rotate" from="0 94 104" to="360 94 104" dur="5.5s" repeatCount="indefinite"/></path>
  <path d="M94 104V51" stroke="#86e8ce" stroke-opacity=".78"><animateTransform attributeName="transform" type="rotate" from="0 94 104" to="360 94 104" dur="5.5s" repeatCount="indefinite"/></path>
</g>
<circle cx="94" cy="104" r="1.8" fill="#dcfff4"/>
{''.join(dots)}
<path d="M174 42V156" stroke="#26343a"/>
<text x="202" y="51" fill="#71817f" font-family="ui-monospace,Consolas,monospace" font-size="8" letter-spacing="1.3">PUBLIC PROJECTS</text>
{''.join(rows)}
</svg>'''


def update_readme():
    block = f'<img src="https://raw.githubusercontent.com/{USERNAME}/{PROFILE_REPO}/output/repository-radar-v3.svg" width="100%" alt="Compact animated radar showing public repositories">'
    content = README.read_text(encoding="utf-8")
    import re
    marker = re.compile(f"{re.escape(START_MARKER)}.*?{re.escape(END_MARKER)}", re.DOTALL)
    updated, count = marker.subn(f"{START_MARKER}\n{block}\n{END_MARKER}", content, count=1)
    if count != 1:
        raise RuntimeError("README project radar markers are missing or duplicated")
    README.write_text(updated, encoding="utf-8")


def main():
    repositories = get_repositories()
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(render_radar(repositories), encoding="utf-8")
    update_readme()


if __name__ == "__main__":
    main()
