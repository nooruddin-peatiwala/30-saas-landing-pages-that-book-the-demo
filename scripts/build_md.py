#!/usr/bin/env python3
"""Build the Markdown twin used by Pandoc to produce the DOCX.

Layout strategy:
- Cover and full-bleed CTA pages are referenced as PNGs (rasterized separately)
  so they retain brand fidelity in Word. python build_md.py expects those
  PNGs at templates/cover.png, templates/cta-mid.png, templates/cta-final.png.
- Each example is one logical block: H2, URL, CTA pill text, two images side-by-side
  via a markdown table (Pandoc renders tables in DOCX), then analysis paragraph.
"""

import json
from pathlib import Path

ROOT = Path(__file__).parent.parent
EXAMPLES = ROOT / "examples.json"
OUT_MD = ROOT / "templates" / "lead-magnet.md"


def main():
    data = json.loads(EXAMPLES.read_text())
    examples = data["examples"]
    cta_messages = data["cta_messages"]
    date_label = data["date_label"]

    out = []
    # Cover is the first content — no YAML frontmatter, so the cover image
    # renders as page 1 in the DOCX (otherwise Pandoc inserts a metadata title page).
    out.append("![](../templates/cover.png){width=100%}")
    out.append("")
    out.append("\\newpage")
    out.append("")

    # ── Intro ──
    out.append("# Why this field guide exists.")
    out.append("")
    out.append("*Every B2B SaaS site has a \"Book a Demo\" button. Almost none of them earn the click.*")
    out.append("")
    out.append("The difference between a landing page that drips one demo a week and one that fills a sales team's calendar isn't the button color, the copy variation, or the social-proof logo strip. It's a system — visible to anyone who knows what to look for and almost never described out loud.")
    out.append("")
    out.append("So we read 30 of them. The pages on the next pages were chosen against three criteria: (1) the demo CTA is the page's **primary** conversion action, not a footer afterthought; (2) the company is a B2B SaaS leader running real demand-gen on the page right now; (3) the design is replicable — you can ship a version of it next week.")
    out.append("")
    out.append("For each, we captured the above-the-fold view, drew a structural wireframe with the **literal CTA copy** annotated, and wrote a tight paragraph on what we think makes it work. No fluff. Just the patterns that move the needle.")
    out.append("")
    out.append("**How to read this:** skim the wireframes for the structural pattern that fits your page. Steal the CTA copy that maps to your buyer's job-to-be-done. Run an A/B test by Friday.")
    out.append("")
    out.append("And — if you find yourself thinking *\"we need a demo flow that runs without a calendar invite\"* by page 12 — that's the point. We're [10demo.com](https://10demo.com), and we built one.")
    out.append("")
    out.append("\\newpage")
    out.append("")

    # ── TOC ──
    out.append("# Contents")
    out.append("")
    out.append("All 30, by category.")
    out.append("")
    out.append("| #   | Company             | Category                |")
    out.append("|-----|---------------------|-------------------------|")
    for i, ex in enumerate(examples, 1):
        cat = ex["category"].split("/")[0]
        out.append(f"| {i:02d}  | {ex['company']:<20}| {cat:<24}|")
    out.append("")
    out.append("\\newpage")
    out.append("")

    # ── Examples ──
    for i, ex in enumerate(examples, 1):
        out.append(f"## {i:02d} · {ex['company']}")
        out.append("")
        out.append(f"**{ex['category']}** · [{ex['domain']}]({ex['url']})")
        out.append("")
        out.append(f"> **CTA copy:** \"{ex['cta_label']}\"")
        out.append("")
        # Two-column row via markdown table
        out.append("| Live page (above-fold) | Wireframe |")
        out.append("|------------------------|-----------|")
        out.append(
            f"| ![](../screenshots/fold/{ex['slug']}.png) | "
            f"![](../wireframes/{ex['slug']}.png) |"
        )
        out.append("")
        out.append("**Why this converts**")
        out.append("")
        out.append(ex["analysis"])
        out.append("")
        out.append(f"*Source: {ex['url']} · accessed {ex['verified_date']}*")
        out.append("")

        # Inline CTA bands after #5/#10/#20/#25, mid-bleed after #15
        if i in (5, 10, 20, 25):
            band_idx = (i // 5) - 1
            if band_idx >= len(cta_messages):
                band_idx = band_idx % len(cta_messages)
            out.append("\\newpage")
            out.append("")
            out.append("![](../templates/cta-band.png){width=100%}")
            out.append("")
            # Also add text-based version for screen-reader / fallback
            out.append("> **One pause.**")
            out.append(">")
            out.append(f"> {cta_messages[band_idx]}")
            out.append(">")
            out.append("> **→ 10demo.com**")
            out.append("")
            out.append("\\newpage")
            out.append("")
        elif i == 15:
            out.append("\\newpage")
            out.append("")
            out.append("![](../templates/cta-mid.png){width=100%}")
            out.append("")
            out.append("\\newpage")
            out.append("")
        else:
            out.append("\\newpage")
            out.append("")

    # ── Final bleed CTA ──
    out.append("![](../templates/cta-final.png){width=100%}")
    out.append("")
    out.append("\\newpage")
    out.append("")

    # ── Conclusion ──
    out.append("# What we learned reading 30 of these.")
    out.append("")
    out.append("*If the patterns blurred together by page 12, you were paying attention.*")
    out.append("")
    out.append("The companies that earn the demo click don't out-design each other. They out-*specify* each other. They tell the visitor — usually within 8 seconds — exactly which job their tool replaces, exactly who hires it, and exactly what happens after the click.")
    out.append("")
    out.append("**The five patterns that show up most in this set:**")
    out.append("")
    out.append("- **The demo CTA is in the sticky nav, every page, every scroll.** Not just the hero. (28 of 30.)")
    out.append("- **The button copy is short and verbed.** \"Get a demo\" / \"Book a demo\" / \"Request a demo\" — not \"Learn more\" or \"See pricing\".")
    out.append("- **Customer logos appear within the first scroll.** Trust is gated before the value prop has finished landing.")
    out.append("- **The H1 names a measurable outcome, not a category.** \"Win more deals\" beats \"Revenue intelligence platform\".")
    out.append("- **There's a paired secondary CTA** (\"Start free\", \"Take a tour\") so visitors who aren't demo-ready don't bounce — they self-segment.")
    out.append("")
    out.append("Apply two of those, ship by Friday, watch your demo-booking rate. That's it.")
    out.append("")
    out.append("**And if your demo flow itself is the bottleneck** — if the click books a calendar invite that books a Zoom that books a follow-up — see [10demo.com](https://10demo.com). We built the second half of this funnel.")
    out.append("")
    out.append("---")
    out.append("")
    out.append(f"*This guide · {date_label} · {len(examples)} examples · 10demo.com*")
    out.append("")

    OUT_MD.write_text("\n".join(out))
    print(f"Wrote {OUT_MD} · {len(out)} lines · {len(examples)} examples")


if __name__ == "__main__":
    main()
