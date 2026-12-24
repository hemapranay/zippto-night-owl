"""Render the public Markdown report to a shareable PDF using Microsoft Edge."""

from html import escape
from pathlib import Path
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "report" / "final_report.md"
OUTPUT = ROOT / "report" / "final_report.pdf"
EDGE = Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")


def inline(text):
    text = escape(text, quote=False)
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', text)
    return text


def table_cells(line):
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def render_markdown(markdown):
    lines = markdown.splitlines()
    out = []
    paragraph = []
    i = 0

    def flush_paragraph():
        if paragraph:
            out.append("<p>" + inline(" ".join(paragraph)) + "</p>")
            paragraph.clear()

    while i < len(lines):
        line = lines[i].strip()
        if not line:
            flush_paragraph()
            i += 1
            continue
        if line.startswith("|") and i + 1 < len(lines) and re.fullmatch(r"\|?[\s:|\-]+\|?", lines[i + 1].strip()):
            flush_paragraph()
            headers = table_cells(line)
            i += 2
            out.append("<table><thead><tr>" + "".join(f"<th>{inline(x)}</th>" for x in headers) + "</tr></thead><tbody>")
            while i < len(lines) and lines[i].strip().startswith("|"):
                cells = table_cells(lines[i])
                out.append("<tr>" + "".join(f"<td>{inline(x)}</td>" for x in cells) + "</tr>")
                i += 1
            out.append("</tbody></table>")
            continue
        heading = re.match(r"^(#{1,3})\s+(.*)$", line)
        if heading:
            flush_paragraph()
            level = len(heading.group(1))
            slug = "memo" if heading.group(2).strip().lower() == "cfo memo" else ""
            out.append(f'<h{level} class="{slug}">{inline(heading.group(2))}</h{level}>')
            i += 1
            continue
        numbered = re.match(r"^\d+\.\s+(.*)$", line)
        if numbered:
            flush_paragraph()
            out.append("<ol>")
            while i < len(lines):
                match = re.match(r"^\d+\.\s+(.*)$", lines[i].strip())
                if not match:
                    break
                out.append("<li>" + inline(match.group(1)) + "</li>")
                i += 1
            out.append("</ol>")
            continue
        paragraph.append(line)
        i += 1
    flush_paragraph()
    return "\n".join(out)


def main():
    if not EDGE.exists():
        raise SystemExit(f"Microsoft Edge not found at {EDGE}")
    body = render_markdown(SOURCE.read_text(encoding="utf-8"))
    html = f"""<!doctype html>
<html><head><meta charset="utf-8"><title>Zippto Night Owl Analysis Report</title>
<style>
@page {{ size: A4; margin: 15mm 16mm 16mm; }}
body {{ font-family: Arial, sans-serif; color: #18212b; font-size: 10pt; line-height: 1.38; }}
h1 {{ font-size: 22pt; line-height: 1.15; color: #102a43; margin: 0 0 18pt; }}
h2 {{ font-size: 15pt; color: #135b70; margin: 20pt 0 7pt; page-break-after: avoid; }}
h3 {{ font-size: 12pt; color: #135b70; margin: 16pt 0 6pt; page-break-after: avoid; }}
h2.memo {{ page-break-before: always; }}
p {{ margin: 0 0 8pt; }}
table {{ width: 100%; border-collapse: collapse; font-size: 8pt; margin: 7pt 0 12pt; page-break-inside: avoid; }}
th {{ background: #e7f0f3; color: #102a43; text-align: left; }}
th, td {{ border: 0.5pt solid #b7c6ce; padding: 4pt 5pt; vertical-align: top; }}
tr {{ page-break-inside: avoid; }}
ol {{ margin: 2pt 0 10pt 18pt; padding: 0; }}
li {{ margin: 0 0 4pt; }}
code {{ font-family: Consolas, monospace; font-size: 8.5pt; }}
a {{ color: #125c72; text-decoration: none; }}
</style></head><body>{body}</body></html>"""
    with tempfile.TemporaryDirectory(prefix="zippto-report-") as temp:
        html_path = Path(temp) / "final_report.html"
        profile_path = Path(temp) / "edge-profile"
        html_path.write_text(html, encoding="utf-8")
        result = subprocess.run([
            str(EDGE), "--headless=old", "--disable-gpu", "--disable-gpu-compositing",
            "--disable-software-rasterizer", "--in-process-gpu", "--no-first-run",
            "--disable-extensions", f"--user-data-dir={profile_path}", "--no-pdf-header-footer",
            f"--print-to-pdf={OUTPUT}", html_path.resolve().as_uri(),
        ], capture_output=True, text=True, timeout=120)
        if result.returncode != 0 or not OUTPUT.exists() or OUTPUT.stat().st_size < 1000:
            raise SystemExit(f"PDF render failed: {result.stderr or result.stdout}")
    print(f"Created {OUTPUT} ({OUTPUT.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
