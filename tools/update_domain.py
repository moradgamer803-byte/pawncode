#!/usr/bin/env python3
"""Update canonical domain & OpenGraph URLs across the entire static site in one command.

Usage:
    python tools/update_domain.py pawn-zyvo.pages.dev
    python tools/update_domain.py https://pawnai.dpdns.org
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HTML_FILES = [
    ROOT / "index.html",
    ROOT / "downloads" / "index.html",
    ROOT / "pawnai" / "index.html",
    ROOT / "pawn3d" / "index.html",
    ROOT / "docs" / "index.html",
]


def normalize_domain(raw: str) -> str:
    dom = raw.strip().rstrip("/")
    if not dom.startswith(("http://", "https://")):
        dom = "https://" + dom
    return dom


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: python tools/update_domain.py <domain-or-url>")
        return 1

    new_origin = normalize_domain(sys.argv[1])
    host = re.sub(r"^https?://", "", new_origin)

    # 1. assets/config.js
    cfg_path = ROOT / "assets" / "config.js"
    cfg = cfg_path.read_text(encoding="utf-8")
    cfg_new = re.sub(r'domain:\s*"[^"]*"', f'domain: "{new_origin}"', cfg, count=1)
    cfg_path.write_text(cfg_new, encoding="utf-8")

    # 2. HTML canonical & og:url / og:image
    updated = 0
    for path in HTML_FILES:
        text = path.read_text(encoding="utf-8")
        rel = path.parent.relative_to(ROOT).as_posix()
        page_url = f"{new_origin}/" if rel == "." else f"{new_origin}/{rel}/"

        text = re.sub(
            r'<link rel="canonical" href="[^"]*">',
            f'<link rel="canonical" href="{page_url}">',
            text,
        )
        text = re.sub(
            r'<meta property="og:url" content="[^"]*">',
            f'<meta property="og:url" content="{page_url}">',
            text,
        )
        text = re.sub(
            r'<meta property="og:image" content="https://[^/"]*/assets/pawn3d-icon\.png">',
            f'<meta property="og:image" content="{new_origin}/assets/pawn3d-icon.png">',
            text,
        )
        path.write_text(text, encoding="utf-8")
        updated += 1

    # 3. robots.txt & sitemap.xml
    robots = ROOT / "robots.txt"
    robots.write_text(
        f"User-agent: *\nAllow: /\n\nSitemap: {new_origin}/sitemap.xml\n",
        encoding="utf-8",
    )

    sitemap = ROOT / "sitemap.xml"
    sm = sitemap.read_text(encoding="utf-8")
    sm = re.sub(r"https://[^/<]+/", f"{new_origin}/", sm)
    sitemap.write_text(sm, encoding="utf-8")

    print(f"Updated domain to {new_origin} ({host}) across config.js, {updated} HTML pages, robots.txt, and sitemap.xml.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
