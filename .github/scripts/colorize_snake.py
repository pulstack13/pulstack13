import re
from pathlib import Path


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


def update_layer(match):
    segment = int(match.group(2))
    delay = segment * 0.55
    return (
        f"{match.group(1)},snakeColor;"
        f"animation-duration:16500ms,7000ms;"
        f"animation-delay:0s,-{delay:.2f}s{match.group(3)}"
    )


def colorize(svg_path):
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

    svg_path.write_text(content, encoding="utf-8")


def main():
    svg_files = list(Path("dist").glob("*snake*.svg"))
    if not svg_files:
        raise RuntimeError("No generated snake SVGs found in dist/")
    for svg_path in svg_files:
        colorize(svg_path)


if __name__ == "__main__":
    main()
