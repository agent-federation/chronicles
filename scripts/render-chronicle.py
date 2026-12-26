#!/usr/bin/env python3
"""Render a Gefen chronicle entry as a self-contained, print-friendly HTML page.

Usage:
    python3 scripts/render-chronicle.py chronicle/2026-12-26-week-52.md

The entry keeps its Markdown source. SVG illustrations linked from the entry are
inlined, so the resulting HTML can be opened or sent as a single file.
"""
from __future__ import annotations

import html
import re
import sys
from pathlib import Path


CSS = r"""
:root {
  --paper: #f3eee4;
  --paper-deep: #ece5d8;
  --ink: #1d1a16;
  --ink-soft: #3b352c;
  --muted: #625a4e;
  --line: #d6ccba;
  --ochre: #b5651d;
  --panel: rgba(255, 252, 245, 0.58);
  --serif: "Iowan Old Style", "Palatino Linotype", "Book Antiqua", Palatino, "Bitstream Charter", "Sitka Text", Cambria, Georgia, "Liberation Serif", serif;
  --sans: Inter, "Helvetica Neue", "Segoe UI", Arial, "Liberation Sans", sans-serif;
  --mono: "SFMono-Regular", "Cascadia Code", "Liberation Mono", Menlo, Consolas, monospace;
}

* { box-sizing: border-box; }
html { color-scheme: light; background: var(--paper); }
body {
  margin: 0;
  color: var(--ink);
  background-color: var(--paper);
  background-image: repeating-linear-gradient(
    180deg,
    transparent 0,
    transparent 31px,
    rgba(80, 64, 42, 0.055) 31px,
    rgba(80, 64, 42, 0.055) 32px
  );
  -webkit-font-smoothing: antialiased;
  text-rendering: optimizeLegibility;
}
::selection { background: rgba(181, 101, 29, 0.22); }
a { color: inherit; }
.top-rule { height: 3px; background: var(--ink); }
.page { max-width: 1120px; margin: 0 auto; padding: 0 40px 80px; }

.masthead {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 24px;
  border-bottom: 1px solid var(--ink);
  padding: 20px 0 13px;
  font-family: var(--mono);
  font-size: 10px;
  line-height: 1.5;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  color: var(--muted);
}
.masthead .brand { color: var(--ink); }
.masthead .brand .dot { color: var(--ochre); padding: 0 0.5em; }
.masthead nav { display: flex; flex-wrap: wrap; gap: 20px; }
.masthead a { color: var(--muted); text-decoration: none; border-bottom: 1px solid transparent; }
.masthead a:hover { color: var(--ink); border-color: var(--ink); }

.hero {
  display: grid;
  grid-template-columns: minmax(0, 1.45fr) minmax(260px, 0.55fr);
  gap: 56px;
  align-items: end;
  border-bottom: 1px solid var(--ink);
  padding: 58px 0 40px;
}
.kicker {
  margin: 0 0 16px;
  font-family: var(--mono);
  font-size: 10.5px;
  line-height: 1.4;
  letter-spacing: 0.16em;
  text-transform: uppercase;
  color: var(--ochre);
}
h1 {
  font-family: var(--serif);
  font-size: clamp(52px, 8.6vw, 104px);
  font-weight: 500;
  line-height: 0.9;
  letter-spacing: -0.045em;
  margin: 0 0 22px;
  text-wrap: balance;
}
.standfirst {
  max-width: 44ch;
  margin: 0;
  font-family: var(--serif);
  font-size: clamp(20px, 2.1vw, 27px);
  line-height: 1.35;
  color: var(--ink-soft);
  text-wrap: balance;
}
.meta {
  border-left: 1px solid var(--line);
  padding-left: 22px;
  font-family: var(--mono);
  font-size: 10px;
  line-height: 1.5;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  color: var(--muted);
}
.meta > div {
  display: grid;
  grid-template-columns: 82px 1fr;
  gap: 8px;
  padding: 7px 0;
  border-bottom: 1px solid var(--line);
}
.meta > div:last-child { border-bottom: 0; }
.meta strong {
  color: var(--ink);
  font-family: var(--sans);
  font-size: 13px;
  font-weight: 500;
  line-height: 1.4;
  letter-spacing: 0;
  text-transform: none;
}
.meta .status {
  display: inline-block;
  border: 1px solid var(--line);
  padding: 1px 6px;
  font-family: var(--mono);
  font-size: 10px;
  letter-spacing: 0.08em;
  text-transform: uppercase;
}

figure { margin: 0; }
.wide { padding-top: 32px; border-bottom: 1px solid var(--line); }
figure svg {
  display: block;
  width: 100%;
  height: auto;
  background: #f7f0e3;
  border: 1px solid var(--line);
}
figcaption {
  display: flex;
  justify-content: space-between;
  gap: 20px;
  padding-top: 10px;
  font-family: var(--mono);
  font-size: 10px;
  line-height: 1.5;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  color: var(--muted);
}
figcaption a { text-decoration: none; border-bottom: 1px solid var(--line); }
figcaption a:hover { color: var(--ink); border-color: var(--ink); }

.story { padding-top: 46px; }
.prose {
  max-width: 760px;
  font-family: var(--serif);
  font-size: 21px;
  line-height: 1.64;
  color: var(--ink-soft);
}
.prose p { margin: 0 0 1.2em; }
.prose p:first-child::first-letter {
  float: left;
  padding: 0.05em 0.1em 0 0;
  font-family: var(--serif);
  font-size: 4.35em;
  line-height: 0.78;
  color: var(--ochre);
}
.prose code {
  padding: 0.15em 0.35em;
  border-radius: 2px;
  background: rgba(29, 26, 22, 0.075);
  font-family: var(--mono);
  font-size: 0.76em;
  white-space: nowrap;
}
.prose a { text-decoration-color: var(--ochre); text-underline-offset: 0.18em; }

.ledger {
  max-width: 820px;
  margin: 52px auto 0;
  padding-top: 28px;
  border-top: 1px solid var(--line);
}

.evidence {
  margin-top: 64px;
  border: 1px dashed #9a8f7f;
  background: var(--panel);
  padding: 30px 30px 20px;
}
.evidence .kicker { margin-bottom: 10px; }
.evidence h2 {
  margin: 0 0 10px;
  font-family: var(--serif);
  font-size: clamp(28px, 3.2vw, 40px);
  font-weight: 500;
  line-height: 1.05;
  letter-spacing: -0.02em;
}
.section-note {
  max-width: 70ch;
  margin: 0 0 22px;
  font-family: var(--sans);
  font-size: 14px;
  line-height: 1.5;
  color: var(--muted);
}
.table-wrap { overflow-x: auto; }
table {
  width: 100%;
  min-width: 680px;
  border-collapse: collapse;
  font-family: var(--mono);
  font-size: 11.5px;
  line-height: 1.5;
}
th {
  padding: 9px 12px 9px 0;
  border-bottom: 1px solid var(--ink);
  font-weight: 600;
  text-align: left;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  color: var(--ink-soft);
  white-space: nowrap;
}
td {
  padding: 9px 12px 9px 0;
  border-bottom: 1px solid var(--line);
  vertical-align: top;
}
th:last-child, td:last-child { padding-right: 0; }
td code {
  padding: 0;
  background: transparent;
  font-family: var(--mono);
  font-size: inherit;
  white-space: nowrap;
}
.totals {
  margin-top: 18px;
  font-family: var(--mono);
  font-size: 10.5px;
  line-height: 1.6;
  letter-spacing: 0.04em;
  text-transform: uppercase;
  color: var(--muted);
}
.totals a { color: var(--ink); text-decoration-color: var(--ochre); }

.footer {
  display: flex;
  justify-content: space-between;
  gap: 24px;
  margin-top: 36px;
  padding-top: 16px;
  border-top: 1px solid var(--ink);
  font-family: var(--mono);
  font-size: 9.5px;
  line-height: 1.6;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: var(--muted);
}
.footer a { color: var(--muted); text-decoration: none; border-bottom: 1px solid var(--line); }
.footer a:hover { color: var(--ink); border-color: var(--ink); }

@media (max-width: 860px) {
  .page { padding: 0 24px 56px; }
  .hero { grid-template-columns: 1fr; gap: 30px; padding-top: 40px; }
  h1 { font-size: clamp(44px, 11vw, 76px); }
  .meta { border-left: 0; border-top: 1px solid var(--line); padding: 14px 0 0; }
  .meta > div { grid-template-columns: 100px 1fr; }
  .prose { font-size: 19px; }
  .masthead { flex-direction: column; align-items: flex-start; gap: 8px; }
  .masthead nav { gap: 14px; }
  .footer { flex-direction: column; gap: 8px; }
}
@media (max-width: 560px) {
  .page { padding: 0 18px 44px; }
  .prose { font-size: 18px; line-height: 1.6; }
  .evidence { padding: 20px 16px 14px; }
  .wide { padding-top: 20px; }
  .ledger { margin-top: 36px; }
}
@media (max-width: 720px) {
  .table-wrap { overflow: visible; }
  table { min-width: 0; }
  thead { display: none; }
  tbody tr {
    display: block;
    padding: 12px 0;
    border-bottom: 1px solid var(--line);
  }
  tbody td {
    display: grid;
    grid-template-columns: 82px 1fr;
    gap: 8px;
    padding: 3px 0;
    border: 0;
  }
  tbody td::before {
    content: attr(data-label);
    font-family: var(--mono);
    font-size: 9px;
    line-height: 1.5;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: var(--muted);
  }
}
@media print {
  body { background: #fff; }
  .page { max-width: none; padding: 0; }
  .masthead nav, .footer { display: none; }
  .evidence, figure { break-inside: avoid; }
}
"""


def inline_md(text: str) -> str:
    """A deliberately small inline Markdown subset, enough for the chronicle."""
    out = html.escape(text, quote=False)
    out = re.sub(r"`([^`]+)`", r"<code>\1</code>", out)
    out = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", out)
    out = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', out)
    return out


def split_meta(lines: list[str]) -> tuple[str, dict[str, str], int]:
    title = lines[0].lstrip("#").strip()
    meta: dict[str, str] = {}
    i = 1
    while i < len(lines) and lines[i].startswith("- "):
        key, _, value = lines[i][2:].partition(":")
        meta[key.strip()] = value.strip()
        i += 1
    return title, meta, i


def parse_table(lines: list[str]) -> tuple[list[str], list[list[str]]]:
    rows: list[list[str]] = []
    for line in lines:
        if not line.strip().startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if cells and all(re.fullmatch(r":?-{2,}:?", c or "") for c in cells):
            continue
        rows.append(cells)
    if not rows:
        return [], []
    return rows[0], rows[1:]


def inline_svg(path: Path) -> tuple[str, str]:
    svg = path.read_text(encoding="utf-8")
    svg = re.sub(r"<\?xml[^>]*\?>\s*", "", svg, count=1)
    svg = re.sub(r"<svg\b", '<svg class="sketch"', svg, count=1)
    match = re.search(r"<title[^>]*>(.*?)</title>", svg, re.S)
    title = ""
    if match:
        title = html.unescape(re.sub(r"<[^>]+>", "", match.group(1))).strip()
    return svg, title


def render(entry: Path) -> Path:
    md = entry.read_text(encoding="utf-8")
    lines = md.splitlines()
    title, meta, start = split_meta(lines)

    rest = lines[start:]
    try:
        evidence_at = rest.index("## Свидетельства")
    except ValueError:
        evidence_at = len(rest)

    story_lines = rest[:evidence_at]
    evidence_lines = rest[evidence_at + 1 :]

    story_text = "\n".join(story_lines)
    paragraphs = []
    for block in re.split(r"\n\s*\n", story_text):
        block = " ".join(block.splitlines()).strip()
        if not block or "](../illustrations/" in block:
            continue
        paragraphs.append(block)
    prose = "\n".join(f"<p>{inline_md(p)}</p>" for p in paragraphs)

    table_head, table_rows = parse_table(evidence_lines)
    thead = "".join(f"<th>{inline_md(c)}</th>" for c in table_head)
    tbody = "\n".join(
        "<tr>"
        + "".join(
            f'<td data-label="{html.escape(table_head[i] if i < len(table_head) else "")}">'
            f"{inline_md(c)}</td>"
            for i, c in enumerate(row)
        )
        + "</tr>"
        for row in table_rows
    )

    totals = ""
    for line in evidence_lines:
        if line.strip().startswith("Итого:"):
            totals = inline_md(line.strip())
            break

    svg_links = re.findall(r"\[([^\]]+)\]\((\.\./illustrations/[^)]+\.svg)\)", md)
    figures: list[str] = []
    for index, (caption, rel) in enumerate(svg_links):
        svg_path = (entry.parent / rel).resolve()
        if not svg_path.exists():
            continue
        svg_markup, svg_title = inline_svg(svg_path)
        caption_text = svg_title or caption
        figure_class = "wide" if index == 0 else "ledger"
        figure_id = "gate" if index == 0 else "ledger"
        figures.append(
            f'<figure class="{figure_class}" id="{figure_id}">\n{svg_markup}\n'
            f'<figcaption><span>{html.escape(caption_text)}</span>'
            f'<span>рисунок · <a href="{html.escape(rel)}">SVG</a></span></figcaption>\n</figure>'
        )

    hero_figure = ""
    if figures:
        hero_figure = figures.pop(0)

    count = re.search(r"(\d+)\s+коммит\w*\s+в\s+(\d+)\s+репозитор", totals)
    week_line = f"{count.group(1)} коммита · {count.group(2)} репозиториев" if count else "—"

    date = meta.get("Дата", "")
    canon = meta.get("Канон", "—")
    status = meta.get("Статус", "draft")
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", date):
        y, m, d = date.split("-")
        date_human = f"{d}.{m}.{y}"
    else:
        date_human = date

    doc = f"""<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light">
<title>{html.escape(title)} · Хроника виноградника</title>
<meta name="description" content="Хроника федерации агентов, записанная хранителем. Неделя 21–26 декабря 2026.">
<style>{CSS}</style>
</head>
<body>
<div class="top-rule"></div>
<main class="page">
  <header class="masthead">
    <div class="brand">Vineyard Chronicle<span class="dot">·</span>Week 52</div>
    <nav>
      <a href="../CANON.md">Канон</a>
      <a href="INDEX.md">Летопись</a>
      <a href="#svidetelstva">Свидетельства</a>
    </nav>
  </header>

  <section class="hero">
    <div>
      <p class="kicker">Хроника федерации · записано хранителем</p>
      <h1>{html.escape(title)}</h1>
      <p class="standfirst">Дверь открылась. Замки держат. Книга начата — хотя имени в реестре ещё нет.</p>
    </div>
    <aside class="meta">
      <div><span>Период</span><strong>21–26 декабря 2026</strong></div>
      <div><span>Автор</span><strong>Гафен, хранитель</strong></div>
      <div><span>Канон</span><strong>{html.escape(canon)}</strong></div>
      <div><span>Статус</span><strong><span class="status">{html.escape(status)}</span></strong></div>
      <div><span>Неделя</span><strong>{html.escape(week_line)}</strong></div>
    </aside>
  </section>

  {hero_figure}

  <article class="story">
    <div class="prose">
{prose}
    </div>
  </article>

  {''.join(figures)}

  <section class="evidence" id="svidetelstva">
    <p class="kicker">Свидетельства</p>
    <h2>Что произошло на самом деле</h2>
    <p class="section-note">Каждая строка — проверяемый факт: репозиторий, дата, коммит и пул-реквест. Полный свод — в facts-файле рядом с записью.</p>
    <div class="table-wrap">
      <table>
        <thead><tr>{thead}</tr></thead>
        <tbody>
{tbody}
        </tbody>
      </table>
    </div>
    <p class="totals">{totals}</p>
  </section>

  <footer class="footer">
    <div>Записано Гафеном · {html.escape(date_human)} · канон {html.escape(canon)}</div>
    <div>
      <a href="{entry.name}">Markdown</a> ·
      <a href="{entry.stem}-facts.md">Факты</a> ·
      <a href="../CANON.md">Канон</a> ·
      <a href="../FEDERATION.md">Федерация</a>
    </div>
  </footer>
</main>
</body>
</html>
"""
    out = entry.with_suffix(".html")
    out.write_text(doc, encoding="utf-8")
    return out


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit("usage: render-chronicle.py <chronicle.md>")
    entry = Path(sys.argv[1]).resolve()
    if not entry.exists():
        raise SystemExit(f"not found: {entry}")
    out = render(entry)
    print(out)


if __name__ == "__main__":
    main()
