# 학교 양식([서식 2] 최종보고서(장기).hwp)의 앞쪽 3장을 Word에서 똑같이 만든다.
#   1) 표지  2) 인적사항(보고 문구·날짜 포함)  3) 책임지도교수 확인
# 크기·글꼴·색은 양식 원본(HWPX로 복사한 것)의 값을 그대로 옮겼다.
#   양식 글꼴: 함초롬돋움(= HCR Dotum), 표지 왼쪽 위 상자만 맑은 고딕
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT, WD_ROW_HEIGHT_RULE
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, Cm, Mm, RGBColor
from docbuild import _font

DOTUM, GOTHIC = "HCR Dotum", "맑은 고딕"
RED = RGBColor(0xFF, 0x00, 0x00)
AL = {"c": WD_ALIGN_PARAGRAPH.CENTER, "l": WD_ALIGN_PARAGRAPH.LEFT, "r": WD_ALIGN_PARAGRAPH.RIGHT, "j": WD_ALIGN_PARAGRAPH.JUSTIFY}


def _para(p, parts, align="c", before=0, after=0, line=1.0):
    """parts: [(글자, 크기pt, 굵게, 빨강, 글꼴)]"""
    pf = p.paragraph_format
    pf.first_line_indent = Pt(0); pf.left_indent = Pt(0)
    pf.space_before, pf.space_after, pf.line_spacing = Pt(before), Pt(after), line
    p.alignment = AL[align]
    for text, size, bold, red, face in parts:
        r = p.add_run(text)
        r.font.size = Pt(size); r.font.bold = bold
        if red:
            r.font.color.rgb = RED
        _font(r._r.get_or_add_rPr(), face)
    return p


def _borders(el_pr, tag, spec):
    """spec: {"top": (굵기 1/8pt, 종류, 색), ...}"""
    b = el_pr.find(qn(tag))
    if b is None:
        b = OxmlElement(tag); el_pr.append(b)
    for side, (sz, val, color) in spec.items():
        e = OxmlElement("w:" + side)
        e.set(qn("w:val"), val); e.set(qn("w:sz"), str(sz)); e.set(qn("w:space"), "0"); e.set(qn("w:color"), color)
        b.append(e)


def _table(container, widths_cm, heights_cm, outer=12, inner=4):
    """칸 너비·줄 높이를 고정한 표. 바깥선 outer, 안쪽선 inner(1/8pt)."""
    t = container.add_table(rows=len(heights_cm), cols=len(widths_cm))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    tblPr = t._tbl.tblPr
    tw = OxmlElement("w:tblW"); tw.set(qn("w:w"), str(int(sum(widths_cm) * 567))); tw.set(qn("w:type"), "dxa"); tblPr.append(tw)
    lay = OxmlElement("w:tblLayout"); lay.set(qn("w:type"), "fixed"); tblPr.append(lay)
    mar = OxmlElement("w:tblCellMar")
    for side, v in (("left", 80), ("right", 80), ("top", 0), ("bottom", 0)):
        e = OxmlElement("w:" + side); e.set(qn("w:w"), str(v)); e.set(qn("w:type"), "dxa"); mar.append(e)
    tblPr.append(mar)
    line = lambda w: (w, "single", "000000")
    _borders(tblPr, "w:tblBorders", {"top": line(outer), "left": line(outer), "bottom": line(outer), "right": line(outer),
                                       "insideH": line(inner), "insideV": line(inner)})
    for gc, w in zip(t._tbl.tblGrid.findall(qn("w:gridCol")), widths_cm):
        gc.set(qn("w:w"), str(int(w * 567)))
    for row, h in zip(t.rows, heights_cm):
        row.height = Cm(h); row.height_rule = WD_ROW_HEIGHT_RULE.EXACTLY
        for c, w in zip(row.cells, widths_cm):
            c.width = Cm(w); c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    return t


def _cell(c, parts, align="c", before=0, after=0, line=1.0, valign="c"):
    p = c.paragraphs[0]
    _para(p, parts, align, before, after, line)
    c.vertical_alignment = {"c": WD_CELL_VERTICAL_ALIGNMENT.CENTER, "t": WD_CELL_VERTICAL_ALIGNMENT.TOP}[valign]
    return p


def build_front(D, logo, info):
    """D: docbuild.Doc, logo: 한신대학교 로고 그림 경로, info: 과제·교수·학생 정보(dict)"""
    d = D.d
    D.no_number_first_section()

    # ---------------- 1) 표지 ----------------
    box = _table(d, [4.02], [0.65, 0.65], outer=8, inner=4)
    box.alignment = WD_TABLE_ALIGNMENT.LEFT
    _cell(box.cell(0, 0), [("혁신 13 - 2", 10, True, False, GOTHIC)])
    _cell(box.cell(1, 0), [("교수학습지원센터", 10, True, False, GOTHIC)])
    _para(d.add_paragraph(), [("2026학년도 2학기", 21, True, False, DOTUM)], before=96)
    _para(d.add_paragraph(), [("PD학기제 최종보고서", 41, True, False, DOTUM)], before=4)
    _para(d.add_paragraph(), [("2026.12.", 17, True, False, DOTUM)], before=184)
    p = _para(d.add_paragraph(), [], before=124)
    p.add_run().add_picture(logo, width=Mm(65.2))
    p.add_run().add_break(WD_BREAK.PAGE)   # 같은 문단에서 쪽을 넘겨 빈 쪽이 생기지 않게

    # ---------------- 2) 인적사항 ----------------
    W = [2.83, 4.37, 4.37, 4.37]
    H = [1.45] + [0.82] * 9 + [11.92]
    t = _table(d, W, H)
    n = lambda txt, b=False: [(txt, 11, b, False, DOTUM)]
    t.cell(0, 0).merge(t.cell(0, 3)); _cell(t.cell(0, 0), [("2026학년도 2학기 PD학기제 최종보고서", 14, True, False, DOTUM)])
    _cell(t.cell(1, 0), n("과제명", True)); t.cell(1, 1).merge(t.cell(1, 3)); _cell(t.cell(1, 1), n(info["title"]))
    _cell(t.cell(2, 0), n("지도교수", True))
    for j, s in enumerate(("소 속", "성 명", "연락처")): _cell(t.cell(2, j + 1), n(s))
    _cell(t.cell(3, 0), n("책임지도교수"))
    for j, s in enumerate(info["prof"]): _cell(t.cell(3, j + 1), n(s))
    t.cell(4, 0).merge(t.cell(9, 0)); _cell(t.cell(4, 0), n("참여학생", True))
    for j, s in enumerate(("학과/전공", "학번", "이름")): _cell(t.cell(4, j + 1), n(s))
    for i, st in enumerate(info["students"]):
        for j, s in enumerate(st): _cell(t.cell(5 + i, j + 1), n(s))
    for i in range(5, 10):   # 빈 칸도 글꼴을 맞춰 둠
        for j in range(1, 4):
            if not t.cell(i, j).text: _cell(t.cell(i, j), n(""))
    t.cell(10, 0).merge(t.cell(10, 3))
    last = t.cell(10, 0)
    _cell(last, [("2026-2학기 PD학기제 최종보고서를 다음과 같이 보고합니다.", 12, False, False, DOTUM)], before=0, valign="t")
    last.paragraphs[0].paragraph_format.space_before = Pt(82)   # 양식처럼 칸의 위쪽 4분의 1쯤
    _para(last.add_paragraph(), [(info["date"], 12, False, False, DOTUM)], before=70)
    D.page_break()

    # ---------------- 3) 책임지도교수 확인 ----------------
    W2 = [2.96, 12.94]
    H2 = [1.25, 0.59, 8.98, 0.59, 0.79, 1.59, 1.59, 1.59, 1.59, 1.52, 2.22]
    c = _table(d, W2, H2)
    for r in (1, 3):   # 안내 글이 두 줄이 되면 칸이 늘어나게
        c.rows[r].height_rule = WD_ROW_HEIGHT_RULE.AT_LEAST
    for r in (0, 1, 2, 3, 10):
        c.cell(r, 0).merge(c.cell(r, 1))
    _cell(c.cell(0, 0), [("[ 책임지도교수 확인 ]", 16, True, False, DOTUM)])
    _cell(c.cell(1, 0), [("과제에 대한 총평 ", 11, True, False, DOTUM), ("(과제 전반에 대한 피드백을 작성해주십시오)", 11, False, True, DOTUM)], align="j", line=1.0)
    cell = c.cell(2, 0); cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.TOP
    _para(cell.paragraphs[0], [], before=6, line=1.0)
    guide = _table(cell, [15.34], [2.03], outer=4, inner=4)
    gpr = guide._tbl.tblPr
    for e in gpr.findall(qn("w:tblBorders")): gpr.remove(e)
    _borders(gpr, "w:tblBorders", {s: (4, "dashed", "808080") for s in ("top", "left", "bottom", "right")})
    guide.rows[0].height_rule = WD_ROW_HEIGHT_RULE.AT_LEAST   # 안내 세 줄이 잘리지 않게
    g = guide.cell(0, 0); g.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.TOP
    _para(g.paragraphs[0], [("(작성 요령) 삭제 후 작성하세요", 10, False, True, DOTUM)], align="j", before=4, line=1.3)
    _para(g.add_paragraph(), [("- 과제 전체, 학생 개인에 대한 피드백을 작성해주십시오.", 10, False, True, DOTUM)], align="j", line=1.3)
    _para(g.add_paragraph(), [("- 전체 글자 수 500자 내외(과제 총평, 학생 개별 피드백 포함)로 작성해주십시오.", 10, False, True, DOTUM)], align="j", line=1.3)
    _cell(c.cell(3, 0), [("학생에 대한 개별 피드백 ", 11, True, False, DOTUM), ("(학생 개인의 과제 수행 내용, 과정, 결과 등에 대한 피드백을 작성해주십시오)", 11, False, True, DOTUM)], align="j")
    _cell(c.cell(4, 0), n("학생이름", True)); _cell(c.cell(4, 1), n("피드백 내용", True))
    for i, st in enumerate(info["students"]):
        _cell(c.cell(5 + i, 0), n(st[2], True))
    _cell(c.cell(10, 0), [(info["sign"], 11, True, False, DOTUM)], align="r")
    c.cell(10, 0).paragraphs[0].paragraph_format.right_indent = Pt(4)
