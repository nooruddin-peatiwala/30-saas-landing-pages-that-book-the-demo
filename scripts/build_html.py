#!/usr/bin/env python3
"""Render the lead-magnet HTML from examples.json + Jinja2 template."""

import json
from pathlib import Path
from jinja2 import Environment, FileSystemLoader, select_autoescape

ROOT = Path(__file__).parent.parent
EXAMPLES = ROOT / "examples.json"
TEMPLATE_DIR = ROOT / "templates"
OUT_HTML = TEMPLATE_DIR / "lead-magnet.html"


def main():
    data = json.loads(EXAMPLES.read_text())
    env = Environment(
        loader=FileSystemLoader(TEMPLATE_DIR),
        autoescape=select_autoescape(["html"]),
        trim_blocks=False,
        lstrip_blocks=False,
    )
    tpl = env.get_template("lead-magnet.html.j2")
    html = tpl.render(
        title=data["title"],
        date_label=data["date_label"],
        examples=data["examples"],
        cta_messages=data["cta_messages"],
        cta_band_idx=0,
    )
    OUT_HTML.write_text(html)
    print(f"Wrote {OUT_HTML} · {len(html):,} bytes · {len(data['examples'])} examples")


if __name__ == "__main__":
    main()
