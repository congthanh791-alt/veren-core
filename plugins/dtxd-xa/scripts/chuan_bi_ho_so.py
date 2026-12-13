# /// script
# requires-python = ">=3.11"
# dependencies = ["python-docx>=1.1", "pypdf>=4", "openpyxl>=3.1"]
# ///
"""Chuẩn bị hồ sơ dự án cho agent rà soát.

    uv run chuan_bi_ho_so.py "E:\\DU AN\\<mã dự án>"

Việc làm:
1. Quét các thư mục giai đoạn 01_..07_ (CHỈ ĐỌC hồ sơ gốc).
2. CỔNG BẢO MẬT: tài liệu có dấu MẬT / TỐI MẬT / TUYỆT MẬT / "BÍ MẬT NHÀ NƯỚC" ở phần đầu -> CHẶN,
   không trích xuất nội dung, ghi vào danh sách chặn.
3. Cảnh báo tài liệu đấu thầu nhạy cảm (giá gói thầu, HSDT, báo cáo đánh giá) chưa công khai.
4. Chuyển .docx/.pdf/.xlsx/.md/.txt sang Markdown tại 00_AI_Ra soat\\_van-ban-text\\<giai đoạn>\\
5. Ghi 00_AI_Ra soat\\_DANH-MUC-HO-SO.md (danh mục, ngày tài liệu nhận diện được, cảnh báo).
Bỏ qua file bắt đầu bằng _DAP-AN / _KIEM-THU (đáp án kiểm thử) và ~$ (file tạm Word).
Mã thoát: 0 bình thường; 3 nếu có tài liệu bị CHẶN do bảo mật.
"""
from __future__ import annotations

import re
import sys
import unicodedata
from datetime import datetime
from pathlib import Path

STAGES = ["01_Chu truong", "02_Du an-BCKTKT", "03_Thiet ke-Du toan", "04_Lua chon nha thau",
          "05_Hop dong-Thi cong", "06_Nghiem thu-Thanh toan", "07_Quyet toan"]
RE_MAT = re.compile(
    r"(?:^|[\|\[\(\s#*\"'“‘`>-])(?:ĐỘ\s*MẬT\s*:?\s*)?(?:TUYỆT\s+MẬT|TỐI\s+MẬT|(?<!BẢO )(?<!BÍ )MẬT(?!\s+(?:ĐỘ|KHẨU)))(?:$|[\|\]\)\s#*\"'”’`.,:;!<-])"
    r"|BÍ\s+MẬT\s+NHÀ\s+NƯỚC",
    re.M,
)
RE_MAT_FNAME = re.compile(r"(?:^|[_\-\s.])(MẬT|TỐI[\s_-]*MẬT|TUYỆT[\s_-]*MẬT)(?:$|[_\-\s.])")
RE_NHAY_CAM = re.compile(r"(giá gói thầu|dự toán gói thầu|hồ sơ dự thầu|HSDT|E-HSDT|báo cáo đánh giá|"
                         r"biên bản đánh giá|tổ chuyên gia|xếp hạng nhà thầu)", re.I)
RE_NGAY = re.compile(r"ngày\s+(\d{1,2})\s+tháng\s+(\d{1,2})\s+năm\s+(\d{4})")
RE_SO = re.compile(r"Số\s*:\s*\*?\*?([^\s|*]+)")
SKIP_PREFIX = ("_DAP-AN", "_KIEM-THU", "~$")
SPACES = re.compile(r"[\u00a0\u2002\u2003\u2009\u200b\u202f\t ]+")


def norm(s: str) -> str:
    return SPACES.sub(" ", unicodedata.normalize("NFC", s)).strip()


def docx_text(p: Path) -> str:
    from docx import Document
    from docx.table import Table
    from docx.text.paragraph import Paragraph
    doc = Document(str(p))
    out = []
    # Quét cả header các section (nhiều văn bản đóng dấu MẬT ở đầu trang)
    seen_hdr = set()
    for sec in doc.sections:
        for hp in sec.header.paragraphs:
            ht = norm(hp.text)
            if ht and ht not in seen_hdr:
                seen_hdr.add(ht)
                out.append(ht)
    for child in doc.element.body.iterchildren():
        tag = child.tag.rsplit("}", 1)[-1]
        if tag == "p":
            t = norm(Paragraph(child, doc).text)
            if t:
                out.append(t)
        elif tag == "tbl":
            rows = []
            for r in Table(child, doc).rows:
                cells, prev = [], None
                for c in r.cells:
                    if c._tc is prev:
                        continue
                    prev = c._tc
                    cells.append(norm(c.text).replace("|", "/"))
                rows.append(cells)
            if rows:
                w = max(len(r) for r in rows)
                rows = [r + [""] * (w - len(r)) for r in rows]
                out.append("| " + " | ".join(rows[0]) + " |")
                out.append("|" + "---|" * w)
                out += ["| " + " | ".join(r) + " |" for r in rows[1:]]
    return "\n".join(out)


def pdf_text(p: Path) -> str:
    from pypdf import PdfReader
    pages = []
    for i, page in enumerate(PdfReader(str(p)).pages, 1):
        pages.append(f"<!-- trang {i} -->\n" + (page.extract_text() or ""))
    return "\n".join(pages)


def xlsx_text(p: Path) -> str:
    from openpyxl import load_workbook
    wb = load_workbook(str(p), data_only=True, read_only=True)
    out = []
    for ws in wb.worksheets:
        out.append(f"## Sheet: {ws.title}")
        for row in ws.iter_rows(values_only=True):
            vals = ["" if v is None else str(v).replace("|", "/") for v in row]
            if any(vals):
                out.append("| " + " | ".join(vals) + " |")
    return "\n".join(out)


def extract(p: Path) -> str | None:
    s = p.suffix.lower()
    if s == ".docx":
        return docx_text(p)
    if s == ".pdf":
        return pdf_text(p)
    if s in (".xlsx", ".xlsm"):
        return xlsx_text(p)
    if s in (".md", ".txt"):
        return unicodedata.normalize("NFC", p.read_text(encoding="utf-8-sig", errors="replace")).lstrip("\ufeff")
    return None


def main(project: Path) -> int:
    if not project.is_dir():
        print(f"Không thấy thư mục dự án: {project}")
        return 2
    ai = project / "00_AI_Ra soat"
    txt_root = ai / "_van-ban-text"
    txt_root.mkdir(parents=True, exist_ok=True)
    rows, blocked, sensitive, unreadable = [], [], [], []
    for stage in STAGES:
        sdir = project / stage
        if not sdir.is_dir():
            rows.append((stage, "(chưa có thư mục)", "", "", "", ""))
            continue
        files = [f for f in sorted(sdir.rglob("*")) if f.is_file() and not f.name.startswith(SKIP_PREFIX)]
        if not files:
            rows.append((stage, "(trống - THIẾU HỒ SƠ)", "", "", "", ""))
        for f in files:
            rel = f.relative_to(project).as_posix()
            try:
                text = extract(f)
            except Exception as e:  # noqa: BLE001
                text, err = None, repr(e)
            else:
                err = ""
            if text is None:
                unreadable.append(rel)
                rows.append((stage, rel, "", "", "KHÔNG ĐỌC ĐƯỢC" + (f" ({err})" if err else f" (định dạng {f.suffix})"), ""))
                continue
            head = unicodedata.normalize("NFC", "\n".join(text.splitlines()[:40])).lstrip("\ufeff")
            out = txt_root / stage / (f.stem + ".md")
            if RE_MAT.search(head) or RE_MAT_FNAME.search(unicodedata.normalize("NFC", f.name)):
                if out.exists():
                    out.unlink()
                blocked.append(rel)
                rows.append((stage, rel, "", "", "⛔ CHẶN - TÀI LIỆU MẬT, KHÔNG TRÍCH XUẤT", ""))
                continue
            if f.suffix.lower() == ".pdf" and len(text.strip()) < 200:
                unreadable.append(rel)
                rows.append((stage, rel, "", "", "PDF dạng ảnh/scan - cần OCR", ""))
                continue
            ngay = RE_NGAY.search(head)
            so = RE_SO.search(head)
            canh_bao = ""
            if stage.startswith("04") and RE_NHAY_CAM.search(text):
                canh_bao = "⚠ Thông tin đấu thầu - kiểm tra đã công khai chưa"
                sensitive.append(rel)
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(f"<!-- Trích xuất từ: {rel} | {datetime.now():%Y-%m-%d %H:%M} -->\n\n{text}\n", encoding="utf-8")
            rows.append((stage, rel, so.group(1) if so else "",
                         f"{ngay.group(3)}-{int(ngay.group(2)):02d}-{int(ngay.group(1)):02d}" if ngay else "",
                         canh_bao, out.relative_to(project).as_posix()))
    lines = [f"# DANH MỤC HỒ SƠ - {project.name}", "",
             f"Lập tự động lúc {datetime.now():%Y-%m-%d %H:%M} bởi chuan_bi_ho_so.py. Agent đọc bản text ở cột cuối; hồ sơ gốc chỉ đọc.", "",
             "| Giai đoạn | File gốc | Số hiệu nhận diện | Ngày nhận diện | Cảnh báo | Bản text cho agent |", "|---|---|---|---|---|---|"]
    lines += ["| " + " | ".join(r) + " |" for r in rows]
    lines += ["", f"- Tài liệu bị CHẶN do bảo mật: {len(blocked)}", f"- Tài liệu đấu thầu cần lưu ý bảo mật: {len(sensitive)}",
              f"- Tài liệu không đọc được: {len(unreadable)}"]
    (ai / "_DANH-MUC-HO-SO.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Đã chuẩn bị {sum(1 for r in rows if r[5])} tài liệu -> {ai / '_DANH-MUC-HO-SO.md'}")
    for b in blocked:
        print(f"  ⛔ CHẶN (MẬT): {b}")
    for s in sensitive:
        print(f"  ⚠ Đấu thầu nhạy cảm: {s}")
    for u in unreadable:
        print(f"  ? Không đọc được: {u}")
    return 3 if blocked else 0


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    sys.exit(main(Path(sys.argv[1])))
