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
needle = "<head>\n<meta charset=\"utf-8\">"
if needle not in page:
    raise SystemExit(f"head anchor not found in {html}")
base = f"{entry.parent.as_posix().rstrip('/')}/"
page = page.replace(needle, needle + f"\n<base href=\"{base}\">", 1)
Path("index.html").write_text(page, encoding="utf-8")
print(f"wrote index.html from {html} with base {base}")
PY
