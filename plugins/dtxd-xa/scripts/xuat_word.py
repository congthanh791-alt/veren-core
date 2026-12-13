# /// script
# requires-python = ">=3.11"
# dependencies = ["python-docx>=1.1"]
# ///
"""Xuất phiếu rà soát Markdown (.md) sang Word (.docx) chuẩn trình bày hành chính VN.

Định dạng theo Nghị định 30/2020/NĐ-CP (cỡ giấy A4, Times New Roman, lề 20/20/30/15 mm,
bảng có tô màu tiêu đề và đánh dấu mức rủi ro Đỏ / Vàng / Xanh).

Cách dùng:
    uv run xuat_word.py <file_nguon.md> [file_dich.docx] [--landscape]
    Nếu không truyền file_dich, xuất cùng thư mục với đuôi .docx.
    Tùy chọn --landscape: khổ ngang A4 (khuyên dùng cho phiếu có bảng chi tiết nhiều cột).
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt, RGBColor

FONT = "Times New Roman"
RE_INLINE = re.compile(r"(\*\*\*.*?\*\*\*|\*\*.*?\*\*|\*[^*]+?\*|`[^`]+?`|\[[^\]]+?\]\([^)]+?\))")

COLOR_PRIMARY = "1B365D"   # xanh đậm hành chính
COLOR_SUB = "E8EEF5"       # nền phụ
COLOR_QUOTE_BG = "FFF8E7"  # nền cảnh báo/miễn trừ
COLOR_QUOTE_BD = "B8860B"
COLOR_RED_BG = "FDECEC"
COLOR_RED_TXT = RGBColor(0x9E, 0x1C, 0x1C)
COLOR_YEL_BG = "FFF7DB"
COLOR_YEL_TXT = RGBColor(0x8A, 0x5A, 0x00)
COLOR_GRN_BG = "EAF6EE"
COLOR_GRN_TXT = RGBColor(0x16, 0x65, 0x34)


def set_cell_shading(cell, fill_hex: str):
    tcPr = cell._tc.get_or_add_tcPr()
    for old in tcPr.findall(qn("w:shd")):
        tcPr.remove(old)
    tcPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>'))


def set_cell_margins(cell, top=60, bottom=60, left=85, right=85):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def set_table_borders(table, color="B0BCCB"):
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="6" w:space="0" w:color="{COLOR_PRIMARY}"/>'
        f'<w:bottom w:val="single" w:sz="6" w:space="0" w:color="{COLOR_PRIMARY}"/>'
        f'<w:left w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
        f'<w:right w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
        f'<w:insideH w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
        f'<w:insideV w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
        f'</w:tblBorders>'
    )
    tblPr.append(borders)


def set_row_cant_split(row):
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:cantSplit"))


def set_row_header(row):
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:tblHeader"))


def style_run(run, size_pt: float, bold=False, italic=False, color: RGBColor | None = None, font=FONT):
    run.font.name = font
    rPr = run._r.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    for attr in ("ascii", "hAnsi", "cs", "eastAsia"):
        rFonts.set(qn(f"w:{attr}"), font)
    run.font.size = Pt(size_pt)
    run.bold = bold
    run.italic = italic
    if color is not None:
        run.font.color.rgb = color


def add_inline(p, text: str, size_pt: float, base_bold=False, base_italic=False, base_color: RGBColor | None = None):
    text = text.replace("<br>", "\n").replace("<br/>", "\n")
    pos = 0
    for m in RE_INLINE.finditer(text):
        if m.start() > pos:
            r = p.add_run(text[pos:m.start()])
            style_run(r, size_pt, base_bold, base_italic, base_color)
        tok = m.group(0)
        if tok.startswith("***") and tok.endswith("***"):
            r = p.add_run(tok[3:-3])
            style_run(r, size_pt, True, True, base_color)
        elif tok.startswith("**") and tok.endswith("**"):
            r = p.add_run(tok[2:-2])
            style_run(r, size_pt, True, base_italic, base_color)
        elif tok.startswith("*") and tok.endswith("*"):
            r = p.add_run(tok[1:-1])
            style_run(r, size_pt, base_bold, True, base_color)
        elif tok.startswith("`") and tok.endswith("`"):
            r = p.add_run(tok[1:-1])
            style_run(r, max(size_pt - 0.5, 8.5), base_bold, base_italic, RGBColor(0x1F, 0x3A, 0x60))
        elif tok.startswith("["):
            lm = re.match(r"\[([^\]]+?)\]\(([^)]+?)\)", tok)
            label = lm.group(1) if lm else tok
            r = p.add_run(label)
            style_run(r, size_pt, base_bold, base_italic, RGBColor(0x11, 0x55, 0xCC))
        pos = m.end()
    if pos < len(text):
        r = p.add_run(text[pos:])
        style_run(r, size_pt, base_bold, base_italic, base_color)


def add_page_number(p):
    r1 = p.add_run("Trang ")
    style_run(r1, 9.5, italic=True, color=RGBColor(0x55, 0x55, 0x55))
    for fld in ("PAGE", " / ", "NUMPAGES"):
        if fld == " / ":
            r = p.add_run(fld)
            style_run(r, 9.5, italic=True, color=RGBColor(0x55, 0x55, 0x55))
        else:
            r = p.add_run()
            style_run(r, 9.5, italic=True, color=RGBColor(0x55, 0x55, 0x55))
            r._r.append(parse_xml(f'<w:fldChar {nsdecls("w")} w:fldCharType="begin"/>'))
            r._r.append(parse_xml(f'<w:instrText {nsdecls("w")} xml:space="preserve"> {fld} </w:instrText>'))
            r._r.append(parse_xml(f'<w:fldChar {nsdecls("w")} w:fldCharType="end"/>'))


def split_md_row(line: str) -> list[str]:
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|"):
        s = s[:-1]
    return [c.strip() for c in s.split("|")]


def is_sep_row(line: str) -> bool:
    cells = split_md_row(line)
    return bool(cells) and all(re.fullmatch(r":?-{2,}:?", c.replace(" ", "")) for c in cells)


def strip_frontmatter(lines: list[str]) -> list[str]:
    if lines and lines[0].strip() == "---":
        for i in range(1, min(len(lines), 60)):
            if lines[i].strip() == "---":
                return lines[i + 1:]
    return lines


def render_quote(doc: Document, text: str):
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    c = tbl.cell(0, 0)
    set_cell_shading(c, COLOR_QUOTE_BG)
    set_cell_margins(c, top=80, bottom=80, left=140, right=120)
    tcPr = c._tc.get_or_add_tcPr()
    tcPr.append(parse_xml(
        f'<w:tcBorders {nsdecls("w")}>'
        f'<w:left w:val="single" w:sz="18" w:space="0" w:color="{COLOR_QUOTE_BD}"/>'
        f'<w:top w:val="single" w:sz="4" w:space="0" w:color="E6D3A3"/>'
        f'<w:right w:val="single" w:sz="4" w:space="0" w:color="E6D3A3"/>'
        f'<w:bottom w:val="single" w:sz="4" w:space="0" w:color="E6D3A3"/>'
        f'</w:tcBorders>'
    ))
    p = c.paragraphs[0]
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.15
    add_inline(p, text, 10.5, base_italic=True, base_color=RGBColor(0x4A, 0x35, 0x00))
    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(4)


def render_table(doc: Document, raw_rows: list[list[str]], content_width_cm: float):
    if not raw_rows:
        return
    ncols = max(len(r) for r in raw_rows)
    rows = [r + [""] * (ncols - len(r)) for r in raw_rows]
    font_sz = 9.0 if ncols >= 7 else (9.5 if ncols >= 5 else 10.5)

    # Heuristic column widths proportional to median/capped text lengths
    weights = []
    for ci in range(ncols):
        hdr = rows[0][ci].lower()
        lens = [len(re.sub(r"[*`\[\]]", "", r[ci])) for r in rows[:25]]
        avg = sum(lens) / max(len(lens), 1)
        if hdr in ("stt", "mã"):
            w = 1.1
        elif "ngày" in hdr and "hành vi" in hdr:
            w = 1.5
        elif hdr in ("mức", "mức rủi ro", "rủi ro", "kết luận"):
            w = 1.4
        elif hdr in ("số lượng", "đạt", "thiếu hs", "thiếu hồ sơ", "cần xác minh", "không áp dụng", "bất đồng"):
            w = 1.2
        else:
            w = max(1.6, min(5.5, avg / 14.0 + 1.1))
        weights.append(w)
    tot = sum(weights)
    widths_cm = [content_width_cm * w / tot for w in weights]

    tbl = doc.add_table(rows=len(rows), cols=ncols)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    set_table_borders(tbl)

    # Set tblGrid
    tblPr = tbl._tbl.tblPr
    tblLayout = parse_xml(f'<w:tblLayout {nsdecls("w")} w:type="fixed"/>')
    tblPr.append(tblLayout)
    tblW = parse_xml(f'<w:tblW {nsdecls("w")} w:w="{int(content_width_cm * 567)}" w:type="dxa"/>')
    tblPr.append(tblW)

    for ri, rdata in enumerate(rows):
        row = tbl.rows[ri]
        set_row_cant_split(row)
        if ri == 0:
            set_row_header(row)
        for ci, val in enumerate(rdata):
            cell = row.cells[ci]
            cell.width = Cm(widths_cm[ci])
            tcPr = cell._tc.get_or_add_tcPr()
            for old in tcPr.findall(qn("w:tcW")):
                tcPr.remove(old)
            tcPr.append(parse_xml(f'<w:tcW {nsdecls("w")} w:w="{int(widths_cm[ci] * 567)}" w:type="dxa"/>'))
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            set_cell_margins(cell, top=48, bottom=48, left=65, right=65)
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.12
            clean = re.sub(r"[*`]", "", val).strip()
            if ri == 0:
                set_cell_shading(cell, COLOR_PRIMARY)
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                add_inline(p, val, font_sz, base_bold=True, base_color=RGBColor(0xFF, 0xFF, 0xFF))
            else:
                bg = "F8FAFC" if ri % 2 == 0 else "FFFFFF"
                txt_color = None
                is_bold = False
                if clean in ("Đỏ", "Không đạt") or clean.startswith("Không đạt"):
                    bg, txt_color, is_bold = COLOR_RED_BG, COLOR_RED_TXT, True
                elif clean in ("Vàng", "Thiếu hồ sơ", "Cần cán bộ xác minh", "Cần xác minh"):
                    bg, txt_color, is_bold = COLOR_YEL_BG, COLOR_YEL_TXT, True
                elif clean in ("Xanh", "Đạt"):
                    bg, txt_color, is_bold = COLOR_GRN_BG, COLOR_GRN_TXT, True
                set_cell_shading(cell, bg)
                if clean.isdigit() or clean in ("—", "-", "Đỏ", "Vàng", "Xanh", "Đạt", "Không đạt", "Thiếu hồ sơ"):
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                add_inline(p, val, font_sz, base_bold=is_bold, base_color=txt_color)
    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(4)


def convert(src: Path, dst: Path, landscape: bool):
    raw = src.read_text(encoding="utf-8").splitlines()
    lines = strip_frontmatter(raw)

    # Auto-landscape if any table has >= 7 columns and caller didn't force otherwise
    auto_land = landscape
    if not landscape:
        for ln in lines:
            if ln.strip().startswith("|") and len(split_md_row(ln)) >= 7:
                auto_land = True
                break

    doc = Document()
    sec = doc.sections[0]
    if auto_land:
        sec.orientation = WD_ORIENT.LANDSCAPE
        sec.page_width = Cm(29.7)
        sec.page_height = Cm(21.0)
        sec.top_margin = Cm(1.5)
        sec.bottom_margin = Cm(1.5)
        sec.left_margin = Cm(1.8)
        sec.right_margin = Cm(1.5)
        cw = 29.7 - 1.8 - 1.5
    else:
        sec.orientation = WD_ORIENT.PORTRAIT
        sec.page_width = Cm(21.0)
        sec.page_height = Cm(29.7)
        sec.top_margin = Cm(2.0)
        sec.bottom_margin = Cm(2.0)
        sec.left_margin = Cm(3.0)
        sec.right_margin = Cm(1.5)
        cw = 21.0 - 3.0 - 1.5

    # Header / Footer
    hp = sec.header.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    hr = hp.add_run(f"Tài liệu tham khảo nội bộ UBND cấp xã  |  {src.name}")
    style_run(hr, 9.0, italic=True, color=RGBColor(0x66, 0x66, 0x66))
    fp = sec.footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_page_number(fp)

    normal = doc.styles["Normal"]
    normal.font.name = FONT
    normal.font.size = Pt(11.5)

    i, n = 0, len(lines)
    while i < n:
        ln = lines[i]
        s = ln.strip()
        if not s or s.startswith("<!--"):
            i += 1
            continue
        if s == "---":
            p = doc.add_paragraph()
            pPr = p._p.get_or_add_pPr()
            pPr.append(parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="6" w:space="1" w:color="CCCCCC"/></w:pBdr>'))
            i += 1
            continue
        if s.startswith(">"):
            q = []
            while i < n and lines[i].strip().startswith(">"):
                q.append(lines[i].strip().lstrip(">").strip())
                i += 1
            render_quote(doc, " ".join(q))
            continue
        if s.startswith("|") and i + 1 < n and is_sep_row(lines[i + 1]):
            trows = [split_md_row(lines[i])]
            i += 2
            while i < n and lines[i].strip().startswith("|"):
                trows.append(split_md_row(lines[i]))
                i += 1
            render_table(doc, trows, cw)
            continue
        hm = re.match(r"^(#{1,4})\s+(.*)$", s)
        if hm:
            lvl = len(hm.group(1))
            txt = hm.group(2).strip()
            p = doc.add_paragraph()
            p.paragraph_format.keep_with_next = True
            if lvl == 1:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p.paragraph_format.space_before = Pt(6)
                p.paragraph_format.space_after = Pt(8)
                add_inline(p, txt, 15.0, base_bold=True, base_color=RGBColor(0x1B, 0x36, 0x5D))
            elif lvl == 2:
                p.paragraph_format.space_before = Pt(10)
                p.paragraph_format.space_after = Pt(4)
                pPr = p._p.get_or_add_pPr()
                pPr.append(parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="6" w:space="2" w:color="{COLOR_PRIMARY}"/></w:pBdr>'))
                add_inline(p, txt, 12.5, base_bold=True, base_color=RGBColor(0x1B, 0x36, 0x5D))
            elif lvl == 3:
                p.paragraph_format.space_before = Pt(7)
                p.paragraph_format.space_after = Pt(3)
                add_inline(p, txt, 11.5, base_bold=True, base_color=RGBColor(0x2B, 0x4C, 0x7E))
            else:
                p.paragraph_format.space_before = Pt(5)
                p.paragraph_format.space_after = Pt(2)
                add_inline(p, txt, 11.0, base_bold=True, base_italic=True)
            i += 1
            continue
        bm = re.match(r"^(\s*)[-*]\s+(.*)$", ln)
        if bm:
            indent = len(bm.group(1)) // 2
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.6 + indent * 0.5)
            p.paragraph_format.first_line_indent = Cm(-0.35)
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.line_spacing = 1.15
            r = p.add_run("•  ")
            style_run(r, 11.0, bold=True, color=RGBColor(0x1B, 0x36, 0x5D))
            add_inline(p, bm.group(2).strip(), 11.0)
            i += 1
            continue
        nm = re.match(r"^(\d+)\.\s+(.*)$", s)
        if nm:
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.7)
            p.paragraph_format.first_line_indent = Cm(-0.45)
            p.paragraph_format.space_before = Pt(1.5)
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.line_spacing = 1.15
            r = p.add_run(f"{nm.group(1)}. ")
            style_run(r, 11.0, bold=True, color=RGBColor(0x1B, 0x36, 0x5D))
            add_inline(p, nm.group(2).strip(), 11.0)
            i += 1
            continue
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(1.5)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.line_spacing = 1.18
        add_inline(p, s, 11.0)
        i += 1

    dst.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(dst))
    print(f"Đã xuất Word ({'ngang' if auto_land else 'dọc'} A4): {dst} ({dst.stat().st_size:,} bytes)")


def main(argv: list[str]) -> int:
    landscape = "--landscape" in argv
    pos = [a for a in argv if not a.startswith("--")]
    if not pos:
        print(__doc__)
        return 2
    src = Path(pos[0])
    if not src.is_file():
        print(f"Không tìm thấy file: {src}")
        return 1
    dst = Path(pos[1]) if len(pos) >= 2 else src.with_suffix(".docx")
    convert(src, dst, landscape)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
