# 교수님 면담 목차(md)를 HTML로 바꾼다. PDF는 Edge/Chrome 헤드리스로 인쇄한다.
# 사용: python agenda.py <목차.md> <출력.html>
import sys, re, markdown

CSS = """body{font-family:'Malgun Gothic',sans-serif;font-size:11.5pt;line-height:1.55;margin:18mm 16mm;color:#1d1d3a}
h1{font-size:18pt;color:#1b2a6b;margin:0 0 6px}h2{font-size:13.5pt;color:#1b2a6b;border-bottom:2px solid #c9c3f0;padding-bottom:3px;margin-top:18px}
h3{font-size:12pt;color:#5b4fc4}table{border-collapse:collapse;width:100%;margin:6px 0;font-size:10.5pt}
td,th{border:1px solid #c9c3f0;padding:5px 7px;vertical-align:top}th{background:#eef0ff}blockquote{margin:6px 0;padding:6px 10px;background:#f6f6fd;border-left:4px solid #5b4fc4;font-size:10.5pt}
h2{page-break-after:avoid}table{page-break-inside:auto}tr{page-break-inside:avoid} ul,ol{margin:4px 0 8px;padding-left:22px} li{margin:2px 0}"""

src, dst = sys.argv[1], sys.argv[2]
md = open(src, encoding="utf-8").read()
body = markdown.markdown(md, extensions=["tables", "nl2br"])
open(dst, "w", encoding="utf-8").write("<!DOCTYPE html><html lang='ko'><head><meta charset='utf-8'><style>" + CSS + "</style></head><body>" + body + "</body></html>")
print("html:", dst)
