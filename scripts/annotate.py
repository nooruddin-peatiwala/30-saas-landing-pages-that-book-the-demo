#!/usr/bin/env python3
"""Render wireframe overlays from JSON block annotations.

For each wireframes/<slug>.json:
- Read the source screenshot at screenshots/fold/<slug>.png
- Render an HTML page with the screenshot at half opacity + labeled SVG rectangles
- Use Playwright to screenshot the composite to wireframes/<slug>.png

Block JSON shape:
{
  "blocks": [
    {"label": "Nav", "x": 0, "y": 0, "w": 1440, "h": 64},
    {"label": "Primary CTA · 'Book a Demo'", "x": 1280, "y": 16, "w": 140, "h": 36, "highlight": true},
    ...
  ]
}

Coordinates are in the screenshot's native 1440x900 space.
"""

import json
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).parent.parent
WIREFRAME_DIR = ROOT / "wireframes"
FOLD_DIR = ROOT / "screenshots" / "fold"

HTML = """<!DOCTYPE html>
<html><head><meta charset="utf-8"/>
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  body { background: #fafafa; font-family: -apple-system, BlinkMacSystemFont, sans-serif; }
  .stage {
    position: relative;
    width: 1440px;
    height: 900px;
    background: #fff;
    overflow: hidden;
  }
  .bg {
    position: absolute; inset: 0; width: 1440px; height: 900px;
    opacity: 0.32; filter: grayscale(0.5);
  }
  .grid-tex {
    position: absolute; inset: 0;
    background-image:
      linear-gradient(rgba(0,0,0,0.04) 1px, transparent 1px),
      linear-gradient(90deg, rgba(0,0,0,0.04) 1px, transparent 1px);
    background-size: 24px 24px;
    pointer-events: none;
  }
  .block {
    position: absolute;
    border: 2px solid #525252;
    background: rgba(255,255,255,0.0);
    border-radius: 4px;
    box-sizing: border-box;
  }
  .block.highlight {
    border: 3px solid #ea6e1b;
    background: rgba(234,110,27,0.08);
    box-shadow: 0 4px 16px rgba(234,110,27,0.25);
  }
  .block-label {
    position: absolute;
    top: -2px;
    left: -2px;
    background: #525252;
    color: #fff;
    font-size: 11px;
    font-family: ui-monospace, Menlo, monospace;
    padding: 3px 8px;
    border-radius: 0 0 4px 0;
    white-space: nowrap;
    letter-spacing: 0.02em;
    line-height: 1.2;
    max-width: calc(100% + 4px);
    overflow: hidden;
    text-overflow: ellipsis;
  }
  .block.highlight .block-label {
    background: #ea6e1b;
    font-weight: 600;
  }
</style>
</head><body>
<div class="stage">
  <img class="bg" src="__BG__"/>
  <div class="grid-tex"></div>
  __BLOCKS__
</div>
</body></html>
"""


def render_html(bg_path: Path, blocks: list) -> str:
    """Build the standalone HTML for one wireframe."""
    parts = []
    for b in blocks:
        cls = "block highlight" if b.get("highlight") else "block"
        style = (
            f"left:{b['x']}px;top:{b['y']}px;"
            f"width:{b['w']}px;height:{b['h']}px;"
        )
        parts.append(
            f'<div class="{cls}" style="{style}">'
            f'<span class="block-label">{b["label"]}</span></div>'
        )
    return HTML.replace("__BG__", f"file://{bg_path.resolve()}").replace(
        "__BLOCKS__", "\n  ".join(parts)
    )


def render_one(page, slug: str):
    json_path = WIREFRAME_DIR / f"{slug}.json"
    if not json_path.exists():
        print(f"  [skip] {slug}: no JSON")
        return False
    bg_path = FOLD_DIR / f"{slug}.png"
    if not bg_path.exists():
        print(f"  [skip] {slug}: no screenshot")
        return False
    out_path = WIREFRAME_DIR / f"{slug}.png"

    data = json.loads(json_path.read_text())
    html = render_html(bg_path, data["blocks"])
    tmp = WIREFRAME_DIR / f".__tmp_{slug}.html"
    tmp.write_text(html)

    page.goto(f"file://{tmp.resolve()}", wait_until="load")
    page.wait_for_timeout(400)
    page.locator(".stage").screenshot(path=str(out_path))
    tmp.unlink()
    print(f"  [ok] {slug}")
    return True


def main():
    only = set(sys.argv[1:]) if len(sys.argv) > 1 else None
    if only:
        slugs = sorted(only)
    else:
        slugs = sorted(p.stem for p in WIREFRAME_DIR.glob("*.json"))

    print(f"Rendering {len(slugs)} wireframes")
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={"width": 1440, "height": 900})
        page = context.new_page()
        ok = sum(1 for s in slugs if render_one(page, s))
        context.close()
        browser.close()
    print(f"\nDone: {ok} rendered")


if __name__ == "__main__":
    main()
