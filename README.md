# 10demo Lead Magnet · "30 SaaS Landing Pages That Book the Demo"

A 40-page field guide PDF + DOCX teardown of how 30 B2B SaaS leaders earn the demo click. Branded to match [10demo.com](https://10demo.com) (lavender `#7b68ee` + orange `#ea6e1b`, Unbounded display, "confident · witty · tool-grade" voice).

## Deliverables

- `dist/lead-magnet.pdf` — primary deliverable, ~24 MB, 40 pages, magazine-quality
- `dist/lead-magnet.docx` — editable secondary, ~21 MB, brand styles applied via reference doc

Both build from the same `examples.json` so content never drifts; only styling differs.

## What's in it

1. Cover (full-bleed lavender → white gradient with orange accent)
2. Intro
3. Table of Contents (30 examples by category)
4. **30 example pages**, each: company H2 + URL + literal CTA copy + screenshot + annotated wireframe + 80–120 word conversion analysis
5. **5 inline orange CTA bands** (between examples 5/10/20/25, plus mid-bleed after #15)
6. Final-bleed CTA (after example 30)
7. Conclusion

## Regenerating

Single command:

```bash
scripts/build_all.sh
```

Or step-by-step:

```bash
python3 scripts/capture.py            # screenshots/{full,fold}/<slug>.png
python3 scripts/render_cover.py       # templates/{cover,cta-band,cta-mid,cta-final}.png
python3 scripts/annotate.py           # wireframes/<slug>.png from <slug>.json
python3 scripts/build_examples_json.py
python3 scripts/build_html.py         # templates/lead-magnet.html
python3 scripts/build_md.py           # templates/lead-magnet.md
python3 scripts/build_reference_docx.py  # templates/reference.docx (one-time)
python3 scripts/build_pdf.py          # dist/lead-magnet.pdf
pandoc templates/lead-magnet.md \
  --reference-doc=templates/reference.docx \
  --resource-path="screenshots:wireframes:templates:." \
  -o dist/lead-magnet.docx
```

## Required tooling

- `python3` 3.9+ with `playwright` + chromium, `jinja2`, `pyyaml`, `markdown`, `pillow`, `python-docx`
- `pandoc` 3.x (`brew install pandoc`)

## Architecture

```
sources.csv        → hand-curated 30 verified Book-a-Demo CTA pages
analysis/<slug>.md → one paragraph per example
wireframes/<slug>.json → block coordinates + literal CTA copy
   ↓
examples.json (canonical)
   ↓
   ├─ Jinja2 → templates/lead-magnet.html → Playwright PDF
   └─ build_md.py → templates/lead-magnet.md → Pandoc DOCX (with reference.docx brand styles)
```

Wireframes render via Playwright over a half-opacity screenshot with labeled overlay rectangles (orange highlight on the primary demo CTA). The cover and full-bleed CTA pages are pre-rasterized to PNG once so the DOCX retains brand fidelity regardless of recipient's installed fonts.

## Swapping an example

1. Edit `sources.csv` (replace the row for the bad slug)
2. Re-run `python3 scripts/capture.py <new-slug>`
3. Hand-write `wireframes/<slug>.json` and `analysis/<slug>.md`
4. Re-run `scripts/build_all.sh`

## Known limitations

- Wireframe block coordinates are eyeballed; some are estimates if the screenshot capture was partially blocked by a cookie banner
- Word doesn't reliably embed Unbounded across all installs — display headlines on cover/CTA pages are baked as PNG; body H1/H2 fall back to system fonts on machines without Unbounded
- Source pages change frequently; cover is date-stamped "May 2026" as a freshness marker
