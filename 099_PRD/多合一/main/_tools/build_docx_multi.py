# -*- coding: utf-8 -*-
"""Build one DOCX per SKU: LANCHO A4 cover + real TOC + body with numbered draw.io figures.
No soft line breaks anywhere in the output."""
import io, os, re, sys, glob
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn, nsdecls
from docx.oxml import OxmlElement, parse_xml
import copy
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
ASSETS = os.path.join(BASE, "_assets")
BAND = os.path.join(ASSETS, "band.png")
LOGO = os.path.join(ASSETS, "logo.png")

YH = "微软雅黑"
TNR = "Times New Roman"
CN_BODY = "宋体"
EN_BODY = "Times New Roman"
CN_HEAD = "黑体"
EN_HEAD = "Arial"


# ---------------- low-level helpers ----------------
def set_font(run, size=None, bold=None, cn=CN_BODY, en=EN_BODY, color=None, italic=None):
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn('w:rFonts'))
    if rFonts is None:
        rFonts = OxmlElement('w:rFonts'); rPr.append(rFonts)
    rFonts.set(qn('w:ascii'), en); rFonts.set(qn('w:hAnsi'), en); rFonts.set(qn('w:eastAsia'), cn)
    if size: run.font.size = Pt(size)
    if bold is not None: run.font.bold = bold
    if italic is not None: run.font.italic = italic
    if color: run.font.color.rgb = RGBColor.from_string(color)


def style_font(style, size, bold=False, cn=CN_BODY, en=EN_BODY, color="1A1A1A"):
    style.font.size = Pt(size)
    style.font.bold = bold
    style.font.color.rgb = RGBColor.from_string(color)
    rPr = style.element.get_or_add_rPr()
    rFonts = rPr.find(qn('w:rFonts'))
    if rFonts is None:
        rFonts = OxmlElement('w:rFonts'); rPr.append(rFonts)
    rFonts.set(qn('w:ascii'), en); rFonts.set(qn('w:hAnsi'), en)
    rFonts.set(qn('w:eastAsia'), cn); rFonts.set(qn('w:cs'), en)


def add_field(paragraph, instr, placeholder=""):
    run = paragraph.add_run()
    f1 = OxmlElement('w:fldChar'); f1.set(qn('w:fldCharType'), 'begin')
    it = OxmlElement('w:instrText'); it.set(qn('xml:space'), 'preserve'); it.text = instr
    f2 = OxmlElement('w:fldChar'); f2.set(qn('w:fldCharType'), 'separate')
    t = OxmlElement('w:t'); t.text = placeholder
    f3 = OxmlElement('w:fldChar'); f3.set(qn('w:fldCharType'), 'end')
    run._r.append(f1); run._r.append(it); run._r.append(f2); run._r.append(t); run._r.append(f3)
    return run


def shade(cell, hexcolor):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear'); shd.set(qn('w:color'), 'auto'); shd.set(qn('w:fill'), hexcolor)
    tcPr.append(shd)


def para_shading(p, hexcolor):
    pPr = p._p.get_or_add_pPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear'); shd.set(qn('w:color'), 'auto'); shd.set(qn('w:fill'), hexcolor)
    pPr.append(shd)


def set_table_indent(table, cm):
    tblPr = table._tbl.tblPr
    ind = OxmlElement('w:tblInd')
    ind.set(qn('w:w'), str(int(cm * 567))); ind.set(qn('w:type'), 'dxa')
    tblPr.append(ind)


def clean(t):
    t = t.replace("\r", " ").replace("\n", " ").replace("\t", " ")
    return re.sub(r'<br\s*/?>', ' ', t)


SPAN_RE = re.compile(r'<span style="([^"]*)">(.*?)</span>', re.S)
TOK_RE = re.compile(r'(\*\*[^*]+\*\*|`[^`]+`)')


def parse_plain(t, attrs):
    out = []
    for part in TOK_RE.split(t):
        if not part:
            continue
        a = dict(attrs)
        if part.startswith("**") and part.endswith("**") and len(part) > 4:
            a["bold"] = True
            out.append((part[2:-2], a))
        elif part.startswith("`") and part.endswith("`") and len(part) > 2:
            a["code"] = True
            out.append((part[1:-1], a))
        else:
            out.append((part, a))
    return out


def parse_inline(t):
    t = clean(t)
    segs, pos = [], 0
    for m in SPAN_RE.finditer(t):
        segs += parse_plain(t[pos:m.start()], {})
        st = m.group(1)
        attrs = {}
        if "yellow_background" in st:
            attrs["hl"] = "yellow"
        if "red_background" in st:
            attrs["color"] = "C00000"; attrs["bold"] = True
        segs += parse_plain(m.group(2), attrs)
        pos = m.end()
    segs += parse_plain(t[pos:], {})
    return segs


def write_rich(paragraph, text, size=10.5, cn=CN_BODY, en=EN_BODY, base_bold=False):
    for seg, a in parse_inline(text):
        if seg == "":
            continue
        run = paragraph.add_run(seg)
        set_font(run, size=(size - 0.5 if a.get("code") else size),
                 bold=(a.get("bold") or base_bold), color=a.get("color"),
                 cn=("Consolas" if a.get("code") else cn), en=("Consolas" if a.get("code") else en))
        if a.get("hl"):
            from docx.enum.text import WD_COLOR_INDEX
            run.font.highlight_color = WD_COLOR_INDEX.YELLOW
        if a.get("code"):
            run.font.color.rgb = RGBColor.from_string("7A3E00")


def anchor_pic(doc, path, x_cm, y_cm, width_cm):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(0); pf.space_after = Pt(0)
    pf.line_spacing = Cm(0.1); pf.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    run = p.add_run()
    run.add_picture(path, width=Cm(width_cm))
    drawing = run._r.find(qn('w:drawing'))
    inline = drawing.find(qn('wp:inline'))
    extent = inline.find(qn('wp:extent'))
    docPr = inline.find(qn('wp:docPr'))
    graphic = inline.find(qn('a:graphic'))
    anchor = parse_xml(
        '<wp:anchor %s distT="0" distB="0" distL="0" distR="0" simplePos="0" '
        'relativeHeight="251658240" behindDoc="0" locked="0" layoutInCell="1" allowOverlap="1">'
        '<wp:simplePos x="0" y="0"/>'
        '<wp:positionH relativeFrom="page"><wp:posOffset>%d</wp:posOffset></wp:positionH>'
        '<wp:positionV relativeFrom="page"><wp:posOffset>%d</wp:posOffset></wp:positionV>'
        '</wp:anchor>' % (nsdecls('wp', 'a', 'pic', 'r'), int(x_cm * 360000), int(y_cm * 360000)))
    anchor.append(copy.deepcopy(extent))
    eff = OxmlElement('wp:effectExtent')
    for k in ('l', 't', 'r', 'b'):
        eff.set(k, '0')
    anchor.append(eff)
    anchor.append(OxmlElement('wp:wrapNone'))
    anchor.append(copy.deepcopy(docPr))
    anchor.append(copy.deepcopy(graphic))
    drawing.remove(inline)
    drawing.append(anchor)


def spacer(doc, height_cm):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(0); pf.space_after = Pt(0)
    pf.line_spacing = Cm(height_cm); pf.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    r = p.add_run("")
    set_font(r, 1)


# ---------------- cover ----------------
def build_cover(doc, title, subtitle, model_line):
    sec = doc.sections[0]
    anchor_pic(doc, BAND, 0.0, 0.0, 21.0)
    anchor_pic(doc, LOGO, 3.19, 3.40, 6.60)
    spacer(doc, 5.30)

    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Cm(0); pf.space_after = Cm(0)
    pf.line_spacing = Cm(1.30); pf.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    pf.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(title)
    set_font(r, 26, bold=True, cn=YH, en=YH, color="000000")

    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Cm(0.60); pf.space_after = Cm(0)
    pf.line_spacing = Cm(1.30); pf.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    pf.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(subtitle)
    set_font(r, 26, bold=True, cn=YH, en=YH, color="000000")

    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Cm(0.55); pf.space_after = Cm(0)
    pf.line_spacing = Cm(0.72); pf.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    pf.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(model_line)
    set_font(r, 13, cn=YH, en=TNR, color="000000")

    rows = [("公司邮箱：", "wuyuchun@lanchotech.com"),
            ("公司电话：", "0755-26911674"),
            ("销售热线：", "+86 13927418006(中国大陆)  +852 69168676(中国香港)"),
            ("技术支持：", "18038003608")]
    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Cm(0)
    sp.paragraph_format.space_after = Cm(0)
    sp.paragraph_format.line_spacing = Cm(3.48)
    sp.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    r = sp.add_run("")
    set_font(r, 2)

    table = doc.add_table(rows=len(rows), cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.LEFT
    set_table_indent(table, 1.15)
    table.autofit = False
    for i, (lab, val) in enumerate(rows):
        c0, c1 = table.rows[i].cells
        c0.width = Cm(2.54); c1.width = Cm(13.0)
        for cell in (c0, c1):
            pf = cell.paragraphs[0].paragraph_format
            pf.space_before = Cm(0); pf.space_after = Cm(0)
            pf.line_spacing = Cm(0.56); pf.line_spacing_rule = WD_LINE_SPACING.EXACTLY
            tcPr = cell._tc.get_or_add_tcPr()
            mar = OxmlElement('w:tcMar')
            for side in ("top", "bottom", "left", "right"):
                el = OxmlElement('w:' + side); el.set(qn('w:w'), "0"); el.set(qn('w:type'), 'dxa')
                mar.append(el)
            tcPr.append(mar)
        r0 = c0.paragraphs[0].add_run(lab); set_font(r0, 8.0, cn=YH, en=YH, color="222222")
        r1 = c1.paragraphs[0].add_run(val); set_font(r1, 8.0, cn=YH, en=TNR, color="222222")

    policy = [
        ("请注意以下有关 LANCHO 知识产权政策", 1.52),
        ("＊深圳市澜潮科技有限公司（以下简称本公司）已申请专利，享有完整合法权益。凡与本公司 SOC 芯片或其他产品相关之专利权，并未授权他人使用。任何以不当手段侵害本公司专利权之公司、团体或个人，本公司将采取一切可行法律行动，制止侵权者之侵权行为，并追讨本公司因侵权所蒙受之损失，或是侵权者所获取之不法利益。", 0.30),
        ("＊深圳市澜潮科技有限公司之名称及标识，均属本公司之注册商标。", 0.34),
        ("＊本公司保留就规格书内产品于可靠性、功能及设计上之改良作进一步说明之权利。惟本公司不就规格内容之使用承担任何责任。文中所述之应用仅供说明用途，本公司不保证亦不表示该等应用无需进一步修改即可适用，亦不建议将产品用于一旦故障或其他因素可对人身构成危害之场所。本公司产品未获授权作为救生、维生装置或系统内之关键元件。本公司有权毋须事先通知而修改产品，最新信息请参阅官方网站：www.lanchotech.com。", 0.44),
    ]
    for txt, before in policy:
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.left_indent = Cm(1.15); pf.right_indent = Cm(1.15)
        pf.space_before = Cm(before); pf.space_after = Cm(0)
        pf.line_spacing = Cm(0.56); pf.line_spacing_rule = WD_LINE_SPACING.EXACTLY
        pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        r = p.add_run(txt)
        set_font(r, 8.0, cn=YH, en=YH, color="222222")


# ---------------- body ----------------
def build(md_path, sku, out_path, title, subtitle, model_line):
    md = io.open(md_path, encoding="utf-8").read().splitlines()
    figs = sorted(glob.glob(os.path.join(BASE, "_assets", "figs", f"SKU{sku}-fig*.png")))

    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
    sec.left_margin = sec.right_margin = Cm(2.3)
    sec.top_margin = Cm(2.4); sec.bottom_margin = Cm(2.2)
    sec.header_distance = Cm(1.27); sec.footer_distance = Cm(1.27)
    sec.different_first_page_header_footer = True

    st = doc.styles["Normal"]
    style_font(st, 10.5)
    st.paragraph_format.line_spacing = 1.35
    st.paragraph_format.space_before = Pt(0)
    st.paragraph_format.space_after = Pt(6)
    st.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    for name, size, before, after in (("Heading 1", 18, 18, 10), ("Heading 2", 13.5, 14, 6), ("Heading 3", 11.5, 10, 4)):
        s = doc.styles[name]
        style_font(s, size, bold=True, cn=CN_HEAD, en=EN_HEAD, color="0F172A")
        s.paragraph_format.space_before = Pt(before)
        s.paragraph_format.space_after = Pt(after)
        s.paragraph_format.keep_with_next = True
        s.paragraph_format.line_spacing = 1.2

    hp = sec.header.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r = hp.add_run(f"{title} · {subtitle}")
    set_font(r, 8.5, color="808080")
    fp = sec.footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for txt, fld in (("第 ", None), ("", "PAGE"), (" 页 / 共 ", None), ("", "NUMPAGES"), (" 页", None)):
        if fld:
            rr = add_field(fp, fld, "1"); set_font(rr, 9, color="595959")
        else:
            rr = fp.add_run(txt); set_font(rr, 9, color="595959")

    build_cover(doc, title, subtitle, model_line)

    # 目录页
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.page_break_before = True
    p.paragraph_format.keep_with_next = True
    r = p.add_run("目　录")
    set_font(r, 16, bold=True, cn=CN_HEAD, en=EN_HEAD, color="0F172A")
    tp = doc.add_paragraph()
    tp.paragraph_format.space_after = Pt(10)
    add_field(tp, 'TOC \\o "1-3" \\h \\z \\u', "（右键“更新域”生成目录）")

    fig_i = [0]
    n_tables = 0
    first_h1 = [True]
    priority_moved = [False]
    skip_toc = False
    i = 0
    heading = ""

    def add_figure(caption):
        if fig_i[0] >= len(figs):
            return
        path = figs[fig_i[0]]
        fig_i[0] += 1
        px_w, px_h = Image.open(path).size
        w_in, h_in = px_w / 192.0, px_h / 192.0
        max_w, max_h = 16.4 / 2.54, 20.0 / 2.54
        scale = min(1.0, max_w / w_in, max_h / h_in)
        pic = doc.add_paragraph()
        pic.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pic.paragraph_format.space_before = Pt(8)
        pic.paragraph_format.space_after = Pt(2)
        pic.paragraph_format.keep_with_next = True
        pic.add_run().add_picture(path, width=Cm(w_in * scale * 2.54))
        cap = doc.add_paragraph()
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cap.paragraph_format.space_after = Pt(10)
        rr = cap.add_run("图 %d　%s" % (fig_i[0], caption))
        set_font(rr, 9, bold=True, cn=CN_HEAD, en=EN_HEAD, color="334155")

    while i < len(md):
        line = md[i].rstrip()
        s = line.strip()
        if not s:
            i += 1; continue
        if s.startswith("#"):
            heading = s.lstrip("#").strip()

        if s == "**目录**":
            skip_toc = True; i += 1; continue
        if skip_toc:
            if s.startswith("**优先级定义**"):
                skip_toc = False
            else:
                i += 1; continue
        if s.startswith("**优先级定义**") and not priority_moved[0]:
            # 让“优先级定义”排在目录之后、正文之前，单独起页
            priority_moved[0] = True
            p = doc.add_paragraph()
            p.paragraph_format.page_break_before = True
            p.paragraph_format.space_before = Pt(0)
            write_rich(p, s, size=10.5)
            i += 1
            continue

        if s.startswith("# "):
            i += 1; continue
        if s.startswith("## "):
            h = doc.add_paragraph(style="Heading 1")
            if first_h1[0] and priority_moved[0]:
                first_h1[0] = False
            else:
                h.paragraph_format.page_break_before = True
            write_rich(h, s[3:], size=18, cn=CN_HEAD, en=EN_HEAD, base_bold=True)
            i += 1; continue
        if s.startswith("### "):
            h = doc.add_paragraph(style="Heading 2")
            write_rich(h, s[4:], size=13.5, cn=CN_HEAD, en=EN_HEAD, base_bold=True)
            i += 1; continue
        if s.startswith("#### "):
            t = s[5:]
            if re.match(r'^\d', t):
                h = doc.add_paragraph(style="Heading 3")
                write_rich(h, t, size=11.5, cn=CN_HEAD, en=EN_HEAD, base_bold=True)
            else:
                p = doc.add_paragraph()
                p.paragraph_format.space_before = Pt(10)
                write_rich(p, t, size=11, cn=CN_HEAD, en=EN_HEAD, base_bold=True)
            i += 1; continue
        if s.startswith("```"):
            lang = s[3:].strip()
            j = i + 1
            block = []
            while j < len(md) and not md[j].strip().startswith("```"):
                block.append(md[j]); j += 1
            i = j + 1
            if lang == "mermaid":
                add_figure(heading.split(None, 1)[-1] if heading else "")
                continue
            for k, bl in enumerate(block):
                p = doc.add_paragraph()
                p.paragraph_format.left_indent = Cm(0.6)
                p.paragraph_format.space_before = Pt(3 if k == 0 else 0)
                p.paragraph_format.space_after = Pt(6 if k == len(block) - 1 else 0)
                p.paragraph_format.line_spacing = 1.1
                p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
                para_shading(p, "F5F7FA")
                r = p.add_run(clean(bl) if bl.strip() else " ")
                set_font(r, 8.5, cn="Consolas", en="Consolas", color="1F2937")
            continue
        if s.startswith("|"):
            rows = []
            j = i
            while j < len(md) and md[j].strip().startswith("|"):
                cells = [c.strip() for c in md[j].strip().strip("|").split("|")]
                if not all(re.fullmatch(r':?-{2,}:?', c or "") for c in cells):
                    rows.append(cells)
                j += 1
            i = j
            ncol = max(len(x) for x in rows)
            n_tables += 1
            table = doc.add_table(rows=0, cols=ncol)
            table.style = "Table Grid"
            table.alignment = WD_TABLE_ALIGNMENT.CENTER
            table.autofit = False
            tblPr = table._tbl.tblPr
            layout = OxmlElement('w:tblLayout'); layout.set(qn('w:type'), 'fixed')
            tblPr.append(layout)
            fs = 9 if ncol <= 4 else 8.5
            # 按内容长度分配列宽，避免长文本列被挤成竖条
            weights = []
            for c in range(ncol):
                vals = [len(re.sub(r'<[^>]+>', '', r[c])) for r in rows if c < len(r)]
                avg = sum(vals) / max(1, len(vals))
                weights.append(max(avg, 4) ** 0.55)
            tot = sum(weights)
            widths = [16.4 * w / tot for w in weights]
            widths = [max(1.9, w) for w in widths]
            k2 = 16.4 / sum(widths)
            widths = [w * k2 for w in widths]
            for c in range(ncol):
                table.columns[c].width = Cm(widths[c])
            for ridx, row in enumerate(rows):
                cells = table.add_row().cells
                for cidx in range(ncol):
                    txt = row[cidx] if cidx < len(row) else ""
                    cell = cells[cidx]
                    cell.width = Cm(widths[cidx])
                    cell.text = ""
                    para = cell.paragraphs[0]
                    para.paragraph_format.space_before = Pt(2)
                    para.paragraph_format.space_after = Pt(2)
                    para.paragraph_format.line_spacing = 1.15
                    txt = re.sub(r'^<br\s*/?>\s*$', '', txt)
                    write_rich(para, txt, size=fs, base_bold=(ridx == 0))
                    if ridx == 0:
                        shade(cell, "EDF2F7")
            k = i
            while k < len(md) and not md[k].strip():
                k += 1
            if k < len(md) and md[k].strip().startswith("|"):
                sp = doc.add_paragraph()
                sp.paragraph_format.space_before = Pt(0); sp.paragraph_format.space_after = Pt(0)
                sp.paragraph_format.line_spacing = 1.0
                rr = sp.add_run(""); rr.font.size = Pt(4)
            continue
        if s.startswith(">"):
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.8)
            p.paragraph_format.space_before = Pt(4)
            p.paragraph_format.space_after = Pt(8)
            pPr = p._p.get_or_add_pPr()
            bdr = OxmlElement('w:pBdr')
            left = OxmlElement('w:left')
            left.set(qn('w:val'), 'single'); left.set(qn('w:sz'), '12')
            left.set(qn('w:space'), '8'); left.set(qn('w:color'), '94A3B8')
            bdr.append(left); pPr.append(bdr)
            write_rich(p, s.lstrip("> "), size=10)
            for r0 in p.runs:
                r0.font.color.rgb = RGBColor.from_string("334155")
            i += 1; continue
        if s == "---":
            i += 1; continue
        m = re.match(r'^(\s*)[-*]\s+(.*)$', line)
        if m:
            indent = len(m.group(1)) // 2
            p = doc.add_paragraph(style="List Bullet" if indent == 0 else "List Bullet 2")
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(3)
            p.paragraph_format.line_spacing = 1.3
            write_rich(p, m.group(2), size=10.5)
            i += 1; continue

        p = doc.add_paragraph()
        write_rich(p, s, size=10.5)
        i += 1

    body_el = doc.element.body
    for tbl in body_el.findall(qn('w:tbl')):
        nxt = tbl.getnext()
        if nxt is None or nxt.tag != qn('w:p'):
            continue
        pPr = nxt.find(qn('w:pPr'))
        if pPr is None:
            pPr = OxmlElement('w:pPr'); nxt.insert(0, pPr)
        sp = pPr.find(qn('w:spacing'))
        if sp is None:
            sp = OxmlElement('w:spacing'); pPr.append(sp)
        sp.set(qn('w:before'), '160')

    settings = doc.settings.element
    uf = OxmlElement('w:updateFields'); uf.set(qn('w:val'), 'true')
    settings.append(uf)
    doc.core_properties.title = f"{title} · {subtitle}"
    doc.core_properties.subject = subtitle
    doc.save(out_path)
    print(f"{os.path.basename(out_path)}: tables={n_tables} figs={fig_i[0]}")
    return n_tables, fig_i[0]
