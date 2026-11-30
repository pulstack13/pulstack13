import os
import re
import time
from datetime import date, timedelta
from pathlib import Path
from urllib.request import Request, urlopen


KEYFRAMES = (
    "@keyframes snakeColor{"
    "0%,100%{fill:#ff4d8d}"
    "16.67%{fill:#ff8c42}"
    "33.33%{fill:#ffd166}"
    "50%{fill:#65d6ad}"
    "66.67%{fill:#34d6eb}"
    "83.33%{fill:#8b7cf6}"
    "}"
)
RULE = re.compile(r"(\.s\.s(\d+)\{[^}]*?animation-name:s\d+)(\})")
RECT = re.compile(r'<rect class="([^"]+)" x="([\d.]+)" y="([\d.]+)"[^>]*/>')
STATIC_RECT = re.compile(r'<rect class="c static[1-4]" x="[\d.]+" y="[\d.]+"[^>]*/>')


def fetch_visible_contributions():
    username = os.environ.get("GITHUB_REPOSITORY_OWNER", "pulstack13")
    url = f"https://github.com/users/{username}/contributions?refresh={time.time_ns()}"
    request = Request(url, headers={"User-Agent": "Mozilla/5.0 pulstack13-profile-snake"})
    with urlopen(request, timeout=30) as response:
        page = response.read().decode("utf-8", errors="replace")

    entries = [
        (date.fromisoformat(day), int(level))
        for day, level in re.findall(
            r'<td\b[^>]*\bdata-date="(\d{4}-\d{2}-\d{2})"[^>]*\bdata-level="([0-4])"',
            page,
        )
    ]
    if len(entries) < 350:
        raise RuntimeError(f"GitHub returned only {len(entries)} contribution days; refusing to build an incomplete snake")
    grid_start = min(day for day, _ in entries)
    grid_start -= timedelta(days=(grid_start.weekday() + 1) % 7)

    levels = {}
    for day, level in entries:
        if level == 0:
            continue
        column = (day - grid_start).days // 7
        row = (day.weekday() + 1) % 7
        levels[(column * 16 + 2, row * 16 + 2)] = level
    return levels


def restore_visible_contributions(content, levels, svg_path):
    existing = set()
    restored = set()

    def update_rect(match):
        classes, x_text, y_text = match.groups()
        x, y = float(x_text), float(y_text)
        coordinate = (round(x), round(y))
        existing.add(coordinate)
        level = levels.get(coordinate)
        if level is None:
            return match.group(0)
        restored.add(coordinate)
        animated_class = re.search(r"\bc[0-9a-z]+\b", classes)
        if animated_class:
            return f'<rect class="{classes} level{level}" x="{x_text}" y="{y_text}" rx="2" ry="2"/>'
        return f'<rect class="c static{level}" x="{x_text}" y="{y_text}" rx="2" ry="2"/>'

    content = RECT.sub(update_rect, content)
    missing = [
        (x, y, level)
        for (x, y), level in levels.items()
        if (x, y) not in existing
    ]
    if missing:
        content = content.replace(
            "</svg>",
            "".join(
                f'<rect class="c static{level}" x="{x}" y="{y}" rx="2" ry="2"/>'
                for x, y, level in missing
            ) + "</svg>",
        )

    rules = "".join(
        f".c.level{level}{{fill:var(--c{level})}}.c.static{level}{{fill:var(--c{level});animation:none!important}}"
        for level in range(1, 5)
    )
    content = content.replace("</style>", rules + "</style>", 1)
    expected = len(levels)
    if len(restored) + len(missing) != expected:
        raise RuntimeError(f"Restored {len(restored) + len(missing)} of {expected} visible contribution dots in {svg_path}")
    return content


def update_layer(match):
    segment = int(match.group(2))
    delay = segment * 0.55
    return (
        f"{match.group(1)},snakeColor;"
        f"animation-duration:16500ms,7000ms;"
        f"animation-delay:0s,-{delay:.2f}s{match.group(3)}"
    )


def colorize(svg_path, levels):
    content = svg_path.read_text(encoding="utf-8")
    content = re.sub(
        r",snakeColor;animation-duration:16500ms,7000ms;animation-delay:0s,-[\d.]+s",
        "",
        content,
    )
    content = re.sub(r'<rect class="u[^\"]*"[^>]*/>', "", content)
    content = content.replace('viewBox="-16 -32 880 192"', 'viewBox="-16 -32 880 160"')
    content = re.sub(r'height="192"', 'height="160"', content, count=1)
    content = re.sub(r'<animate attributeName="fill"[^>]*/>', "", content)

    if "</style>" not in content:
        raise RuntimeError(f"Missing style element in {svg_path}")
    if "@keyframes snakeColor" not in content:
        content = content.replace("</style>", KEYFRAMES + "</style>", 1)
    content, layer_count = RULE.subn(update_layer, content)
    if layer_count < 1:
        raise RuntimeError(f"No snake layers found in {svg_path}")

    content = restore_visible_contributions(content, levels, svg_path)
    dots = STATIC_RECT.findall(content)
    dynamic_dots = re.findall(r'<rect class="[^"]*\blevel[1-4]\b', content)
    if len(dots) + len(dynamic_dots) != len(levels):
        raise RuntimeError(f"Expected {len(levels)} visible contribution dots, found {len(dots) + len(dynamic_dots)} in {svg_path}")
    content = STATIC_RECT.sub("", content)
    content = content.replace("</svg>", "".join(dots) + "</svg>")

    svg_path.write_text(content, encoding="utf-8")


def main():
    svg_files = list(Path("dist").glob("*snake*.svg"))
    if not svg_files:
        raise RuntimeError("No generated snake SVGs found in dist/")
    levels = fetch_visible_contributions()
    for svg_path in svg_files:
        colorize(svg_path, levels)


if __name__ == "__main__":
    main()
