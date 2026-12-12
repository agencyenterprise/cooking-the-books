"""Render SUBMISSION.md to a two-page PDF with headless Chrome. Usage: make_pdf.py SUBMISSION.md out.pdf"""
import html, pathlib, re, subprocess, sys

src, out = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve()
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

def inline(t: str) -> str:
    t = html.escape(t, quote=False)
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    return re.sub(r"`(.+?)`", r"<code>\1</code>", t)

body, lines, i = [], src.read_text().splitlines(), 0
while i < len(lines):
    ln = lines[i]
    if not ln.strip():
        i += 1
    elif ln.startswith("# "):
        body.append(f"<h1>{inline(ln[2:])}</h1>"); i += 1
    elif ln.startswith("## "):
        body.append(f"<h2>{inline(ln[3:])}</h2>"); i += 1
    elif ln.startswith("!["):
        m = re.match(r"!\[(.*?)\]\((.*?)\)", ln)
        body.append(f'<img src="{(src.parent / m.group(2)).as_uri()}" alt="{html.escape(m.group(1))}">'); i += 1
    elif ln.startswith("|"):
        rows = []
        while i < len(lines) and lines[i].startswith("|"):
            rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")]); i += 1
        head, data = rows[0], rows[2:]
        body.append("<table><tr>" + "".join(f"<th>{inline(c)}</th>" for c in head) + "</tr>"
                    + "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in data) + "</table>")
    else:
        para = []
        while i < len(lines) and lines[i].strip() and not lines[i].startswith(("#", "|", "![")):
            para.append(lines[i]); i += 1
        body.append(f"<p>{inline(' '.join(para))}</p>")

CSS = """
@page { size: Letter; margin: 0.5in 0.55in; }
body { font: 8.6pt/1.3 -apple-system, 'Helvetica Neue', Helvetica, Arial, sans-serif; color: #191919; margin: 0; }
h1 { font-size: 19pt; margin: 0 0 2pt; }
h1 + p { font-size: 10.5pt; margin: 0 0 2pt; }
h1 + p + p { color: #666; margin: 0 0 6pt; }
h2 { font-size: 10pt; margin: 7pt 0 2pt; break-after: avoid; }
p { margin: 0 0 4pt; }
img { width: 100%; margin: 2pt 0 4pt; break-inside: avoid; }
table { border-collapse: collapse; width: 100%; margin: 2pt 0 4pt; break-inside: avoid; }
th, td { text-align: left; padding: 1.5pt 6pt 1.5pt 0; border-bottom: 0.5pt solid #ddd; vertical-align: top; }
th { color: #666; font-weight: 600; }
.cols { column-count: 2; column-gap: 18pt; }
code { font-size: 8pt; }
"""
# Title block and figure span the page; the rest flows in two columns.
k = next(j for j, b in enumerate(body) if b.startswith("<h2>"))
fig = next(j for j, b in enumerate(body) if b.startswith("<img"))
doc = ("<!doctype html><meta charset='utf-8'><style>" + CSS + "</style>" + "".join(body[:k])
       + "<div class='cols'>" + "".join(body[k:fig]) + "</div>" + body[fig]
       + "<div class='cols'>" + "".join(body[fig + 1:]) + "</div>")
tmp = out.with_suffix(".html"); tmp.write_text(doc)
subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={out}", tmp.as_uri()],
               check=True, capture_output=True)
print(out)
