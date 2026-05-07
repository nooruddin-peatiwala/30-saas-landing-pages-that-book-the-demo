#!/usr/bin/env python3
"""Rasterize the cover, mid-band CTA, and final-bleed CTA pages as PNGs.

These get embedded as full-bleed images in the DOCX via Pandoc, so the
gradient and Unbounded display headlines render identically regardless of
the recipient's installed fonts.

Outputs at templates/cover.png, cta-band.png, cta-mid.png, cta-final.png.
Letter dimensions at 150dpi: 1275 x 1650.
"""

from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).parent.parent
TEMPLATE_DIR = ROOT / "templates"

# 150 dpi Letter
W, H = 1275, 1650


def page_html(body_html: str, css_path: Path) -> str:
    """Wrap body content with the print stylesheet for standalone rendering."""
    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"/>
<link rel="stylesheet" href="file://{css_path.resolve()}"/>
<style>
  html, body {{ width: {W}px; height: {H}px; margin: 0; padding: 0; overflow: hidden; }}
  body > section {{ width: {W}px; height: {H}px; min-height: {H}px !important; }}
</style>
</head>
<body>{body_html}</body></html>
"""


COVER_BODY = """
<section class="cover">
  <div>
    <div class="brandline">
      <span style="font-family: var(--display-font); font-weight: 700; letter-spacing: -0.02em; font-size: 24pt; color: #fff;">10demo</span>
    </div>
    <div class="meta" style="margin-top: 36px;">FIELD GUIDE · MAY 2026</div>
  </div>
  <div>
    <h1 style="font-size: 68pt;">
      30 SaaS Landing Pages<br/>
      That <span class="accent">Book the Demo</span>
    </h1>
    <p class="sub" style="font-size: 16pt;">A teardown of how the best B2B software companies turn a single page into a qualified meeting — with wireframes you can lift.</p>
  </div>
  <div class="footline">
    <div>For SaaS founders, marketers &amp; growth teams</div>
    <div class="url">→ 10demo.com</div>
  </div>
</section>
"""


CTA_MID_BODY = """
<section class="cta-bleed">
  <div class="label">→ Halfway through</div>
  <h3 style="font-size: 56pt;">You've seen 15 ways to <span class="accent">earn the demo click</span>.<br/>Now imagine running the demo itself, automatically.</h3>
  <p class="sub">10demo turns the moment after the click into a live AI demo that adapts to the visitor, qualifies them, books the meeting, and briefs your rep — all before a human touches it.</p>
  <span class="url-button" style="font-size: 18pt;">Try 10demo free → 10demo.com</span>
</section>
"""


CTA_FINAL_BODY = """
<section class="cta-bleed">
  <div class="label">→ The 31st pattern</div>
  <h3 style="font-size: 56pt;">Everything in this guide gets your prospect to <span class="accent">click "Book a Demo."</span><br/>What happens next?</h3>
  <p class="sub">For most teams: a calendar link, a 3-day wait, a 30-minute slot, a rep who hasn't read the website. With 10demo: a live AI-driven product demo that runs the moment they click — qualifies the lead, books the follow-up, and briefs your rep before they show up.</p>
  <span class="url-button" style="font-size: 18pt;">Run a demo on yourself → 10demo.com</span>
</section>
"""


CTA_BAND_BODY = """
<section class="cta-band" style="height: 600px; min-height: 600px; padding: 80px 100px;">
  <div class="label">One pause.</div>
  <h3 style="font-size: 42pt;">Your prospects shouldn't wait 3 days for a demo.<br/>Run one now.</h3>
  <div class="url" style="font-size: 22pt;">10demo.com →</div>
</section>
"""


def render_page(playwright_page, css_path: Path, body: str, out: Path, height: int = H):
    html = page_html(body, css_path)
    tmp = TEMPLATE_DIR / f".__tmp_{out.stem}.html"
    tmp.write_text(html)
    playwright_page.set_viewport_size({"width": W, "height": height})
    playwright_page.goto(f"file://{tmp.resolve()}", wait_until="networkidle")
    playwright_page.wait_for_timeout(800)
    playwright_page.screenshot(path=str(out), clip={"x": 0, "y": 0, "width": W, "height": height})
    tmp.unlink()
    print(f"  [ok] {out.name}")


def main():
    css_path = TEMPLATE_DIR / "print.css"
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={"width": W, "height": H})
        page = context.new_page()
        render_page(page, css_path, COVER_BODY, TEMPLATE_DIR / "cover.png")
        render_page(page, css_path, CTA_MID_BODY, TEMPLATE_DIR / "cta-mid.png")
        render_page(page, css_path, CTA_FINAL_BODY, TEMPLATE_DIR / "cta-final.png")
        # Band is shorter: 600px tall
        render_page(page, css_path, CTA_BAND_BODY, TEMPLATE_DIR / "cta-band.png", height=600)
        context.close()
        browser.close()


if __name__ == "__main__":
    main()
