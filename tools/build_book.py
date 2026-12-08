"""Build self-contained HTML and optional PDF from MANUSCRIPT.md on Python 3.11+."""
from __future__ import annotations
import argparse
import base64
from html import escape
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

import markdown
from markdown.extensions.toc import TocExtension

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs"

CSS = """
:root{color-scheme:light dark;--paper:#fbfcff;--surface:#fff;--ink:#142434;--muted:#41566b;--rule:#d5e0ec;--brand:#135e68;--accent:#eab454;--code:#eef4fa}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;background:var(--paper);color:var(--ink);font:17px/1.62 system-ui,'Segoe UI',sans-serif}
a{color:var(--brand);text-underline-offset:.19em}a:focus-visible,button:focus-visible,summary:focus-visible{outline:3px solid #d18419;outline-offset:4px}
.wrap{display:grid;grid-template-columns:17rem minmax(0,50rem);gap:clamp(1.25rem,5vw,4.5rem);max-width:78rem;padding:2.1rem clamp(1rem,4vw,3rem);margin:auto}
nav{position:sticky;top:1.2rem;align-self:start;max-height:calc(100dvh - 2.4rem);overflow:auto;border:1px solid var(--rule);background:var(--surface);padding:.9rem;border-radius:1rem;font-size:.87rem}
nav summary{cursor:pointer;font-weight:800;padding:.15rem .4rem;color:var(--brand)}
nav ul{padding:0;list-style:none;margin:.7rem 0 .1rem}nav li+li{margin-top:.28rem}nav li a{display:block;text-decoration:none;padding:.22rem .35rem}nav li a:hover{text-decoration:underline}
main{min-width:0}.cover{background:#10283b;color:#f8fbff;border-radius:1.25rem;padding:clamp(1.35rem,5vw,3.5rem);margin:0 0 2.6rem;overflow:hidden;position:relative;border-top:6px solid var(--accent)}
.cover h1{font:800 clamp(2.1rem,6vw,4rem)/1.08 system-ui,sans-serif;letter-spacing:-.045em;max-width:12ch;margin:.75rem 0 1.1rem}
.strap{font-weight:750;letter-spacing:.14em;text-transform:uppercase;font-size:.73rem;color:#f1bb65}.cover p{color:#dce7ef;max-width:40ch}.actions{display:flex;flex-wrap:wrap;gap:.75rem;margin-top:1.45rem}.actions a{color:#122837;background:#f2b959;border-radius:.55rem;font-weight:700;padding:.6rem .9rem;text-decoration:none}.actions .ghost{color:#edf4ff;border:1px solid #9db5c9;background:transparent}
h2,h3,h4{color:var(--ink);line-height:1.24;scroll-margin-top:1rem;overflow-wrap:anywhere}h2{font-size:1.72rem;margin:2.1rem 0 .8rem;border-top:1px solid var(--rule);padding-top:1.45rem}h3{font-size:1.32rem;margin:1.65rem 0 .55rem}h4{font-size:1.07rem}p{margin:.65rem 0 .95rem}li{overflow-wrap:anywhere}li+li{margin-top:.34rem}
pre,code{font-family:Consolas,'DejaVu Sans Mono',monospace}code{font-size:.89em;background:var(--code);padding:.1em .22em;border-radius:.18em;overflow-wrap:anywhere}pre{background:var(--code);border:1px solid var(--rule);border-radius:.7rem;padding:.87rem;overflow:auto;font-size:.91rem;line-height:1.48}pre code{padding:0;background:none;overflow-wrap:normal}.table-scroll{overflow:auto;margin:1rem 0}table{width:100%;border-collapse:collapse;font-size:.9rem}td,th{border:1px solid var(--rule);padding:.48rem .62rem;text-align:left;vertical-align:top;overflow-wrap:anywhere}th{background:var(--code)}img{max-width:100%;height:auto;display:block;margin:1.2rem auto}.trend img{width:100%;margin:.5rem auto}
 .print-toc{display:none}
footer{margin-top:2.3rem;border-top:1px solid var(--rule);padding:1rem 0;color:var(--muted);font-size:.86rem}
@media(prefers-color-scheme:dark){:root{--paper:#101d28;--surface:#132432;--ink:#e7eef7;--muted:#adc1d1;--rule:#375164;--brand:#80d7d8;--code:#193245}}
@media(max-width:830px){.wrap{display:block;padding:.75rem 1rem 2rem}nav{position:static;max-height:54vh;margin-bottom:1rem}.cover{margin-bottom:1.5rem}h2{font-size:1.55rem}table{min-width:28rem}.trend img{margin:.65rem 0}}
@page{size:A4;margin:16mm 17mm 18mm;@bottom-right{content:counter(page);font:9pt system-ui;color:#53677a}}
@media print{
 :root{color-scheme:light;--paper:#fff;--surface:#fff;--ink:#182739;--muted:#394c60;--rule:#c7d6e1;--brand:#155b66;--code:#edf3f7}
 body{font:10.5pt/1.42 system-ui,sans-serif;print-color-adjust:exact;-webkit-print-color-adjust:exact}
 .wrap{display:block;padding:0;max-width:none}nav{position:static;max-height:none;overflow:visible;margin:0 0 9pt;padding:7pt 10pt;font-size:8.7pt}nav,.actions,footer{display:none}.print-toc{display:block;margin:10pt 0 12pt;border:1px solid var(--rule);border-radius:8pt;padding:8pt 12pt;break-inside:avoid}.print-toc strong{color:var(--brand)}.print-toc ul{columns:2;column-gap:18pt;font-size:8.8pt;margin:5pt 0;padding-left:16pt}.print-toc li{break-inside:avoid;margin:0 0 3pt}.cover{border-radius:12pt;margin:0 0 12pt;padding:22pt 24pt}.cover h1{font-size:35pt;max-width:none;margin:9pt 0}.cover p{margin-bottom:0}
 h2{font-size:17pt;margin:15pt 0 6pt;padding-top:7pt}h3{font-size:13pt;margin:10pt 0 5pt}h2,h3,h4{break-after:avoid}p{margin:4pt 0 7pt;orphans:2;widows:2}
 img,.trend{break-inside:avoid;max-height:65mm}pre{white-space:pre-wrap;overflow-wrap:anywhere;padding:6pt;font-size:8.3pt;break-inside:avoid}pre code{overflow-wrap:anywhere}.table-scroll{overflow:visible}table{min-width:0;table-layout:fixed;font-size:8pt}td,th{padding:4pt;overflow-wrap:anywhere}tr{break-inside:avoid}thead{display:table-header-group}a{text-decoration:none}
}
"""

def data_svg(svg: str) -> str:
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode("utf-8")).decode("ascii")


def trend_svg(block: str) -> str:
    years = re.search(r"x-axis \[(.+)\]", block).group(1)
    xs = [int(y) for y in re.findall(r"\d{4}", years)]
    vals = [float(y) for y in re.search(r"line \[(.+)\]", block).group(1).split(",")]
    if len(xs) != len(vals) or len(xs) < 2:
        raise ValueError("Biểu đồ cần số năm và số giá trị bằng nhau")
    x0, x1, top, bot = 72, 852, 64, 302
    def point(i, v):
        return x0 + (x1-x0)*i/(len(xs)-1), bot - (bot-top)*v/70
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 920 385" role="img">',
           '<title>Người trả lời Stack Overflow cho biết đã dùng Python</title>',
           '<rect width="920" height="385" rx="16" fill="#f0f6fa"/>',
           '<g font-family="Segoe UI,Arial,sans-serif" fill="#16354c">',
           '<text x="36" y="38" font-size="27" font-weight="700">Tỷ lệ dùng Python trong khảo sát</text>']
    for v in range(0, 71, 10):
        _, y = point(0, v)
        svg.append(f'<path d="M{x0} {y:.1f}H{x1}" stroke="#bfd2df"/><text x="58" y="{y+5:.1f}" text-anchor="end" font-size="15">{v}%</text>')
    pts = " ".join(f"{x:.1f},{y:.1f}" for x,y in [point(i,v) for i,v in enumerate(vals)])
    svg.append(f'<polyline points="{pts}" fill="none" stroke="#107681" stroke-width="4" stroke-linejoin="round"/>')
    for i, (year, v) in enumerate(zip(xs, vals)):
        x,y = point(i,v)
        svg.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="#107681"/>')
        svg.append(f'<text x="{x:.1f}" y="329" text-anchor="middle" font-size="16">{year}</text>')
        if i in {0, len(xs)-1}:
            label = f"{v:.1f}".replace(".", ",") + "%"
            svg.append(f'<text x="{x:.1f}" y="{y-14:.1f}" text-anchor="middle" font-size="18" font-weight="700">{label}</text>')
    svg.extend(['<text x="36" y="362" font-size="16">Nguồn: Stack Overflow Developer Survey · Câu hỏi chọn nhiều đáp án</text>', '</g></svg>'])
    return "".join(svg)


def render(source: str) -> str:
    chart = re.compile(r"^~~~mermaid\n(xychart-beta\n.*?)^~~~$", flags=re.M|re.S)
    def replace_chart(match):
        alt = "Biểu đồ Stack Overflow: tỷ lệ dùng Python qua từng năm, có bảng số liệu ngay sau hình."
        return f'\n<figure class="trend"><img alt="{alt}" src="{data_svg(trend_svg(match.group(1)))}"></figure>\n'
    source, count = chart.subn(replace_chart, source)
    if count != 1:
        raise ValueError("Không tìm thấy đúng một biểu đồ lịch sử")
    source = re.sub(r"^# .+\n\n\*\*Bản [^\n]+\*\*\n\n", "", source, count=1)
    source = re.sub(r"^\*\*Mục lục:\*\*.+\n", "", source, count=1, flags=re.M)
    renderer = markdown.Markdown(extensions=["fenced_code", "tables", TocExtension(toc_depth="2-2")])
    body = renderer.convert(source)
    if len(renderer.toc_tokens) != 19:
        raise ValueError(f"Mục lục không đủ: {len(renderer.toc_tokens)} đề mục")
    def embed(match):
        name = match.group(1)
        return 'src="' + data_svg((ROOT / "images" / name).read_text(encoding="utf-8")) + '"'
    body, count = re.subn(r'src="images/([a-z-]+\.svg)"', embed, body)
    if count != 8:
        raise ValueError(f"Thiếu hình minh họa: {count}/8")
    body = re.sub(r"(<table>[\s\S]*?</table>)", r'<div class="table-scroll">\1</div>', body)
    toc = "".join(f'<li><a href="#{escape(t["id"])}">{escape(t["name"])}</a></li>' for t in renderer.toc_tokens)
    return f'''<!doctype html><html lang="vi"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="Sách lập trình Python tiếng Việt: 16 chương, ví dụ và dự án SQLite.">
<title>Lập trình Python: Từ cơ bản đến thực chiến</title><style>{CSS}</style></head>
<body><div class="wrap"><nav aria-label="Mục lục"><details open><summary>Mục lục</summary><ul>{toc}</ul></details></nav>
<main id="top"><header class="cover"><div class="strap">Giáo trình thực hành · Bản 0.1</div><h1>Lập trình Python</h1><p><strong>Từ cơ bản đến thực chiến</strong></p><p>Học từ dòng lệnh đầu tiên đến dự án Sổ nhỏ. 16 chương, có bài tập, lời giải và ví dụ chạy bằng Python 3.11+.</p><div class="actions"><a href="lap-trinh-python.pdf">Tải PDF</a><a class="ghost" href="https://github.com/phamtuanchip/python_book">Mã nguồn GitHub</a></div></header>
<div class="print-toc"><strong>Mục lục</strong><ul>{toc}</ul></div>{body}<footer><a href="#top">Về đầu sách ↑</a> · Mã và dữ liệu mẫu có trong repository.</footer></main></div>
<script>if(matchMedia("(max-width:830px)").matches)document.querySelector("details").open=false;</script></body></html>'''


def browser_path(override):
    if override:
        return override
    for name in ("chromium", "google-chrome", "msedge"):
        found = shutil.which(name)
        if found:
            return found
    for root in (os.getenv("ProgramFiles(x86)"), os.getenv("ProgramFiles")):
        if root:
            for path in ("Microsoft/Edge/Application/msedge.exe", "Google/Chrome/Application/chrome.exe"):
                found = Path(root) / path
                if found.is_file():
                    return str(found)
    raise RuntimeError("Không tìm thấy Edge/Chrome. Truyền --browser.")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pdf", action="store_true")
    parser.add_argument("--browser")
    args = parser.parse_args()
    OUT.mkdir(exist_ok=True)
    target = OUT / "index.html"
    target.write_text(render((ROOT / "MANUSCRIPT.md").read_text(encoding="utf-8")), encoding="utf-8")
    (OUT / ".nojekyll").touch()
    if args.pdf:
        pdf = OUT / "lap-trinh-python.pdf"
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
            subprocess.run([browser_path(args.browser), "--headless", f"--user-data-dir={profile}",
                            "--disable-gpu", "--no-first-run", "--no-pdf-header-footer",
                            f"--print-to-pdf={pdf}", target.as_uri()], check=True, timeout=90)
        if not pdf.is_file() or pdf.read_bytes()[:5] != b"%PDF-":
            raise OSError("Không tạo được PDF")
    print("HTML:", target)
    if args.pdf:
        print("PDF:", pdf)


if __name__ == "__main__":
    main()
