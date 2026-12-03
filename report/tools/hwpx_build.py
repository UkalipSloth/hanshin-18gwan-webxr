# -*- coding: utf-8 -*-
"""최종보고서 HWPX 제출본을 한글 프로그램 없이 만든다.

학교 양식 HWPX(사용자가 한글에서 저장한 [서식 2])를 복사하여
  1) 표지·인적사항·지도교수 확인 쪽은 양식 그대로 두고 칸만 채우고(hwpx_fill.py와 같은 방식),
  2) 작성 지침·견본 목차·견본 본문 쪽은 지운 뒤,
  3) Word 원고(report_v2.py로 만든 docx)의 목차·본문을 HWPX 문단·표·그림으로 옮겨 붙인다.
글꼴·크기·줄간격·여백은 양식의 작성 지침([서식 2])을 따른다.
  휴먼명조 / 큰제목 16pt, 중간제목 14pt, 본문 12pt, 각주 10pt, 표 11pt / 줄간격 160%, 들여쓰기 3칸, 양쪽 정렬
  용지 A4, 여백 위 20·아래 15·좌우 25mm, 머리말·꼬리말 15mm (양식의 구역 설정을 그대로 복사)

사용: python hwpx_build.py <양식.hwpx> <원고.docx> <출력.hwpx> [쪽번호.json]
  쪽번호.json: {"목차 항목 제목": 쪽} — 한글에서 실제로 나뉜 쪽으로 목차 쪽번호를 바꿀 때(hwpx_pages.py가 만든다)
"""
import copy
import unicodedata, io, json, os, re, sys, zipfile
from lxml import etree
from PIL import Image
import docx, docx.table, docx.text.paragraph
from docx.oxml.ns import qn

HP = "http://www.hancom.co.kr/hwpml/2011/paragraph"
HH = "http://www.hancom.co.kr/hwpml/2011/head"
HC = "http://www.hancom.co.kr/hwpml/2011/core"
NS = {"hp": HP, "hh": HH, "hc": HC}
NSMAP = {"hp": HP, "hh": HH, "hc": HC}
def E(tag): return etree.Element(tag, nsmap=NSMAP)
def P_(t): return "{%s}%s" % (HP, t)
def H_(t): return "{%s}%s" % (HH, t)
def C_(t): return "{%s}%s" % (HC, t)

TEXT_W = 45356            # 본문 폭(HWPUNIT) = 210mm - 좌우 25mm
TOC_HANG_PT = 24.0        # 목차 긴 항목의 둘째 줄 내어쓰기
EMU_PER_HU = 127          # 914400 EMU/inch ÷ 7200 HWPUNIT/inch
TWIP_HU = 5               # 1 twip = 1/1440 inch = 5 HWPUNIT

# ---------------------------------------------------------------- 양식 칸 채우기 (hwpx_fill.py와 같은 값)
INFO = {
    (1, 1): "교수설계 이론과 생성형 AI를 활용한 WebXR 역사 교육 콘텐츠 개발",
    (3, 1): "AI·SW대학", (3, 2): "임익수", (3, 3): "0313790637",
    (5, 1): "XR콘텐츠", (5, 2): "202378223", (5, 3): "정지원",
    (6, 1): "소프트웨어융합학부", (6, 2): "202155068", (6, 3): "박주호",
}
CONFIRM = {(5, 0): "정지원", (6, 0): "박주호"}


def drop_lineseg(p):
    for ls in p.findall("hp:linesegarray", NS):
        p.remove(ls)


def set_cell(tc, text):
    p = tc.find("hp:subList/hp:p", NS)
    run = p.find("hp:run", NS)
    for t in run.findall("hp:t", NS):
        run.remove(t)
    etree.SubElement(run, P_("t")).text = text
    drop_lineseg(p)


def cells_of(tbl):
    out = {}
    for tc in tbl.findall("hp:tr/hp:tc", NS):
        a = tc.find("hp:cellAddr", NS)
        out[(int(a.get("rowAddr")), int(a.get("colAddr")))] = tc
    return out


def replace_text(root, old, new):
    n = 0
    for t in root.iter(P_("t")):
        if t.text and old in t.text:
            t.text = t.text.replace(old, new); n += 1
            drop_lineseg(t.getparent().getparent())
    assert n == 1, (old, n)


def fill_front(sec):
    paras = list(sec)
    def find(word):
        for i, p in enumerate(paras):
            if word in "".join(p.itertext()):
                return i
        raise SystemExit("양식에서 찾지 못함: " + word)
    i_info, i_conf, i_guide = find("참여학생"), find("[ 책임지도교수 확인 ]"), find("<작성 지침>")
    assert i_info < i_conf < i_guide
    c = cells_of(paras[i_info].findall(".//hp:tbl", NS)[0])
    for k, v in INFO.items():
        set_cell(c[k], v)
    replace_text(paras[i_info], "2026년    월    일", "2026년   12월    일")
    c = cells_of(paras[i_conf].findall(".//hp:tbl", NS)[0])
    for k, v in CONFIRM.items():
        set_cell(c[k], v)
    replace_text(paras[i_conf], "지도교수 :                  (인)", "지도교수 :      임 익 수      (인)")
    for p in paras[i_guide:]:
        sec.remove(p)


# ---------------------------------------------------------------- header.xml: 글자·문단·테두리 모양 추가
class Header:
    def __init__(self, root):
        self.root = root
        self.cps = root.find(".//hh:charProperties", NS)
        self.pps = root.find(".//hh:paraProperties", NS)
        self.bfs = root.find(".//hh:borderFills", NS)
        self.tabs = root.find(".//hh:tabProperties", NS)
        self.cp_base = self.cps.find("hh:charPr[@id='41']", NS)   # 휴먼명조 12pt (양식)
        self.pp_base = self.pps.find("hh:paraPr[@id='0']", NS)    # 양쪽 정렬, 줄간격 160% (양식)
        self.cp_cache, self.pp_cache, self.bf_cache = {}, {}, {}
        # 목차용: 오른쪽 끝 자동 탭
        tp = etree.SubElement(self.tabs, H_("tabPr"))
        self.tab_right = str(len(self.tabs) - 1)
        tp.set("id", self.tab_right); tp.set("autoTabLeft", "0"); tp.set("autoTabRight", "0")
        # 양식의 목차 예시(tabPr 3)와 같이 오른쪽 탭 + 점선 채움. pos 단위는 HWPUNIT의 2배.
        ti = etree.SubElement(tp, H_("tabItem")); ti.set("pos", str(TEXT_W * 2)); ti.set("type", "RIGHT"); ti.set("leader", "DASH")

    def char(self, size=12, bold=False, color="#000000"):
        key = (size, bold, color)
        if key in self.cp_cache:
            return self.cp_cache[key]
        e = copy.deepcopy(self.cp_base)
        cid = str(len(self.cps)); e.set("id", cid)
        e.set("height", str(int(round(size * 100))))
        e.set("textColor", color)
        if bold:
            etree.SubElement(e, H_("bold"))
        self.cps.append(e)
        self.cp_cache[key] = cid
        return cid

    def para(self, align="JUSTIFY", intent=0.0, left=0.0, prev=0.0, nxt=0.0, line=160, keep=False, tab=False, right=0.0):
        key = (align, intent, left, prev, nxt, line, keep, tab, right)
        if key in self.pp_cache:
            return self.pp_cache[key]
        e = copy.deepcopy(self.pp_base)
        pid = str(len(self.pps)); e.set("id", pid)
        if tab:
            e.set("tabPrIDRef", self.tab_right)
        e.find("hh:align", NS).set("horizontal", align)
        bs = e.find("hh:breakSetting", NS)
        bs.set("keepWithNext", "1" if keep else "0")
        bs.set("breakNonLatinWord", "KEEP_WORD")
        m = e.find("hh:margin", NS)
        # 문단 여백은 pt × 200 (한글이 Word 문서를 열어 바꾼 값과 같은 단위)
        for tag, v in (("intent", intent), ("left", left), ("right", right), ("prev", prev), ("next", nxt)):
            m.find("hc:" + tag, NS).set("value", str(int(round(v * 200))))
        e.find("hh:lineSpacing", NS).set("value", str(int(line)))
        self.pps.append(e)
        self.pp_cache[key] = pid
        return pid

    def border(self, lines=True, fill=None):
        key = (lines, fill)
        if key in self.bf_cache:
            return self.bf_cache[key]
        bid = str(len(self.bfs) + 1)   # borderFill id는 1부터
        e = etree.SubElement(self.bfs, H_("borderFill"))
        for k, v in (("id", bid), ("threeD", "0"), ("shadow", "0"), ("centerLine", "NONE"), ("breakCellSeparateLine", "0")):
            e.set(k, v)
        for t in ("slash", "backSlash"):
            s = etree.SubElement(e, H_(t)); s.set("type", "NONE"); s.set("Crooked", "0"); s.set("isCounter", "0")
        for t in ("leftBorder", "rightBorder", "topBorder", "bottomBorder"):
            s = etree.SubElement(e, H_(t))
            s.set("type", "SOLID" if lines else "NONE"); s.set("width", "0.12 mm"); s.set("color", "#000000")
        s = etree.SubElement(e, H_("diagonal")); s.set("type", "SOLID"); s.set("width", "0.1 mm"); s.set("color", "#000000")
        if fill:
            fb = etree.SubElement(e, C_("fillBrush"))
            wb = etree.SubElement(fb, C_("winBrush"))
            wb.set("faceColor", fill); wb.set("hatchColor", "#999999"); wb.set("alpha", "0")
        self.bf_cache[key] = bid
        return bid

    def finish(self, sec_cnt):
        for lst in (self.cps, self.pps, self.bfs, self.tabs):
            lst.set("itemCnt", str(len(lst)))
        self.root.set("secCnt", str(sec_cnt))


# ---------------------------------------------------------------- Word 문단 속성 읽기
def style_chain(style):
    while style is not None:
        yield style
        style = style.base_style


def eff_pf(p, attr):
    v = getattr(p.paragraph_format, attr)
    if v is not None:
        return v
    for s in style_chain(p.style):
        v = getattr(s.paragraph_format, attr)
        if v is not None:
            return v
    return None


def eff_font(run_el, p, attr):
    """attr: size | bold | color — 글자 직접 서식 → 문단 스타일 → 기본."""
    rpr = run_el.find(qn("w:rPr"))
    if rpr is not None:
        if attr == "size":
            sz = rpr.find(qn("w:sz"))
            if sz is not None:
                return int(sz.get(qn("w:val"))) / 2
        elif attr == "bold":
            b = rpr.find(qn("w:b"))
            if b is not None:
                return b.get(qn("w:val")) not in ("0", "false")
        elif attr == "color":
            c = rpr.find(qn("w:color"))
            if c is not None and c.get(qn("w:val")) not in (None, "auto"):
                return "#" + c.get(qn("w:val"))
    for s in style_chain(p.style):
        f = s.font
        if attr == "size" and f.size is not None:
            return f.size.pt
        if attr == "bold" and f.bold is not None:
            return f.bold
        if attr == "color" and f.color is not None and f.color.rgb is not None:
            return "#" + str(f.color.rgb)
    return {"size": 12, "bold": False, "color": "#000000"}[attr]


ALIGN = {0: "LEFT", 1: "CENTER", 2: "RIGHT", 3: "JUSTIFY"}


class Builder:
    def __init__(self, d, hdr, bindata, toc_pages):
        self.d, self.h, self.bin, self.toc_pages = d, hdr, bindata, toc_pages
        self.uid = 1900000000
        self.part = d.part

    def nid(self):
        self.uid += 1
        return str(self.uid)

    # ---------- 문단 ----------
    def para_props(self, p, in_cell=False):
        al = p.paragraph_format.alignment
        if al is None:
            for s in style_chain(p.style):
                if s.paragraph_format.alignment is not None:
                    al = s.paragraph_format.alignment; break
        align = ALIGN.get(int(al) if al is not None else 0, "LEFT") if al is not None else "LEFT"
        def pt(v): return v.pt if v is not None else 0.0
        intent = pt(eff_pf(p, "first_line_indent"))
        left = pt(eff_pf(p, "left_indent"))
        prev = pt(eff_pf(p, "space_before"))
        nxt = pt(eff_pf(p, "space_after"))
        ls = eff_pf(p, "line_spacing")
        line = int(round(ls * 100)) if isinstance(ls, float) else 160
        keep = bool(eff_pf(p, "keep_with_next"))
        sname = p.style.name if p.style is not None else ""
        tab = sname.lower().startswith("toc")
        right = 0.0
        if tab:   # 목차의 긴 항목은 둘째 줄을 내어 쓴다
            left, intent = left + TOC_HANG_PT, intent - TOC_HANG_PT
        return self.h.para(align, intent, left, prev, nxt, line, keep and not in_cell, tab, right)

    def runs(self, p, hp_p):
        """문단의 글자·탭·그림을 hp:run으로. 필드 명령(instrText)은 건너뛰고 결과 글자만 쓴다."""
        out = []   # (charPr, kind, value)
        in_instr = False
        for r in p._p.iter(qn("w:r")):
            for ch in r:
                tag = ch.tag
                if tag == qn("w:fldChar"):
                    t = ch.get(qn("w:fldCharType"))
                    in_instr = (t == "begin")
                    continue
                if in_instr:
                    continue
                cid = self.h.char(eff_font(r, p, "size"), eff_font(r, p, "bold"), eff_font(r, p, "color"))
                if tag == qn("w:t"):
                    out.append((cid, "t", ch.text or ""))
                elif tag == qn("w:tab"):
                    out.append((cid, "tab", None))
                elif tag == qn("w:drawing"):
                    out.append((cid, "pic", ch))
        sname = p.style.name.lower() if p.style is not None else ""
        if sname.startswith("toc") and self.toc_pages is not None:
            out = self.fix_toc(out)
            out = self.toc_wrap(p, out)
        if not out:
            cid = self.h.char(eff_font(p._p, p, "size"), False)
            etree.SubElement(hp_p, P_("run")).set("charPrIDRef", cid)
            return
        cur_run, cur_t, cur_cid = None, None, None
        for cid, kind, val in out:
            if cur_run is None or cid != cur_cid:
                cur_run = etree.SubElement(hp_p, P_("run")); cur_run.set("charPrIDRef", cid)
                cur_cid, cur_t = cid, None
            if kind == "pic":
                cur_run.append(self.picture(val)); cur_t = None
                continue
            if cur_t is None:
                cur_t = etree.SubElement(cur_run, P_("t")); cur_t.text = ""
            if kind == "t":
                if len(cur_t):
                    last = cur_t[-1]; last.tail = (last.tail or "") + val
                else:
                    cur_t.text = (cur_t.text or "") + val
            elif kind == "br":
                etree.SubElement(cur_t, P_("lineBreak"))
            else:
                tb = etree.SubElement(cur_t, P_("tab"))
                tb.set("width", "4000"); tb.set("leader", "3"); tb.set("type", "2")

    def fix_toc(self, out):
        """목차 항목: '제목<탭>쪽' — 쪽을 한글에서 나뉜 쪽으로 바꾼다."""
        title = "".join(v for _, k, v in out if k == "t").strip()
        idx = max((i for i, (_, k, _) in enumerate(out) if k == "tab"), default=None)
        if idx is None:
            return out
        title = "".join(v for _, k, v in out[:idx] if k == "t").strip()
        if title in self.toc_pages:
            cid = out[idx + 1][0] if idx + 1 < len(out) else out[idx][0]
            out = out[:idx + 1] + [(cid, "t", str(self.toc_pages[title]))]
        else:
            self.missing.append(title)
        return out

    def toc_wrap(self, p, out):
        """제목이 한 줄을 거의 다 채워 쪽번호만 다음 줄로 밀리는 항목은 마지막 낱말 앞에서 줄을 바꾼다.
        (글자 폭은 어림값: 한글·전각 12pt, 그 밖 6pt)"""
        idx = max((i for i, (_, k, _) in enumerate(out) if k == "tab"), default=None)
        if idx is None:
            return out
        title = "".join(v for _, k, v in out[:idx] if k == "t")
        def est(s):
            return sum(12 if (unicodedata.east_asian_width(c) in "WF" or c in "·→—①②③") else 6 for c in s)
        def pt(v): return v.pt if v is not None else 0.0
        avail = TEXT_W / 100.0 - pt(eff_pf(p, "left_indent")) - pt(eff_pf(p, "first_line_indent"))
        w = est(title)
        if not (avail - 30 < w <= avail + 6):
            return out
        for i in range(idx - 1, -1, -1):          # 마지막 공백을 줄바꿈으로
            cid, k, v = out[i]
            if k == "t" and " " in v:
                a, b = v.rsplit(" ", 1)
                return out[:i] + [(cid, "t", a), (cid, "br", None), (cid, "t", b)] + out[i + 1:]
        return out

    def paragraph(self, p, page_break=False, in_cell=False):
        e = E(P_("p"))
        e.set("id", "0"); e.set("paraPrIDRef", self.para_props(p, in_cell)); e.set("styleIDRef", "0")
        e.set("pageBreak", "1" if page_break else "0"); e.set("columnBreak", "0"); e.set("merged", "0")
        self.runs(p, e)
        return e

    # ---------- 그림 ----------
    def picture(self, drawing):
        blip = drawing.find(".//" + qn("a:blip"))
        rid = blip.get(qn("r:embed"))
        part = self.part.related_parts[rid]
        ext = os.path.splitext(part.partname)[1].lower().lstrip(".")
        ext = "jpg" if ext == "jpeg" else ext
        bid = "image%d" % (len(self.bin) + 2)   # 양식에 image1(로고)이 있음
        self.bin.append((bid, ext, part.blob))
        extent = drawing.find(".//" + qn("wp:extent"))
        w = int(int(extent.get("cx")) / EMU_PER_HU); h = int(int(extent.get("cy")) / EMU_PER_HU)
        try:
            px_w, px_h = Image.open(io.BytesIO(part.blob)).size
        except Exception:
            px_w, px_h = w, h
        pic = E(P_("pic"))
        for k, v in (("id", self.nid()), ("zOrder", "0"), ("numberingType", "PICTURE"), ("textWrap", "TOP_AND_BOTTOM"),
                     ("textFlow", "BOTH_SIDES"), ("lock", "0"), ("dropcapstyle", "None"), ("href", ""), ("groupLevel", "0"),
                     ("instid", self.nid()), ("reverse", "0")):
            pic.set(k, v)
        def sub(parent, tag, ns=P_, **kw):
            x = etree.SubElement(parent, ns(tag))
            for k, v in kw.items():
                x.set(k, str(v))
            return x
        sub(pic, "offset", x=0, y=0)
        sub(pic, "orgSz", width=w, height=h)
        sub(pic, "curSz", width=w, height=h)
        sub(pic, "flip", horizontal=0, vertical=0)
        sub(pic, "rotationInfo", angle=0, centerX=w // 2, centerY=h // 2, rotateimage=1)
        ri = sub(pic, "renderingInfo")
        for t in ("transMatrix", "scaMatrix", "rotMatrix"):
            sub(ri, t, C_, e1=1, e2=0, e3=0, e4=0, e5=1, e6=0)
        ir = sub(pic, "imgRect")
        for i, (x, y) in enumerate(((0, 0), (w, 0), (w, h), (0, h))):
            sub(ir, "pt%d" % i, C_, x=x, y=y)
        sub(pic, "imgClip", left=0, right=px_w * 75, top=0, bottom=px_h * 75)
        sub(pic, "inMargin", left=0, right=0, top=0, bottom=0)
        sub(pic, "img", C_, binaryItemIDRef=bid, bright=0, contrast=0, effect="REAL_PIC", alpha=0)
        sub(pic, "effects")
        sub(pic, "sz", width=w, widthRelTo="ABSOLUTE", height=h, heightRelTo="ABSOLUTE", protect=0)
        sub(pic, "pos", treatAsChar=1, affectLSpacing=0, flowWithText=1, allowOverlap=0, holdAnchorAndSO=0,
            vertRelTo="PARA", horzRelTo="PARA", vertAlign="TOP", horzAlign="LEFT", vertOffset=0, horzOffset=0)
        sub(pic, "outMargin", left=0, right=0, top=0, bottom=0)
        sub(pic, "shapeComment").text = "그림입니다."
        return pic

    # ---------- 표 ----------
    def table(self, tbl_el, page_break=False):
        t = docx.table.Table(tbl_el, self.d._body)
        style_id = None
        tsp = tbl_el.find(qn("w:tblPr"))
        if tsp is not None and tsp.find(qn("w:tblStyle")) is not None:
            style_id = tsp.find(qn("w:tblStyle")).get(qn("w:val"))
        try:
            sname = t.style.name if t.style is not None else ""
        except Exception:
            sname = ""
        lines = "Grid" in (sname or "") or (style_id is not None and "Grid" in style_id)
        grid = [int(g.get(qn("w:w"))) * TWIP_HU for g in tbl_el.find(qn("w:tblGrid")).findall(qn("w:gridCol"))]
        total = sum(grid)
        if total > TEXT_W:
            grid = [int(g * TEXT_W / total) for g in grid]; total = sum(grid)
        rows = tbl_el.findall(qn("w:tr"))
        # 세로 병합 계산
        layout = []   # 행마다 [(col, span, tc)]
        for tr in rows:
            col, lst = 0, []
            for tc in tr.findall(qn("w:tc")):
                tcpr = tc.find(qn("w:tcPr"))
                span = 1; vm = None
                if tcpr is not None:
                    gs = tcpr.find(qn("w:gridSpan"))
                    if gs is not None:
                        span = int(gs.get(qn("w:val")))
                    v = tcpr.find(qn("w:vMerge"))
                    if v is not None:
                        vm = v.get(qn("w:val")) or "continue"
                lst.append((col, span, tc, vm))
                col += span
            layout.append(lst)
        tblE = E(P_("tbl"))
        for k, v in (("id", self.nid()), ("zOrder", "0"), ("numberingType", "TABLE"), ("textWrap", "TOP_AND_BOTTOM"),
                     ("textFlow", "BOTH_SIDES"), ("lock", "0"), ("dropcapstyle", "None"), ("pageBreak", "CELL"),
                     ("repeatHeader", "1"), ("rowCnt", str(len(rows))), ("colCnt", str(len(grid))),
                     ("cellSpacing", "0"), ("borderFillIDRef", self.h.border(False)), ("noAdjust", "0")):
            tblE.set(k, v)
        def sub(parent, tag, **kw):
            x = etree.SubElement(parent, P_(tag))
            for k, v in kw.items():
                x.set(k, str(v))
            return x
        sub(tblE, "sz", width=total, widthRelTo="ABSOLUTE", height=282 * len(rows), heightRelTo="ABSOLUTE", protect=0)
        sub(tblE, "pos", treatAsChar=1, affectLSpacing=0, flowWithText=1, allowOverlap=0, holdAnchorAndSO=0,
            vertRelTo="PARA", horzRelTo="COLUMN", vertAlign="TOP", horzAlign="CENTER", vertOffset=0, horzOffset=0)
        sub(tblE, "outMargin", left=0, right=0, top=0, bottom=0)
        pad_lr = 510 if lines else 0
        sub(tblE, "inMargin", left=pad_lr, right=pad_lr, top=141, bottom=141)
        for ri, (tr, lst) in enumerate(zip(rows, layout)):
            trE = sub(tblE, "tr")
            is_header = tr.find(qn("w:trPr")) is not None and tr.find(qn("w:trPr")).find(qn("w:tblHeader")) is not None
            for col, span, tc, vm in lst:
                if vm == "continue":
                    continue
                rspan = 1
                if vm == "restart":
                    for nxt in layout[ri + 1:]:
                        hit = [x for x in nxt if x[0] == col]
                        if hit and hit[0][3] == "continue":
                            rspan += 1
                        else:
                            break
                tcpr = tc.find(qn("w:tcPr"))
                fill = None
                if tcpr is not None and tcpr.find(qn("w:shd")) is not None:
                    f = tcpr.find(qn("w:shd")).get(qn("w:fill"))
                    if f and f != "auto":
                        fill = "#" + f
                va = "CENTER"
                if tcpr is not None and tcpr.find(qn("w:vAlign")) is not None:
                    va = {"top": "TOP", "center": "CENTER", "bottom": "BOTTOM"}.get(tcpr.find(qn("w:vAlign")).get(qn("w:val")), "CENTER")
                tcE = sub(trE, "tc", name="", header="1" if is_header else "0", hasMargin="0", protect="0",
                          editable="0", dirty="0", borderFillIDRef=self.h.border(lines, fill))
                sl = sub(tcE, "subList", id="", textDirection="HORIZONTAL", lineWrap="BREAK", vertAlign=va,
                         linkListIDRef="0", linkListNextIDRef="0", textWidth="0", textHeight="0", hasTextRef="0", hasNumRef="0")
                for cp in tc.findall(qn("w:p")):
                    sl.append(self.paragraph(docx.text.paragraph.Paragraph(cp, t), in_cell=True))
                sub(tcE, "cellAddr", colAddr=col, rowAddr=ri)
                sub(tcE, "cellSpan", colSpan=span, rowSpan=rspan)
                sub(tcE, "cellSz", width=sum(grid[col:col + span]), height=282)
                sub(tcE, "cellMargin", left=pad_lr, right=pad_lr, top=141, bottom=141)
        # 표를 담는 문단(가운데 정렬, 줄간격 100%). 선 없는 표는 그림 배치용이므로 아래 그림 제목과 같은 쪽에 둔다.
        holder = E(P_("p"))
        holder.set("id", "0"); holder.set("paraPrIDRef", self.h.para("CENTER", 0, 0, 0, 0, 100, not lines))
        holder.set("styleIDRef", "0"); holder.set("pageBreak", "1" if page_break else "0")
        holder.set("columnBreak", "0"); holder.set("merged", "0")
        run = etree.SubElement(holder, P_("run")); run.set("charPrIDRef", self.h.char(11))
        run.append(tblE)
        etree.SubElement(run, P_("t"))
        return holder


def section_head(template_secpr, hdr, fmt, first_para):
    """새 구역의 첫 문단: 양식과 같은 구역 설정(용지·여백) + 쪽번호 1부터 + 꼬리말 쪽번호."""
    run0 = E(P_("run")); run0.set("charPrIDRef", hdr.char(12))
    sp = copy.deepcopy(template_secpr)
    sp.find("hp:startNum", NS).set("page", "1")
    run0.append(sp)
    ctrl = etree.SubElement(run0, P_("ctrl"))
    col = etree.SubElement(ctrl, P_("colPr"))
    for k, v in (("id", ""), ("type", "NEWSPAPER"), ("layout", "LEFT"), ("colCount", "1"), ("sameSz", "1"), ("sameGap", "0")):
        col.set(k, v)
    run1 = E(P_("run")); run1.set("charPrIDRef", hdr.char(10))
    ctrl = etree.SubElement(run1, P_("ctrl"))
    ft = etree.SubElement(ctrl, P_("footer")); ft.set("id", "1" if fmt != "DIGIT" else "2"); ft.set("applyPageType", "BOTH")
    sl = etree.SubElement(ft, P_("subList"))
    for k, v in (("id", ""), ("textDirection", "HORIZONTAL"), ("lineWrap", "BREAK"), ("vertAlign", "BOTTOM"),
                 ("linkListIDRef", "0"), ("linkListNextIDRef", "0"), ("textWidth", str(TEXT_W)), ("textHeight", "4252"),
                 ("hasTextRef", "0"), ("hasNumRef", "0")):
        sl.set(k, v)
    fp = etree.SubElement(sl, P_("p"))
    for k, v in (("id", "0"), ("paraPrIDRef", hdr.para("CENTER", 0, 0, 0, 0, 100)), ("styleIDRef", "0"),
                 ("pageBreak", "0"), ("columnBreak", "0"), ("merged", "0")):
        fp.set(k, v)
    fr = etree.SubElement(fp, P_("run")); fr.set("charPrIDRef", hdr.char(10))
    c2 = etree.SubElement(fr, P_("ctrl"))
    an = etree.SubElement(c2, P_("autoNum")); an.set("num", "1"); an.set("numType", "PAGE")
    af = etree.SubElement(an, P_("autoNumFormat"))
    for k, v in (("type", fmt), ("userChar", ""), ("prefixChar", ""), ("suffixChar", ""), ("supscript", "0")):
        af.set(k, v)
    etree.SubElement(fr, P_("t"))
    # 첫 문단 맨 앞에 붙인다
    first_para.insert(0, run1)
    first_para.insert(0, run0)
    return first_para


def main():
    tpl, src_docx, out = sys.argv[1], sys.argv[2], sys.argv[3]
    toc_pages = json.load(open(sys.argv[4], encoding="utf-8")) if len(sys.argv) > 4 else None
    zin = zipfile.ZipFile(tpl)
    sec0 = etree.fromstring(zin.read("Contents/section0.xml"))
    head = etree.fromstring(zin.read("Contents/header.xml"))
    hpf = zin.read("Contents/content.hpf").decode("utf-8")
    secpr = sec0.find(".//hp:secPr", NS)
    fill_front(sec0)

    hdr = Header(head)
    d = docx.Document(src_docx)
    bindata = []
    B = Builder(d, hdr, bindata, toc_pages)
    B.missing = []

    # Word 구역: 0 = 표지·인적사항·확인(양식 것을 쓰므로 건너뜀), 1 = 목차·표 목차·그림 목차·한눈에 보기, 2 = 본문
    sections = {1: [], 2: []}
    si, pending_break = 0, False
    body = d.element.body
    for child in body:
        if child.tag == qn("w:p"):
            ends_section = child.find(qn("w:pPr")) is not None and child.find(qn("w:pPr")).find(qn("w:sectPr")) is not None
            p = docx.text.paragraph.Paragraph(child, d._body)
            only_break = (not p.text.strip()) and child.find(".//" + qn("w:br")) is not None and \
                child.find(".//" + qn("w:drawing")) is None and \
                any(b.get(qn("w:type")) == "page" for b in child.iter(qn("w:br")))
            if si >= 1:
                if only_break:
                    pending_break = True
                elif not (ends_section and not p.text.strip() and child.find(".//" + qn("w:drawing")) is None):
                    sections[si].append(B.paragraph(p, page_break=pending_break and bool(sections[si])))
                    pending_break = False
            if ends_section:
                si += 1; pending_break = False
        elif child.tag == qn("w:tbl"):
            if si >= 1:
                sections[si].append(B.table(child, page_break=pending_break and bool(sections[si])))
                pending_break = False

    # 구역 파일 쓰기
    sec_xml = zin.read("Contents/section0.xml").decode("utf-8")
    prefix = sec_xml[:sec_xml.index("<hp:p ")]
    files = {}
    files["Contents/section0.xml"] = etree.tostring(sec0, xml_declaration=True, encoding="UTF-8", standalone=True)
    for n, fmt in ((1, "ROMAN_SMALL"), (2, "DIGIT")):
        paras = sections[n]
        section_head(secpr, hdr, fmt, paras[0])
        body_xml = "".join(etree.tostring(p, encoding="unicode") for p in paras)
        # lxml이 붙인 네임스페이스 선언을 지우고 양식 루트의 선언을 쓴다
        body_xml = re.sub(r' xmlns:\w+="[^"]+"', "", body_xml)
        files["Contents/section%d.xml" % n] = (prefix + body_xml + "</hs:sec>").encode("utf-8")

    hdr.finish(3)
    files["Contents/header.xml"] = etree.tostring(head, xml_declaration=True, encoding="UTF-8", standalone=True)

    # content.hpf: 그림과 구역 등록
    items = "".join('<opf:item id="%s" href="BinData/%s.%s" media-type="image/%s" isEmbeded="1"/>'
                    % (bid, bid, ext, "jpeg" if ext == "jpg" else ext) for bid, ext, _ in bindata)
    items += '<opf:item id="section1" href="Contents/section1.xml" media-type="application/xml"/>'
    items += '<opf:item id="section2" href="Contents/section2.xml" media-type="application/xml"/>'
    hpf = hpf.replace('<opf:item id="settings"', items + '<opf:item id="settings"')
    hpf = hpf.replace('<opf:itemref idref="section0" linear="yes"/>',
                      '<opf:itemref idref="section0" linear="yes"/><opf:itemref idref="section1" linear="yes"/><opf:itemref idref="section2" linear="yes"/>')
    files["Contents/content.hpf"] = hpf.encode("utf-8")

    zout = zipfile.ZipFile(out, "w")
    for item in zin.infolist():
        buf = files.get(item.filename) or zin.read(item.filename)
        zout.writestr(item, buf, compress_type=item.compress_type)
    for name in ("Contents/section1.xml", "Contents/section2.xml"):
        zout.writestr(name, files[name], compress_type=zipfile.ZIP_DEFLATED)
    for bid, ext, blob in bindata:
        zout.writestr("BinData/%s.%s" % (bid, ext), blob, compress_type=zipfile.ZIP_STORED)
    zout.close()
    print("HWPX:", out, "/ 목차·본문 문단", len(sections[1]), len(sections[2]), "/ 그림", len(bindata))
    if toc_pages is not None and B.missing:
        print("목차 쪽번호를 찾지 못한 항목:", B.missing)


if __name__ == "__main__":
    main()
