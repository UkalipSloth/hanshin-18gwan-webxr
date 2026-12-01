# 학교 양식(HWPX로 복사한 것)의 표지·인적사항·지도교수 확인 쪽 칸만 채우고,
# 그 뒤의 '작성 지침'과 견본 목차·본문 쪽을 지운다. 양식의 모양(글꼴·표·여백)은 건드리지 않는다.
# 사용: python hwpx_fill.py <양식복사.hwpx> <출력.hwpx>
import sys, zipfile
from lxml import etree

HP = "http://www.hancom.co.kr/hwpml/2011/paragraph"
NS = {"hp": HP}

INFO = {  # (행, 열): 값  — 인적사항 표
    (1, 1): "교수설계 이론과 생성형 AI를 활용한 WebXR 역사 교육 콘텐츠 개발",
    (3, 1): "AI·SW대학", (3, 2): "임익수", (3, 3): "0313790637",
    (5, 1): "XR콘텐츠", (5, 2): "202378223", (5, 3): "정지원",
    (6, 1): "소프트웨어융합학부", (6, 2): "202155068", (6, 3): "박주호",
}
CONFIRM = {(5, 0): "정지원", (6, 0): "박주호"}  # 지도교수 확인 표의 학생 이름 칸


def drop_lineseg(p):
    for ls in p.findall("hp:linesegarray", NS):
        p.remove(ls)  # 글자를 바꾼 문단은 줄 배치 정보를 지워 한글이 다시 계산하게 함


def set_cell(tc, text):
    p = tc.find("hp:subList/hp:p", NS)
    run = p.find("hp:run", NS)
    for t in run.findall("hp:t", NS):
        run.remove(t)
    t = etree.SubElement(run, "{%s}t" % HP)
    t.text = text
    drop_lineseg(p)


def cells(tbl):
    out = {}
    for tc in tbl.findall("hp:tr/hp:tc", NS):
        a = tc.find("hp:cellAddr", NS)
        out[(int(a.get("rowAddr")), int(a.get("colAddr")))] = tc
    return out


def replace_text(root, old, new):
    n = 0
    for t in root.iter("{%s}t" % HP):
        if t.text and old in t.text:
            t.text = t.text.replace(old, new); n += 1
            drop_lineseg(t.getparent().getparent())
    assert n == 1, (old, n)


src, dst = sys.argv[1], sys.argv[2]
zin = zipfile.ZipFile(src)
root = etree.fromstring(zin.read("Contents/section0.xml"))
paras = list(root)

# 인적사항 표가 있는 문단과 지도교수 확인 문단을 글자로 찾는다(문단 번호가 바뀌어도 되게)
def find_para(word):
    for i, p in enumerate(paras):
        if word in "".join(p.itertext()):
            return i
    raise SystemExit("양식에서 찾지 못함: " + word)

i_info = find_para("참여학생")
i_conf = find_para("[ 책임지도교수 확인 ]")
i_guide = find_para("<작성 지침>")
assert i_info < i_conf < i_guide

tbl = paras[i_info].findall(".//hp:tbl", NS)[0]
c = cells(tbl)
for k, v in INFO.items():
    set_cell(c[k], v)
replace_text(paras[i_info], "2026년    월    일", "2026년   12월    일")

tbl = paras[i_conf].findall(".//hp:tbl", NS)[0]
c = cells(tbl)
for k, v in CONFIRM.items():
    set_cell(c[k], v)
replace_text(paras[i_conf], "지도교수 :                  (인)", "지도교수 :      임 익 수      (인)")

# 작성 지침 쪽부터 끝까지(견본 목차·본문·참고문헌) 삭제 — 이 자리에 보고서 본문이 들어간다
for p in paras[i_guide:]:
    root.remove(p)

data = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)
zout = zipfile.ZipFile(dst, "w")
for item in zin.infolist():  # mimetype이 맨 앞·무압축이어야 하므로 원래 순서와 방식을 그대로 유지
    buf = data if item.filename == "Contents/section0.xml" else zin.read(item.filename)
    zout.writestr(item, buf, compress_type=item.compress_type)
zout.close()
print("채움 완료:", dst, "/ 남은 문단", len(root))
