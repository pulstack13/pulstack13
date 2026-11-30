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
OUTPUT = Path("dist/repository-radar-v2.svg")
README = Path("README.md")
START_MARKER = "<!-- PROJECT_RADAR_START -->"
END_MARKER = "<!-- PROJECT_RADAR_END -->"
COLORS = ["#62e6cb", "#6ecbff", "#ad9dff", "#ff9fbc", "#ffd166", "#89e6a7", "#ffad70", "#8faaff"]
WIDTH, HEIGHT = 820, 244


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
        radius = 28 + digest[2] / 255 * 56
        x, y = 126 + radius * math.cos(angle), 126 + radius * math.sin(angle)
        delay = int.from_bytes(digest[3:5], "big") % 3200 / 1000
        dots.append(
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.5" fill="{color}" filter="url(#ping-glow)"><animate attributeName="opacity" values=".45;1;.45" dur="2.4s" begin="-{delay:.2f}s" repeatCount="indefinite"/><animate attributeName="r" values="2.6;4;2.6" dur="2.4s" begin="-{delay:.2f}s" repeatCount="indefinite"/></circle>'
        )
        col, row = index // 4, index % 4
        left = 366 + col * 218
        top = 94 + row * 34
        name = html.escape(short_name(repo["name"]))
        language = html.escape(repo.get("language") or "Project")
        rows.append(
            f'<g><circle cx="{left}" cy="{top - 4}" r="3" fill="{color}"/><text x="{left + 12}" y="{top}" class="repo">{name}</text><text x="{left + 12}" y="{top + 12}" class="language">{language}</text></g>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-labelledby="title desc">
<title id="title">Public repository radar</title>
<desc id="desc">A compact animated radar showing {len(repositories)} public GitHub repositories as glowing signals.</desc>
<defs>
  <linearGradient id="panel" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#101923"/><stop offset="1" stop-color="#0b1118"/></linearGradient>
  <radialGradient id="scope"><stop stop-color="#12342f" stop-opacity=".72"/><stop offset="1" stop-color="#0c171b" stop-opacity=".96"/></radialGradient>
  <linearGradient id="sweep" x1="0" y1="0" x2="1" y2="0"><stop stop-color="#60e6c5" stop-opacity="0"/><stop offset="1" stop-color="#60e6c5" stop-opacity=".27"/></linearGradient>
  <filter id="ping-glow" x="-150%" y="-150%" width="400%" height="400%"><feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  <clipPath id="scope-clip"><circle cx="126" cy="126" r="91"/></clipPath>
</defs>
<style>.repo{{fill:#dce9e7;font:600 10px ui-monospace,Consolas,monospace}}.language{{fill:#78908f;font:9px ui-monospace,Consolas,monospace}}</style>
<rect x="1" y="1" width="818" height="242" rx="18" fill="url(#panel)" stroke="#263a43"/>
<text x="30" y="35" fill="#e6f3f1" font-family="ui-monospace,Consolas,monospace" font-size="14" font-weight="700" letter-spacing="2">PROJECT RADAR</text>
<text x="30" y="54" fill="#76908f" font-family="ui-monospace,Consolas,monospace" font-size="10" letter-spacing="1.2">PUBLIC REPOSITORIES · LIVE SCAN</text>
<text x="790" y="36" text-anchor="end" fill="#62e6cb" font-family="ui-monospace,Consolas,monospace" font-size="12" font-weight="700">{len(repositories):02d} TRACKED</text>
<circle cx="126" cy="126" r="92" fill="url(#scope)" stroke="#355a56" stroke-width="1.2"/>
<g clip-path="url(#scope-clip)" fill="none" stroke="#31554f" stroke-opacity=".74">
  <circle cx="126" cy="126" r="23"/><circle cx="126" cy="126" r="46"/><circle cx="126" cy="126" r="69"/>
  <path d="M34 126H218M126 34V218M61 61L191 191M61 191L191 61" stroke-opacity=".42"/>
  <path d="M126 126L217 126A91 91 0 0 0 165 47Z" fill="url(#sweep)" stroke="none"><animateTransform attributeName="transform" type="rotate" from="0 126 126" to="360 126 126" dur="5.5s" repeatCount="indefinite"/></path>
  <path d="M126 126V35" stroke="#8af5d8" stroke-opacity=".8"><animateTransform attributeName="transform" type="rotate" from="0 126 126" to="360 126 126" dur="5.5s" repeatCount="indefinite"/></path>
</g>
<circle cx="126" cy="126" r="2.5" fill="#d3fff1"/>
{''.join(dots)}
<path d="M244 67V221" stroke="#263a43"/>
<text x="270" y="70" fill="#78918f" font-family="ui-monospace,Consolas,monospace" font-size="9" letter-spacing="1.5">SIGNALS</text>
{''.join(rows)}
</svg>'''


def update_readme():
    block = f'<img src="https://raw.githubusercontent.com/{USERNAME}/{PROFILE_REPO}/output/repository-radar-v2.svg" width="100%" alt="Animated radar showing public repositories">'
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
