"""Inline the icon SVG files in assets/icons/ into index.html as an SVG sprite.

The sprite is inlined (not referenced as an external file) so <use href="#i-..."> works
even when index.html is opened straight from disk.

Usage: python tools/build_sprite.py
"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
START, END = "<!-- SPRITE:START -->", "<!-- SPRITE:END -->"


def inner(svg: str) -> tuple[str, str]:
    svg = re.sub(r"<!--.*?-->", "", svg, flags=re.S)
    vb = re.search(r'viewBox="([^"]+)"', svg).group(1)
    body = re.search(r"<svg[^>]*>(.*)</svg>", svg, flags=re.S).group(1)
    body = re.sub(r"<title>.*?</title>", "", body, flags=re.S)
    return vb, re.sub(r"\s+", " ", body).strip()


def main() -> None:
    symbols = []
    for f in sorted((ROOT / "assets/icons/lucide").glob("*.svg")):
        vb, body = inner(f.read_text())
        symbols.append(
            f'<symbol id="i-{f.stem}" viewBox="{vb}" fill="none" stroke="currentColor" '
            f'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{body}</symbol>'
        )
    for f in sorted((ROOT / "assets/icons/simple-icons").glob("*.svg")):
        vb, body = inner(f.read_text())
        symbols.append(f'<symbol id="si-{f.stem}" viewBox="{vb}" fill="currentColor">{body}</symbol>')
    sprite = (
        f'{START}\n<svg xmlns="http://www.w3.org/2000/svg" style="display:none" aria-hidden="true">\n'
        + "\n".join(symbols)
        + f"\n</svg>\n{END}"
    )
    page = ROOT / "index.html"
    html = page.read_text(encoding="utf-8")
    if START not in html or END not in html:
        raise SystemExit("sprite markers missing in index.html")
    html = re.sub(re.escape(START) + ".*?" + re.escape(END), lambda _: sprite, html, flags=re.S)
    page.write_text(html, encoding="utf-8")
    print(f"inlined {len(symbols)} icons")


if __name__ == "__main__":
    main()
