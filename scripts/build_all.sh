#!/usr/bin/env bash
# End-to-end rebuild for the 10demo lead magnet.
# Idempotent: skips screenshots that already exist; force-regenerates everything else.

set -euo pipefail
cd "$(dirname "$0")/.."

echo "==> 1. Capture screenshots (skips already-captured)"
python3 scripts/capture.py

echo "==> 2. Render cover + CTA PNGs"
python3 scripts/render_cover.py

echo "==> 3. Render wireframe PNGs from JSON annotations"
python3 scripts/annotate.py

echo "==> 4. Assemble canonical examples.json"
python3 scripts/build_examples_json.py

echo "==> 5. Build HTML master"
python3 scripts/build_html.py

echo "==> 6. Build Markdown twin (for Pandoc)"
python3 scripts/build_md.py

echo "==> 7. Build brand-styled reference.docx"
python3 scripts/build_reference_docx.py

echo "==> 8. Render PDF (Playwright print-to-pdf)"
python3 scripts/build_pdf.py

echo "==> 9. Render DOCX (Pandoc with reference doc)"
pandoc templates/lead-magnet.md \
  --reference-doc=templates/reference.docx \
  --resource-path="screenshots:wireframes:templates:." \
  -o dist/lead-magnet.docx

echo
echo "Done."
ls -lh dist/
