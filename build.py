#!/usr/bin/env python3
"""Validate data/*.json and build the static site into site/.

    python3 build.py           # validate + build
    python3 build.py --check   # validate only (CI)
"""
import html
import json
import sys
from pathlib import Path

from dalib import grade, load_all, render_page, sort_entries

ROOT = Path(__file__).parent


def main(argv: list[str]) -> int:
    entries, errors = load_all(ROOT / "data")
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print(f"{len(entries)} entries OK")
    if "--check" in argv:
        return 0
    out = ROOT / "site"
    out.mkdir(exist_ok=True)
    tpl = (ROOT / "template.html").read_text(encoding="utf-8")
    (out / "index.html").write_text(render_page(entries, tpl), encoding="utf-8")
    export = [dict(e, grade=grade(e)) for e in sort_entries(entries)]
    (out / "makers.json").write_text(json.dumps(export, indent=2, ensure_ascii=False), encoding="utf-8")
    req = (ROOT / "REQUEST_TEMPLATE.md").read_text(encoding="utf-8")
    (out / "request.html").write_text(
        "<!doctype html><meta charset=utf-8><meta name=viewport content='width=device-width'>"
        "<title>Data Act request template</title>"
        "<style>body{font-family:system-ui;max-width:52rem;margin:2rem auto;padding:0 1rem}"
        "pre{white-space:pre-wrap;background:#f4f4f4;padding:1rem}</style>"
        "<p><a href='./'>&larr; back to the directory</a></p>"
        f"<pre>{html.escape(req)}</pre>",
        encoding="utf-8",
    )
    print(f"wrote {out}/index.html, makers.json, request.html")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
