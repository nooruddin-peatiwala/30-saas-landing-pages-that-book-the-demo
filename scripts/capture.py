#!/usr/bin/env python3
"""Capture screenshots for the lead magnet.

For each row in sources.csv, capture:
- screenshots/full/<slug>.png  (full page, evidence)
- screenshots/fold/<slug>.png  (above-fold 1440x900, used in doc)

Cookie banners dismissed via templates/cookie_dismiss.json patterns.
Errors logged to capture_errors.log, script continues.
"""

import csv
import json
import sys
import time
from pathlib import Path
from playwright.sync_api import sync_playwright, TimeoutError as PWTimeout

ROOT = Path(__file__).parent.parent
SOURCES = ROOT / "sources.csv"
COOKIE_PATTERNS = ROOT / "templates" / "cookie_dismiss.json"
FULL_DIR = ROOT / "screenshots" / "full"
FOLD_DIR = ROOT / "screenshots" / "fold"
ERROR_LOG = ROOT / "capture_errors.log"

VIEWPORT = {"width": 1440, "height": 900}
USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/124.0.0.0 Safari/537.36"
)
NAV_TIMEOUT_MS = 45000
POST_LOAD_SLEEP_S = 3.0
COOKIE_CLICK_TIMEOUT_S = 4.0


def dismiss_cookies(page, patterns):
    """Try each text pattern then each selector. Return what we clicked, or None."""
    for text in patterns["text_patterns"]:
        try:
            loc = page.get_by_role("button", name=text, exact=False).first
            loc.wait_for(state="visible", timeout=400)
            loc.click(timeout=1000)
            return f"text:{text}"
        except Exception:
            pass
        try:
            loc = page.locator(f"button:has-text('{text}')").first
            loc.wait_for(state="visible", timeout=400)
            loc.click(timeout=1000)
            return f"button-text:{text}"
        except Exception:
            pass
    for sel in patterns["selector_patterns"]:
        try:
            loc = page.locator(sel).first
            loc.wait_for(state="visible", timeout=400)
            loc.click(timeout=1000)
            return f"selector:{sel}"
        except Exception:
            pass
    return None


def capture_one(page, row, patterns, errors):
    slug = row["slug"]
    url = row["url"]
    full_path = FULL_DIR / f"{slug}.png"
    fold_path = FOLD_DIR / f"{slug}.png"

    if full_path.exists() and fold_path.exists():
        print(f"  [skip] {slug} already captured")
        return

    print(f"  [capture] {slug} <- {url}")
    try:
        page.goto(url, wait_until="domcontentloaded", timeout=NAV_TIMEOUT_MS)
    except PWTimeout:
        print(f"    domcontentloaded timeout, continuing anyway")
    except Exception as e:
        msg = f"{slug}\tnavigation_failed\t{e}"
        print(f"    ! {msg}")
        errors.append(msg)
        return

    try:
        page.wait_for_load_state("networkidle", timeout=15000)
    except PWTimeout:
        pass

    time.sleep(POST_LOAD_SLEEP_S)

    dismissed = dismiss_cookies(page, patterns)
    if dismissed:
        print(f"    cookies dismissed via {dismissed}")
        time.sleep(1.0)

    # Final hammer: hide any remaining cookie/consent modals via DOM
    page.evaluate("""() => {
      const sels = [
        '#onetrust-consent-sdk', '#onetrust-banner-sdk', '#onetrust-pc-sdk',
        '.ot-sdk-container', '.osano-cm-window', '.osano-cm-dialog',
        '#truste-consent-track', '#cookie-consent', '.cookie-banner',
        '[id*="cookie-banner"]', '[class*="cookie-banner"]',
        '[id*="cookie-consent"]', '[class*="cookie-consent"]',
        '#cookieConsent', '.gdpr-banner', '.cc-window', '.ot-floating-button',
      ];
      for (const sel of sels) {
        document.querySelectorAll(sel).forEach(el => el.remove());
      }
    }""")
    page.evaluate("window.scrollTo(0, 0)")
    time.sleep(0.5)

    try:
        page.screenshot(path=str(fold_path), full_page=False)
    except Exception as e:
        errors.append(f"{slug}\tfold_screenshot_failed\t{e}")
        print(f"    ! fold screenshot failed: {e}")

    try:
        page.screenshot(path=str(full_path), full_page=True)
    except Exception as e:
        errors.append(f"{slug}\tfull_screenshot_failed\t{e}")
        print(f"    ! full screenshot failed: {e}")


def main():
    only_slugs = set(sys.argv[1:]) if len(sys.argv) > 1 else None
    patterns = json.loads(COOKIE_PATTERNS.read_text())
    rows = list(csv.DictReader(SOURCES.open()))
    if only_slugs:
        rows = [r for r in rows if r["slug"] in only_slugs]
    print(f"Capturing {len(rows)} sites")

    errors = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            viewport=VIEWPORT,
            user_agent=USER_AGENT,
            locale="en-US",
            color_scheme="light",
        )
        page = context.new_page()
        page.set_default_timeout(NAV_TIMEOUT_MS)

        for row in rows:
            try:
                capture_one(page, row, patterns, errors)
            except Exception as e:
                errors.append(f"{row['slug']}\tunexpected\t{e}")
                print(f"    ! unexpected error: {e}")

        context.close()
        browser.close()

    if errors:
        ERROR_LOG.write_text("\n".join(errors) + "\n")
        print(f"\n{len(errors)} errors logged to {ERROR_LOG}")
    else:
        print("\nAll captures succeeded")


if __name__ == "__main__":
    main()
