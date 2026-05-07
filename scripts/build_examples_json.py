#!/usr/bin/env python3
"""Assemble examples.json from sources.csv + analysis/<slug>.md files.

This is the single canonical data file feeding both the HTML and the MD twin.
"""

import csv
import json
from pathlib import Path

ROOT = Path(__file__).parent.parent
SOURCES = ROOT / "sources.csv"
ANALYSIS_DIR = ROOT / "analysis"
OUT = ROOT / "examples.json"


def main():
    examples = []
    for row in csv.DictReader(SOURCES.open()):
        slug = row["slug"]
        analysis_path = ANALYSIS_DIR / f"{slug}.md"
        if not analysis_path.exists():
            print(f"  ! missing analysis for {slug}")
            continue
        analysis = analysis_path.read_text().strip()
        examples.append({
            "slug": slug,
            "company": row["company"],
            "domain": row["domain"],
            "url": row["url"],
            "category": row["category"],
            "cta_label": row["cta_label"],
            "cta_position": row["cta_position"],
            "verified_date": row["verified_date"],
            "analysis": analysis,
        })

    payload = {
        "title": "30 SaaS Landing Pages That Book the Demo",
        "subtitle": "A 10demo Field Guide",
        "date_label": "May 2026",
        "examples": examples,
        "cta_messages": [
            "Your prospects shouldn't wait 3 days for a demo. Run one now.",
            "These 30 pages get the click. 10demo gets you the conversation.",
            "Inspired by these? Stop scheduling. Start demo'ing.",
            "Ship a Book-a-Demo CTA worth screenshotting.",
            "30 great demo CTAs. One that books, qualifies, and briefs you while you sleep.",
        ],
    }
    OUT.write_text(json.dumps(payload, indent=2))
    print(f"Wrote {OUT} · {len(examples)} examples")


if __name__ == "__main__":
    main()
