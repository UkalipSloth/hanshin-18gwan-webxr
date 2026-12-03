# -*- coding: utf-8 -*-
"""PD학기제 최종보고서 양식 규격을 적용하는 python-docx 도우미.

규격([서식 2] 작성 지침):
  A4, 여백 위20·아래15·좌우25mm, 머리말·꼬리말 15mm
  휴먼명조 / 큰제목 16pt · 중간제목 14pt · 본문 12pt · 각주 10pt · 표 11pt
  들여쓰기 3space, 줄 간격 160%, 장평 100%, 양쪽 정렬
"""
import re
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Mm, Pt, RGBColor, Cm
from docx.enum.style import WD_STYLE_TYPE

FONT = "휴먼명조"
BODY_PT, H1_PT, H2_PT, H3_PT, TABLE_PT, NOTE_PT = 12, 16, 14, 12, 11, 10
LINE = 1.6
INDENT = Pt(18)   # 3칸(반각 공백 3개 ≈ 18pt)


def _font(run_or_style_font_el, name=FONT):
    """eastAsia 글꼴까지 지정 (한글이 실제로 휴먼명조로 표시되도록)."""
    rpr = run_or_style_font_el
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    for a in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
        if rfonts.get(qn(a)) is not None:
            del rfonts.attrib[qn(a)]
    for a in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rfonts.set(qn(a), name)


def _set_style(style, size, bold=False, align=None, indent=None, before=0, after=0, keep_next=False, line=LINE):
    style.font.name = FONT
    style.font.size = Pt(size)
    style.font.bold = bold
    style.font.color.rgb = RGBColor(0, 0, 0)
    style.font.italic = False
    _font(style.element.get_or_add_rPr())
    pf = style.paragraph_format
    pf.line_spacing = line
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    if align is not None:
        pf.alignment = align
    if indent is not None:
        pf.first_line_indent = indent
    pf.keep_with_next = keep_next
    pf.widow_control = True


class Doc:
    def __init__(self, simple_caption=False, paper_style=False):
        self.simple = simple_caption  # 소논문: <표 1>, <그림 1> 연속 번호
        # 보고서(논문 흐름 참고): 표·그림 제목을 작게(10pt), 표 아래·그림 아래에 '자료:' 줄을 작게(9pt)
        self.paper = paper_style
        self.d = Document()
        self.chapter = 0
        self.fig_n = 0
        self.tab_n = 0
        self.figs, self.tabs = [], []
        s = self.d.sections[0]
        self._page(s)
        st = self.d.styles
        dd = self.d.styles.element.find(qn("w:docDefaults"))
        if dd is not None:
            rpd = dd.find(qn("w:rPrDefault"))
            if rpd is not None and rpd.find(qn("w:rPr")) is not None:
                _font(rpd.find(qn("w:rPr")))
            # 한글과 같게: 한글↔영문·숫자 사이에 Word가 자동으로 넣는 간격을 끔 ("2026 학년도" → "2026학년도")
            ppd = dd.find(qn("w:pPrDefault"))
            if ppd is None:
                ppd = OxmlElement("w:pPrDefault"); dd.append(ppd)
            ppr = ppd.find(qn("w:pPr"))
            if ppr is None:
                ppr = OxmlElement("w:pPr"); ppd.append(ppr)
            for tag in ("w:autoSpaceDE", "w:autoSpaceDN"):
                e = ppr.find(qn(tag))
                if e is None:
                    e = OxmlElement(tag); ppr.append(e)
                e.set(qn("w:val"), "0")
        _set_style(st["Normal"], BODY_PT, align=WD_ALIGN_PARAGRAPH.JUSTIFY, indent=INDENT)
        _set_style(st["Heading 1"], H1_PT, bold=True, align=WD_ALIGN_PARAGRAPH.LEFT, indent=Pt(0), before=6, after=10, keep_next=True)
        _set_style(st["Heading 2"], H2_PT, bold=True, align=WD_ALIGN_PARAGRAPH.LEFT, indent=Pt(0), before=10, after=4, keep_next=True)
        _set_style(st["Heading 3"], H3_PT, bold=True, align=WD_ALIGN_PARAGRAPH.LEFT, indent=Pt(0), before=6, after=2, keep_next=True)
        _set_style(st["Heading 4"], H3_PT, bold=True, align=WD_ALIGN_PARAGRAPH.LEFT, indent=Pt(0), before=4, after=2, keep_next=True)
        for name in ("Heading 1", "Heading 2", "Heading 3", "Heading 4"):
            st[name].element.get_or_add_rPr()
        cap_pt = NOTE_PT if paper_style else TABLE_PT
        self.cap_tab = self._new_style("표제목", cap_pt, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, before=8, after=3, keep_next=True)
        self.cap_fig = self._new_style("그림제목", cap_pt, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, before=2, after=2 if paper_style else 10, keep_next=paper_style)
        self.src = self._new_style("자료", 9, align=WD_ALIGN_PARAGRAPH.LEFT, after=8, line=1.2)
        self.src.font.color.rgb = RGBColor(0x55, 0x55, 0x55)
        self.toc_title = self._new_style("목차제목", H1_PT, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, before=6, after=10)
        self.cell = self._new_style("표본문", TABLE_PT, align=WD_ALIGN_PARAGRAPH.LEFT, line=1.3)
        self.note = self._new_style("주석", NOTE_PT, align=WD_ALIGN_PARAGRAPH.LEFT, line=1.3)
        self.bul = self._new_style("글머리", BODY_PT, align=WD_ALIGN_PARAGRAPH.JUSTIFY)
        self.bul.paragraph_format.left_indent = Pt(30)
        self.bul.paragraph_format.first_line_indent = Pt(-12)
        for i in (1, 2, 3):
            # TOC 스타일도 휴먼명조
            try:
                _set_style(st["TOC %d" % i], BODY_PT, indent=Pt(0), line=1.3)
                st["TOC %d" % i].paragraph_format.left_indent = Pt(18 * (i - 1))
            except KeyError:
                sty = st.add_style("TOC %d" % i, WD_STYLE_TYPE.PARAGRAPH)
                _set_style(sty, BODY_PT, indent=Pt(0), line=1.3)
                sty.paragraph_format.left_indent = Pt(18 * (i - 1))

    def _new_style(self, name, size, bold=False, align=None, before=0, after=0, keep_next=False, line=LINE):
        sty = self.d.styles.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
        sty.base_style = self.d.styles["Normal"]
        _set_style(sty, size, bold=bold, align=align, indent=Pt(0), before=before, after=after, keep_next=keep_next, line=line)
        return sty

    @staticmethod
    def _page(s):
        s.page_width, s.page_height = Mm(210), Mm(297)
        # 양식(한글)의 위 20·아래 15·좌우 25·머리말 15·꼬리말 15mm를 Word로 옮긴 값.
        # 한글은 '위 여백 → 머리말 → 본문' 순이라 본문이 위에서 35mm, 아래에서 30mm에서 시작·끝난다.
        s.top_margin, s.bottom_margin = Mm(35), Mm(30)
        s.left_margin, s.right_margin = Mm(25), Mm(25)
        s.header_distance, s.footer_distance = Mm(20), Mm(15)

    # ---------- 인라인 서식: **굵게** ----------
    def _runs(self, p, text, size=None, bold=None):
        for i, part in enumerate(re.split(r"(\*\*.+?\*\*)", text)):
            if not part:
                continue
            b = part.startswith("**") and part.endswith("**")
            r = p.add_run(part[2:-2] if b else part)
            if b or bold:
                r.bold = True
            if size:
                r.font.size = Pt(size)
        return p

    # ---------- 블록 ----------
    def H1(self, text, number=True, new_page=True):
        if new_page and len(self.d.paragraphs) > 0:
            self.page_break()
        if number:
            self.chapter += 1
            if not self.simple:
                self.fig_n = self.tab_n = 0
        return self.d.add_paragraph(text, style="Heading 1")

    def H2(self, text):
        return self.d.add_paragraph(text, style="Heading 2")

    def H3(self, text):
        return self.d.add_paragraph(text, style="Heading 3")

    def H4(self, text):
        return self.d.add_paragraph(text, style="Heading 4")

    def P(self, text, align=None, size=None, indent=True, bold=None, before=None, after=None, style=None):
        p = self.d.add_paragraph(style=style)
        self._runs(p, text, size=size, bold=bold)
        if align == "center":
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        elif align == "right":
            p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        elif align == "left":
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        if not indent:
            p.paragraph_format.first_line_indent = Pt(0)
        if before is not None:
            p.paragraph_format.space_before = Pt(before)
        if after is not None:
            p.paragraph_format.space_after = Pt(after)
        return p

    def B(self, text, mark="•"):
        p = self.d.add_paragraph(style=self.bul)
        self._runs(p, mark + " " + text)
        return p

    def NOTE(self, text):
        p = self.d.add_paragraph(style=self.note)
        self._runs(p, text)
        return p

    def FILL(self, text):
        """[기입] 자리 — 노란 형광으로 눈에 띄게."""
        p = self.d.add_paragraph()
        r = p.add_run("[기입] " + text)
        r.font.highlight_color = 7  # yellow
        p.paragraph_format.first_line_indent = Pt(0)
        return p

    def page_break(self):
        p = self.d.add_paragraph()
        p.paragraph_format.first_line_indent = Pt(0)
        p.paragraph_format.line_spacing = 1.0
        p.add_run().add_break(WD_BREAK.PAGE)

    def blank(self, n=1):
        for _ in range(n):
            p = self.d.add_paragraph()
            p.paragraph_format.first_line_indent = Pt(0)

    # ---------- 표 ----------
    def _cell_text(self, cell, text, bold=False, align="left", shade=None, size=TABLE_PT):
        cell.text = ""
        lines = str(text).split("\n")
        p = cell.paragraphs[0]
        p.style = self.cell
        for i, line in enumerate(lines):
            if i:
                p = cell.add_paragraph(style=self.cell)
            self._runs(p, line, size=size, bold=bold)
            p.alignment = {"left": WD_ALIGN_PARAGRAPH.LEFT, "center": WD_ALIGN_PARAGRAPH.CENTER,
                           "justify": WD_ALIGN_PARAGRAPH.JUSTIFY}[align]
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        if shade:
            tcPr = cell._tc.get_or_add_tcPr()
            sh = OxmlElement("w:shd")
            sh.set(qn("w:val"), "clear")
            sh.set(qn("w:color"), "auto")
            sh.set(qn("w:fill"), shade)
            tcPr.append(sh)

    def caption_table(self, title):
        self.tab_n += 1
        label = ("<표 %d> %s" % (self.tab_n, title)) if self.simple else ("<표 %s-%d> %s" % (self.chapter, self.tab_n, title))
        self.tabs.append(label)
        self.d.add_paragraph(label, style=self.cap_tab)
        return label

    def table(self, rows, widths_cm, title=None, header=True, center_cols=(), first_col_shade=False, size=TABLE_PT, source=None):
        if title:
            self.caption_table(title)
        t = self.d.add_table(rows=len(rows), cols=len(rows[0]))
        t.style = "Table Grid"
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        for i, row in enumerate(rows):
            for j, val in enumerate(row):
                c = t.cell(i, j)
                c.width = Cm(widths_cm[j])
                is_h = header and i == 0
                shade = "D9D9D9" if is_h else ("F2F2F2" if first_col_shade and j == 0 else None)
                align = "center" if (is_h or j in center_cols) else "left"
                self._cell_text(c, val, bold=is_h or (first_col_shade and j == 0), align=align, shade=shade, size=size)
        self.fix_widths(t, widths_cm)
        for row in t.rows[:-1]:
            for c in row.cells:
                for cp in c.paragraphs:
                    cp.paragraph_format.keep_with_next = True
        for row in t.rows:
            trPr = row._tr.get_or_add_trPr()
            cs = OxmlElement("w:cantSplit"); cs.set(qn("w:val"), "true"); trPr.append(cs)
        if header:
            trPr = t.rows[0]._tr.get_or_add_trPr()
            th = OxmlElement("w:tblHeader")
            th.set(qn("w:val"), "true")
            trPr.append(th)
        if self.paper and not source:
            source = "자료: 연구팀 작성"
        if source:
            p = self.d.add_paragraph(style=self.src if self.paper else self.note)
            p.add_run(source)
        else:
            sp = self.d.add_paragraph()
            sp.paragraph_format.first_line_indent = Pt(0)
            sp.paragraph_format.line_spacing = 1.0
            sp.paragraph_format.space_after = Pt(4)
        return t

    def fix_widths(self, t, widths_cm):
        t.autofit = False
        tblPr = t._tbl.tblPr
        tw = tblPr.find(qn("w:tblW"))
        if tw is None:
            tw = OxmlElement("w:tblW"); tblPr.append(tw)
        tw.set(qn("w:w"), str(int(sum(widths_cm) * 567))); tw.set(qn("w:type"), "dxa")
        lay = OxmlElement("w:tblLayout"); lay.set(qn("w:type"), "fixed"); tblPr.append(lay)
        grid = t._tbl.tblGrid
        for gc, w in zip(grid.findall(qn("w:gridCol")), widths_cm):
            gc.set(qn("w:w"), str(int(w * 567)))
        for row in t.rows:
            for c, w in zip(row.cells, widths_cm):
                c.width = Cm(w)

    # ---------- 그림 ----------
    def figure(self, paths, width_cm, title, sub=None):
        """paths: 한 장 또는 여러 장(가로 배치). width_cm: 각 이미지 폭. sub: 각 이미지 아래 작은 설명."""
        if isinstance(paths, str):
            paths = [paths]
        if paths and isinstance(paths[0], (list, tuple)):
            # 여러 줄 배치: [[a, b], [c, d]] — sub도 같은 모양
            t = self.d.add_table(rows=len(paths) * (2 if sub else 1), cols=max(len(r) for r in paths))
            t.alignment = WD_TABLE_ALIGNMENT.CENTER
            for i, row in enumerate(paths):
                for j, path in enumerate(row):
                    r0 = i * (2 if sub else 1)
                    cp = t.cell(r0, j).paragraphs[0]
                    cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    cp.paragraph_format.first_line_indent = Pt(0)
                    cp.paragraph_format.line_spacing = 1.0
                    cp.add_run().add_picture(path, width=Cm(width_cm))
                    if sub:
                        self._cell_text(t.cell(r0 + 1, j), sub[i][j], align="center", size=NOTE_PT)
            paths = [x for r in paths for x in r]
        elif len(paths) == 1:
            p = self.d.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.first_line_indent = Pt(0)
            p.paragraph_format.line_spacing = 1.0
            p.paragraph_format.keep_with_next = True
            p.add_run().add_picture(paths[0], width=Cm(width_cm))
        else:
            t = self.d.add_table(rows=2 if sub else 1, cols=len(paths))
            t.alignment = WD_TABLE_ALIGNMENT.CENTER
            for j, path in enumerate(paths):
                c = t.cell(0, j)
                cp = c.paragraphs[0]
                cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
                cp.paragraph_format.first_line_indent = Pt(0)
                cp.paragraph_format.line_spacing = 1.0
                cp.add_run().add_picture(path, width=Cm(width_cm))
                if sub:
                    self._cell_text(t.cell(1, j), sub[j], align="center", size=NOTE_PT)
        # 그림 표: 줄이 쪽에서 나뉘지 않고, 그림·설명·제목이 한 쪽에 붙어 있게
        tbl = self.d.tables[-1] if (len(paths) > 1) else None
        if tbl is not None:
            for row in tbl.rows:
                trPr = row._tr.get_or_add_trPr()
                if trPr.find(qn("w:cantSplit")) is None:
                    trPr.append(OxmlElement("w:cantSplit"))
                for c in row.cells:
                    for cp in c.paragraphs:
                        cp.paragraph_format.keep_with_next = True
        self.fig_n += 1
        label = ("<그림 %d> %s" % (self.fig_n, title)) if self.simple else ("[그림 %s-%d] %s" % (self.chapter, self.fig_n, title))
        self.figs.append(label)
        self.d.add_paragraph(label, style=self.cap_fig)
        if self.paper:
            joined = " ".join(paths).replace("\\", "/")
            if "QR계획" in joined: src = "자료: 연구팀 18관 현장 촬영(QR 부착 전) 및 인쇄용 QR 합성(부착 계획)"
            elif "/site/" in joined: src = "자료: 연구팀 18관 현장 촬영(QR 부착 전)"
            elif "/midpd/" in joined: src = "자료: 2026-1학기 PD학기제(중기) 최종보고서"
            elif "plan_slides" in joined: src = "자료: 박주호, 초기 기획안(2026.9.)"
            elif "/video/" in joined and "/app/" in joined: src = "자료: 앱 화면 캡처(2026.11.28.) 및 실기기 녹화 화면(2026.11.14.)"
            elif "/video/" in joined: src = "자료: 실기기 녹화 화면(2026.11.14.)"
            elif "/app/" in joined and "/assets/" in joined: src = "자료: 연구팀 제작 기록 및 앱 화면 캡처"
            elif "/app/" in joined: src = "자료: 앱 화면 캡처(연구팀, 2026.11.28.~12.1.)"
            elif "/assets/" in joined: src = "자료: 연구팀 3D 에셋 제작 기록(2026.10.~11.)"
            else: src = "자료: 연구팀 작성"
            sp = self.d.add_paragraph(src, style=self.src)
            sp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        return label

    # ---------- 필드 ----------
    def _field(self, p, instr, placeholder=""):
        r = p.add_run()
        f1 = OxmlElement("w:fldChar"); f1.set(qn("w:fldCharType"), "begin"); f1.set(qn("w:dirty"), "true")
        r._r.append(f1)
        r2 = p.add_run()
        it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = instr
        r2._r.append(it)
        r3 = p.add_run()
        f2 = OxmlElement("w:fldChar"); f2.set(qn("w:fldCharType"), "separate")
        r3._r.append(f2)
        p.add_run(placeholder)
        r4 = p.add_run()
        f3 = OxmlElement("w:fldChar"); f3.set(qn("w:fldCharType"), "end")
        r4._r.append(f3)

    def toc(self, title, instr):
        p = self.d.add_paragraph(title, style=self.toc_title)  # 큰제목 서식, 목차에는 들어가지 않음
        q = self.d.add_paragraph()
        q.paragraph_format.first_line_indent = Pt(0)
        self._field(q, instr, "(Word에서 열면 자동으로 채워집니다)")

    def new_section(self, restart_at=None, page_numbers=True, fmt="decimal", use_first=False):
        # use_first: 새 구역을 만들지 않고 첫 구역에 쪽번호 설정(본문만 따로 만들 때)
        s = self.d.sections[0] if use_first else self.d.add_section(WD_SECTION.NEW_PAGE)
        self._page(s)
        s.footer.is_linked_to_previous = False
        s.header.is_linked_to_previous = False
        ft = s.footer
        p = ft.paragraphs[0]
        p.text = ""
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = Pt(0)
        if page_numbers:
            self._field(p, "PAGE", "1")
            for r in p.runs:
                r.font.size = Pt(NOTE_PT)
        sectPr = s._sectPr
        pg = sectPr.find(qn("w:pgNumType"))
        if pg is None:
            pg = OxmlElement("w:pgNumType"); sectPr.append(pg)
        pg.set(qn("w:fmt"), fmt)
        if restart_at is not None:
            pg.set(qn("w:start"), str(restart_at))
        return s

    def no_number_first_section(self):
        s = self.d.sections[0]
        s.footer.paragraphs[0].text = ""

    def save(self, path):
        self.d.save(path)
