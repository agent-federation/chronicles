#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
entry="${1:-chronicle/2026-12-26-week-52.md}"
python3 scripts/render-chronicle.py "$entry"
python3 - "$entry" <<'PY'
import sys
from pathlib import Path

entry = Path(sys.argv[1])
html = entry.with_suffix(".html")
page = html.read_text(encoding="utf-8")
lang_link = '<a class="lang" href="../en/index.html" hreflang="en" lang="en" style="border:1px solid var(--line);padding:1px 6px;color:var(--ink)">EN</a>'
nav_needle = '<a href="#svidetelstva">Свидетельства</a>'
if nav_needle in page and 'href="../en/index.html"' not in page:
    page = page.replace(nav_needle, nav_needle + "\n      " + lang_link, 1)
section_needle = '<section class="evidence" id="svidetelstva">'
if 'id="evidence"' not in page:
    page = page.replace(section_needle, '<span id="evidence"></span>\n  ' + section_needle, 1)
html.write_text(page, encoding="utf-8")
(entry.parent / "index.html").write_text(page, encoding="utf-8")
needle = "<head>\n<meta charset=\"utf-8\">"
if needle not in page:
    raise SystemExit(f"head anchor not found in {html}")
base = f"{entry.parent.as_posix().rstrip('/')}/"
page = page.replace(needle, needle + f"\n<base href=\"{base}\">", 1)
page = page.replace(
    '<a href="#svidetelstva">Свидетельства</a>',
    '<a href="/chronicles/#svidetelstva">Свидетельства</a>',
    1,
)
Path("index.html").write_text(page, encoding="utf-8")
print(f"wrote index.html from {html} with base {base}")
PY
