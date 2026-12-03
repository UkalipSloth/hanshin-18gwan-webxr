"""한글이 그린 PDF에서 목차 항목(제목·표·그림)이 실제로 놓인 쪽을 찾아 JSON으로 쓴다.

사용: python hwpx_pages.py <원고.docx> <한글PDF> <출력.json>
- 목차 항목은 원고 docx의 'toc' 스타일 문단(제목<탭>쪽)에서 읽는다.
- 쪽번호는 PDF 각 쪽 꼬리말에 찍힌 번호(로마 숫자 또는 아라비아 숫자)를 그대로 쓴다.
- 목차 쪽(로마 숫자 쪽 가운데 '제목 … 쪽번호' 줄이 3개 이상인 쪽)은 찾는 대상에서 뺀다.
"""
import json
import re
import sys

import docx
import fitz

ROMAN = re.compile(r"^(i|ii|iii|iv|v|vi|vii|viii|ix|x|xi|xii)$")
LEADER = re.compile(r"([^\w\s])\1{3,}\s*(\d+|[ivx]+)\s*$")


def norm(s):
    return re.sub(r"\s+", "", s or "")


def toc_titles(path):
    out = []
    for p in docx.Document(path).paragraphs:
        if p.style is not None and p.style.name.lower().startswith("toc") and "\t" in p.text:
            out.append(p.text.rsplit("\t", 1)[0].strip())
    return out


def page_lines(page):
    lines = []
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            t = "".join(s["text"] for s in l["spans"])
            if t.strip():
                lines.append((l["bbox"][1], t))
    lines.sort()
    return lines


def main(docx_path, pdf_path, out_path):
    titles = toc_titles(docx_path)
    pdf = fitz.open(pdf_path)
    pages = []
    for pg in pdf:
        ls = page_lines(pg)
        h = pg.rect.height
        label = None
        for y, t in reversed(ls):          # 꼬리말: 쪽 아래쪽 15% 안의 번호
            if y > h * 0.85 and (t.strip().isdigit() or ROMAN.match(t.strip())):
                label = t.strip(); break
        nums = {round(y) for y, t in ls if y <= h * 0.85 and (t.strip().isdigit() or ROMAN.match(t.strip()))}
        toc_like = sum(1 for y, t in ls if round(y) in nums and not (t.strip().isdigit() or ROMAN.match(t.strip())))
        toc_like += sum(1 for _, t in ls if LEADER.search(t))   # 제목·점선·쪽번호가 한 줄로 읽힌 경우
        is_roman = bool(label and ROMAN.match(label))
        pages.append((label, [norm(t) for _, t in ls], is_roman and toc_like >= 3))

    keys = [norm(t) for t in titles]

    result, missing = {}, []
    for title, key in zip(titles, keys):
        pref = key[:max(8, min(len(key), 24))]
        found = None
        for label, lines, toc in pages:
            if label is None or toc:
                continue
            for i, ln in enumerate(lines):
                joined = ln + (lines[i + 1] if i + 1 < len(lines) else "")
                if ln.startswith(pref) or (len(ln) < len(pref) and joined.startswith(pref)):
                    found = label; break
            if found:
                break
        if found is None:
            missing.append(title)
        else:
            result[title] = found
    json.dump(result, open(out_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("found=%d missing=%d" % (len(result), len(missing)))
    roman = [t for t, v in result.items() if ROMAN.match(v)]
    if len(roman) > 1:   # 로마 숫자 쪽에 있어야 할 것은 '과제 한눈에 보기' 하나뿐
        print("  확인 필요(로마 숫자 쪽으로 찾음):", roman)
    for m in missing:
        print("  없음:", m)


if __name__ == "__main__":
    main(*sys.argv[1:4])
