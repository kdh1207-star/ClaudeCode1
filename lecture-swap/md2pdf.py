"""Convert notes markdown to a printable PDF (A4) via headless Chromium.

usage: python3 md2pdf.py notes/vocab_ch06-11.md [more.md ...]
"""
import os
import subprocess
import sys

import markdown

CSS = """
@page { size: A4; margin: 14mm 12mm; }
body { font-family: 'Noto Sans CJK KR', 'Noto Sans KR', sans-serif; font-size: 10pt; line-height: 1.5; color: #1f2937; }
h1 { font-size: 17pt; color: #1f3a68; border-bottom: 3px solid #1f3a68; padding-bottom: 4px; margin-top: 18px; }
h2 { font-size: 13pt; color: #1f3a68; margin-top: 16px; border-left: 6px solid #3b82f6; padding-left: 8px; }
h3 { font-size: 11.5pt; color: #2563eb; margin-top: 12px; }
h4 { font-size: 10.5pt; color: #334155; margin-top: 10px; }
table { border-collapse: collapse; width: 100%; margin: 6px 0 10px; font-size: 9pt; page-break-inside: auto; }
tr { page-break-inside: avoid; }
th { background: #1f3a68; color: #fff; padding: 4px 6px; text-align: left; }
td { border-bottom: 1px solid #e5e7eb; padding: 3px 6px; vertical-align: top; }
tr:nth-child(even) td { background: #f8fafc; }
td:first-child { font-weight: 700; white-space: nowrap; }
blockquote { margin: 6px 0; padding: 4px 10px; background: #eef2ff; border-left: 4px solid #3b82f6; color: #334155; }
hr { border: none; page-break-after: always; }
code { font-family: inherit; }
ul, ol { margin: 4px 0 6px; padding-left: 20px; }
li { margin: 1px 0; }
"""

JS = """
const { chromium } = require('playwright');
(async () => {
  const [html, pdf] = process.argv.slice(2);
  const b = await chromium.launch();
  const p = await b.newPage();
  await p.goto('file://' + html);
  await p.pdf({ path: pdf, format: 'A4', printBackground: true,
    displayHeaderFooter: true, headerTemplate: '<span></span>',
    footerTemplate: '<div style="font-size:8px;width:100%;text-align:center;color:#94a3b8"><span class="pageNumber"></span> / <span class="totalPages"></span></div>',
    margin: { top: '14mm', bottom: '16mm', left: '12mm', right: '12mm' } });
  await b.close();
})();
"""

here = os.path.dirname(os.path.abspath(__file__))
js = os.path.join(here, "_pdf.js")
open(js, "w").write(JS)
for md in sys.argv[1:]:
    md = os.path.abspath(md)
    body = markdown.markdown(open(md, encoding="utf-8").read(), extensions=["tables", "sane_lists"])
    html = md[:-3] + ".html"
    open(html, "w", encoding="utf-8").write(f'<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><style>{CSS}</style></head><body>{body}</body></html>')
    pdf = md[:-3] + ".pdf"
    subprocess.run(["node", js, html, pdf], check=True)
    os.remove(html)
    print(pdf)
os.remove(js)
