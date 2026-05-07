#!/usr/bin/env python3
"""Render the master HTML to PDF via Playwright print-to-pdf.

Inputs:
  templates/lead-magnet.html  (built by build_html.py)

Output:
  dist/lead-magnet.pdf
"""

from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).parent.parent
HTML = ROOT / "templates" / "lead-magnet.html"
OUT = ROOT / "dist" / "lead-magnet.pdf"


def main():
    if not HTML.exists():
        raise SystemExit(f"Missing {HTML}. Run build_html.py first.")
    OUT.parent.mkdir(exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context()
        page = context.new_page()
        page.goto(f"file://{HTML.resolve()}", wait_until="networkidle")
        page.wait_for_timeout(1500)  # allow Google Fonts to load
        page.pdf(
            path=str(OUT),
            format="Letter",
            print_background=True,
            margin={"top": "0", "right": "0", "bottom": "0", "left": "0"},
            prefer_css_page_size=True,
        )
        context.close()
        browser.close()
    print(f"Wrote {OUT} · {OUT.stat().st_size / 1024:.0f} KB")


if __name__ == "__main__":
    main()
