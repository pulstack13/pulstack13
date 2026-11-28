import html
import math
import os
import re
from datetime import date, timedelta
from pathlib import Path
from urllib.request import Request, urlopen


USERNAME = os.environ.get("GITHUB_REPOSITORY_OWNER", "pulstack13")
OUTPUT = Path("dist/contribution-scatter.svg")
README = Path("README.md")
START_MARKER = "<!-- CONTRIBUTION_SCATTER_START -->"
END_MARKER = "<!-- CONTRIBUTION_SCATTER_END -->"


def fetch_calendar():
    today = date.today()
    first_day = today - timedelta(days=364)
    url = (
        f"https://github.com/users/{USERNAME}/contributions"
        f"?from={first_day.isoformat()}&to={today.isoformat()}"
    )
    request = Request(url, headers={"User-Agent": "Mozilla/5.0 pulstack13-contribution-scatter"})
    with urlopen(request, timeout=30) as response:
        page = response.read().decode("utf-8", errors="replace")

    tooltips = {
        cell_id: re.sub(r"<[^>]+>", "", html.unescape(text)).strip()
        for cell_id, text in re.findall(
            r'<tool-tip\b[^>]*\bfor="([^"]+)"[^>]*>(.*?)</tool-tip>', page, re.DOTALL
        )
    }
    days = []
    cells = re.finditer(
        r'<td\b(?=[^>]*\bdata-date="([^"]+)")'
        r'(?=[^>]*\bid="([^"]+)")'
        r'(?=[^>]*\bdata-level="([0-4])")[^>]*>',
        page,
    )
    for cell in cells:
        day, cell_id, level = cell.groups()
        tooltip = tooltips.get(cell_id, "")
        count_match = re.search(r"([\d,]+) contributions? on ", tooltip)
        count = int(count_match.group(1).replace(",", "")) if count_match else 0
        days.append((date.fromisoformat(day), count, int(level)))

    if len(days) < 350:
        raise RuntimeError(f"GitHub returned only {len(days)} contribution days; refusing to publish an incomplete chart")
    days.sort(key=lambda item: item[0])
    return first_day, today, days


def render_svg(first_day, today, days):
    width, height = 960, 320
    left, right, top, bottom = 62, 928, 75, 246
    plot_width, plot_height = right - left, bottom - top
    max_count = max((count for _, count, _ in days), default=1) or 1
    total = sum(count for _, count, _ in days)
    active_days = sum(count > 0 for _, count, _ in days)
    label = html.escape(USERNAME)

    grid = []
    for tick in range(5):
        y = bottom - plot_height * tick / 4
        value = round(max_count * tick / 4)
        grid.append(
            f'<path d="M{left} {y:.1f}H{right}" stroke="#b5ccff" stroke-opacity=".10"/>'
            f'<text x="{left - 12}" y="{y + 4:.1f}" text-anchor="end" fill="#91a4c4" '
            f'font-size="10" font-family="ui-monospace,monospace">{value}</text>'
        )

    month_marks = []
    for index, (day, _, _) in enumerate(days):
        if day.day <= 7 and (index == 0 or day.month != days[index - 1][0].month):
            x = left + index * plot_width / max(1, len(days) - 1)
            month_marks.append(
                f'<text x="{x:.1f}" y="{bottom + 22}" fill="#93a6c4" font-size="10" '
                f'font-family="ui-monospace,monospace">{day.strftime("%b")}</text>'
            )

    palette = ["#334155", "#22d3ee", "#3b82f6", "#8b5cf6", "#d946ef"]
    points = []
    for index, (day, count, level) in enumerate(days):
        x = left + index * plot_width / max(1, len(days) - 1)
        intensity = math.log1p(count) / math.log1p(max_count)
        y = bottom - intensity * plot_height
        radius = 2.0 if count == 0 else 2.2 + min(4.8, math.sqrt(count) * 1.05)
        color = palette[level]
        title = html.escape(f"{count} contribution{'s' if count != 1 else ''} on {day.isoformat()}")
        if count:
            pulse = (
                f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{radius + 2:.1f}" fill="none" '
                f'stroke="{color}" stroke-opacity=".46"><animate attributeName="r" '
                f'values="{radius + 1:.1f};{radius + 5:.1f};{radius + 1:.1f}" '
                f'dur="{2.2 + (index % 11) * .19:.2f}s" begin="-{(index % 13) * .21:.2f}s" '
                'repeatCount="indefinite"/><animate attributeName="stroke-opacity" '
                'values=".5;.05;.5" dur="2.8s" repeatCount="indefinite"/></circle>'
            ) if count >= max(2, max_count // 3) else ""
            points.append(
                f'<g><title>{title}</title>{pulse}<circle cx="{x:.1f}" cy="{y:.1f}" '
                f'r="{radius:.1f}" fill="{color}" stroke="#e7f5ff" stroke-opacity=".48" '
                f'stroke-width=".8"/></g>'
            )
        else:
            points.append(
                f'<g><title>{title}</title><circle cx="{x:.1f}" cy="{y:.1f}" r="1.7" '
                'fill="#253247"/></g>'
            )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title description">
<title id="title">{label}'s animated contribution scatter plot</title>
<desc id="description">Daily GitHub contributions from {first_day.isoformat()} to {today.isoformat()}. {total} contributions across {active_days} active days, with each dot representing one day.</desc>
<defs>
  <linearGradient id="panel" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#0b1830"/><stop offset=".55" stop-color="#101a32"/><stop offset="1" stop-color="#1d1235"/></linearGradient>
  <radialGradient id="wash"><stop stop-color="#22d3ee" stop-opacity=".15"/><stop offset="1" stop-color="#22d3ee" stop-opacity="0"/></radialGradient>
  <filter id="softGlow" x="-100%" y="-100%" width="300%" height="300%"><feGaussianBlur stdDeviation="5"/></filter>
</defs>
<rect x="1" y="1" width="958" height="318" rx="20" fill="url(#panel)" stroke="#56708f" stroke-opacity=".52" stroke-width="1.5"/>
<ellipse cx="780" cy="150" rx="270" ry="180" fill="url(#wash)"/>
<text x="30" y="34" fill="#e7f5ff" font-size="14" font-weight="700" letter-spacing="2" font-family="ui-monospace,monospace">CONTRIBUTION FIELD</text>
<text x="30" y="53" fill="#8da5c4" font-size="10" font-family="ui-monospace,monospace">{first_day.strftime('%b %Y')} — {today.strftime('%b %Y')} · one point per day · pulse = busy day</text>
<text x="928" y="34" text-anchor="end" fill="#67e8f9" font-size="19" font-weight="700" font-family="ui-monospace,monospace">{total}</text>
<text x="928" y="52" text-anchor="end" fill="#9eb0ca" font-size="10" font-family="ui-monospace,monospace">{active_days} active days</text>
<circle cx="478" cy="44" r="8" fill="#22d3ee" opacity=".12" filter="url(#softGlow)"/>
{''.join(grid)}
{''.join(month_marks)}
{''.join(points)}
<text x="{left}" y="{height - 13}" fill="#7487a4" font-size="9" font-family="ui-monospace,monospace">QUIET</text>
<circle cx="103" cy="303" r="3" fill="#253247"/><circle cx="118" cy="303" r="4" fill="#22d3ee"/><circle cx="136" cy="303" r="6" fill="#d946ef"/>
<text x="151" y="307" fill="#7487a4" font-size="9" font-family="ui-monospace,monospace">MORE SIGNAL</text>
</svg>'''


def update_readme():
    content = README.read_text(encoding="utf-8")
    image = (
        f'{START_MARKER}\n'
        f'<img src="https://raw.githubusercontent.com/{USERNAME}/{USERNAME.lower()}/output/contribution-scatter.svg" '
        'width="100%" alt="Animated scatter plot of daily GitHub contributions">\n'
        f'{END_MARKER}'
    )
    updated, replacements = re.subn(
        f"{re.escape(START_MARKER)}.*?{re.escape(END_MARKER)}",
        lambda _: image,
        content,
        count=1,
        flags=re.DOTALL,
    )
    if replacements != 1:
        raise RuntimeError("Contribution scatter markers are missing or duplicated")
    README.write_text(updated, encoding="utf-8")


def main():
    first_day, today, days = fetch_calendar()
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(render_svg(first_day, today, days), encoding="utf-8")
    update_readme()


if __name__ == "__main__":
    main()
