# 워드 목차를 한글로 옮기면 쪽번호가 워드 기준으로 남는다. 한글에서 다시 쪽을 나눈 PDF를 읽어
# 목차·표 목차·그림 목차의 쪽번호를 실제 쪽번호로 바꾸고, 목차 구역의 쪽번호를 로마 숫자(i, ii…)로 한다.
# 사용: python hwpx_toc.py <입력.hwpx> <같은 문서를 한글로 내보낸.pdf> <출력.hwpx> [--check]
#   --check: 고치지 않고 목차 쪽번호와 실제 쪽번호가 모두 같은지만 확인
import sys, re, zipfile
import pymupdf
from lxml import etree

HP = "http://www.hancom.co.kr/hwpml/2011/paragraph"
NS = {"hp": HP}
ROMAN = ["", "i", "ii", "iii", "iv", "v", "vi", "vii", "viii", "ix", "x", "xi", "xii", "xiii", "xiv", "xv"]
norm = lambda s: re.sub(r"\s+", "", s or "")


def printed_numbers(doc):
    """각 쪽 아래쪽 가운데에 찍힌 쪽번호를 읽는다(없으면 None)."""
    out = []
    for p in doc:
        h, w = p.rect.height, p.rect.width
        # 아래 10% 안에서 가운데에 홀로 있는 숫자 중 가장 아래 것 = 쪽번호
        cand = [wd for wd in p.get_text("words") if wd[1] > h * 0.9 and re.fullmatch(r"\d+|[ivx]+", wd[4])
                and abs((wd[0] + wd[2]) / 2 - w / 2) < w * 0.06]
        out.append(max(cand, key=lambda wd: wd[3])[4] if cand else None)
    return out


def page_map(pdf):
    doc = pymupdf.open(pdf)
    nums = printed_numbers(doc)
    texts = [norm(p.get_text()) for p in doc]
    # 목차 쪽(점선 줄이 많은 쪽)은 찾기에서 뺀다
    is_toc = [t.count("···") + t.count("……") >= 3 for t in texts]
    # 쪽번호가 1로 시작하는 구역이 두 번 나온다: 목차 구역(로마 숫자), 본문 구역
    ones = [i for i, n in enumerate(nums) if n in ("1", "i")]
    toc_start, body_start = ones[0], ones[1]
    def label(i):
        n = nums[i]
        if n is None: return None
        if toc_start <= i < body_start and n.isdigit():
            return ROMAN[int(n)]
        return n
    return texts, is_toc, label, len(doc)


def toc_entries(root):
    """목차 문단: (문단, 제목, 쪽번호 hp:t)"""
    out = []
    for p in root.iter("{%s}p" % HP):
        ts = p.findall("hp:run/hp:t", NS)
        if len(ts) < 2 or p.find("hp:run/hp:t/hp:tab", NS) is None:
            continue
        title = norm("".join(ts[0].itertext()))
        num_t = next((t for t in ts[1:] if re.fullmatch(r"\d+|[ivx]+", (t.text or "").strip())), None)
        if title and num_t is not None:
            out.append((p, title, num_t))
    return out


src, pdf, dst = sys.argv[1], sys.argv[2], sys.argv[3]
check = "--check" in sys.argv
texts, is_toc, label, npages = page_map(pdf)
zin = zipfile.ZipFile(src)
names = sorted(n for n in zin.namelist() if re.fullmatch(r"Contents/section\d+\.xml", n))
roots = {n: etree.fromstring(zin.read(n)) for n in names}

bad, changed, cursor, last_group = [], 0, 0, None
touched = set()  # 실제로 바꾼 구역만 다시 쓴다(나머지는 원본 그대로)
for n in names:
    for p, title, num_t in toc_entries(roots[n]):
        group = "표" if title.startswith("<표") else "그림" if title.startswith("[그림") else "목차"
        if group != last_group:
            cursor, last_group = 0, group   # 목록이 바뀌면 처음부터 다시 찾음
        found = None
        for i in range(cursor, npages):
            if not is_toc[i] and title in texts[i]:
                found = i; break
        if found is None:
            bad.append("못 찾음: " + title); continue
        cursor = found
        want = label(found)
        if (num_t.text or "").strip() != want:
            if check:
                bad.append("다름: %s (목차 %s, 실제 %s)" % (title, num_t.text, want))
            else:
                num_t.text = want; changed += 1; touched.add(n)

print("목차 항목 %d개 확인" % sum(len(toc_entries(r)) for r in roots.values()))
if check:
    print("목차 확인:", "모두 일치" if not bad else "\n".join(bad))
    sys.exit(1 if bad else 0)

# 목차 구역(목차 제목이 있는 구역)의 쪽번호 형식을 로마 숫자로
for n in names:
    xml = etree.tostring(roots[n], encoding="unicode")
    if "목    차" in xml or "목 차" in xml:
        for an in roots[n].iter("{%s}autoNum" % HP):
            if an.get("numType") == "PAGE":
                an.find("hp:autoNumFormat", NS).set("type", "ROMAN_SMALL"); touched.add(n)
        break

zout = zipfile.ZipFile(dst, "w")
for item in zin.infolist():
    buf = etree.tostring(roots[item.filename], xml_declaration=True, encoding="UTF-8", standalone=True) if item.filename in touched else zin.read(item.filename)
    zout.writestr(item, buf, compress_type=item.compress_type)
zout.close()
print("목차 쪽번호 %d곳 고침" % changed + ("" if not bad else "\n" + "\n".join(bad)))
