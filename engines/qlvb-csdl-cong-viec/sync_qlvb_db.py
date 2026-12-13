import argparse
import csv
import datetime
import os
import re
import sqlite3
from collections import Counter, defaultdict
from pathlib import Path

import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

BASE_DIR = Path(r"E:\AI\03_projects\qlvb-csdl-cong-viec")
CSV_PATH = BASE_DIR / "QLVB-908-VAN-BAN.csv"
DU_AN_DIR = Path(r"E:\DU AN")
DB_PATH = BASE_DIR / "qlvb_congviec.db"
XLSX_PATH = BASE_DIR / "QLVB-CSDL-CONG-VIEC.xlsx"

# Security guard: detect classified markers without reading/storing them
RE_MAT_CASE = re.compile(r"(?<![A-Za-zÀ-ỹ0-9])(MẬT|TỐI MẬT|TUYỆT MẬT)(?![A-Za-zÀ-ỹ0-9])")
RE_MAT_ICASE = re.compile(r"tối mật|tuyệt mật|bí mật nhà nước", re.IGNORECASE)

RE_DTXD_WIDE = re.compile(
    r"đầu tư công|giải ngân|vốn đầu tư|vốn bồi thường|dự án|công trình|xây dựng|đấu thầu|"
    r"đất đai|thu hồi đất|giao đất|cho thuê đất|sử dụng đất|quyền sử dụng đất|bảng giá đất|"
    r"quy hoạch|bồi thường|giải phóng mặt bằng|tái định cư|sửa chữa|cải tạo|nâng cấp|kiến thiết|"
    r"chủ đầu tư|quyết toán|nghiệm thu|hạ tầng|thủy lợi|\bkè\b|cấp nước|thoát nước|"
    r"chống ngập|sạt lở|giao thông|đường |khu dân cư|cụm công nghiệp|thẩm định giá vật tư|"
    r"thẩm định dự toán|đô thị|nông thôn mới|nhà ở xã hội|khoáng sản|mỏ cát|san lấp",
    re.IGNORECASE,
)

RE_NON_DTXD_FP = re.compile(
    r"chiêu sinh|nhập học|khóa đào tạo|lớp bồi dưỡng|tập huấn|"
    r"tổ chức các hoạt động hưởng ứng|hội thi|văn nghệ|thể thao|phát quang.*lưới điện",
    re.IGNORECASE,
)

RE_DTXD_STRONG = re.compile(
    r"đầu tư công|thu hồi đất|bồi thường|quy hoạch|công trình|dự án đầu tư|giải ngân",
    re.IGNORECASE,
)


def is_classified(row: dict) -> bool:
    for field in ("loai_vb", "so_ky_hieu", "trich_yeu"):
        val = (row.get(field) or "").strip()
        if RE_MAT_CASE.search(val) or RE_MAT_ICASE.search(val):
            return True
    return False


def scan_du_an_folders() -> list[str]:
    if not DU_AN_DIR.exists():
        return []
    return sorted([p.name for p in DU_AN_DIR.iterdir() if p.is_dir()])


def match_du_an_noi_bo(trich_yeu: str, folders: list[str]) -> str:
    if not folders:
        return ""
    low = trich_yeu.lower()
    for f in folders:
        tokens = [t for t in re.split(r"[_\-\s]+", f.lower()) if len(t) >= 3 and t not in ("mau", "001")]
        if tokens and all(t in low for t in tokens[:3]):
            return f
        if "đường giao thông liên ấp" in low and "lien_ap" in f.lower():
            return f
        if "đường giao thông xã" in low and "duong gt xa" in f.lower():
            return f
    return ""


def classify_row(row: dict, folders: list[str]) -> dict:
    section = (row.get("section") or "").strip()
    nhom_goc = (row.get("nhom") or "").strip()
    vai_tro = (row.get("vai_tro") or "").strip()
    han_xu_ly = (row.get("han_xu_ly") or "").strip()
    trich_yeu = (row.get("trich_yeu") or "").strip()

    # 1. is_dtxd_keep
    if nhom_goc == "ĐTXD / Đất đai / Quy hoạch":
        is_keep = True
    elif RE_DTXD_WIDE.search(trich_yeu):
        if RE_NON_DTXD_FP.search(trich_yeu) and not RE_DTXD_STRONG.search(trich_yeu):
            is_keep = False
        else:
            is_keep = True
    else:
        is_keep = False

    # 2. linh_vuc_con
    if is_keep:
        if re.search(r"đầu tư công|giải ngân|kế hoạch vốn|vốn đầu tư|bố trí vốn|điều chỉnh kế hoạch.*vốn", trich_yeu, re.I):
            linh_vuc = "Đầu tư công / Giải ngân"
        elif re.search(r"đất đai|thu hồi đất|giao đất|cho thuê đất|sử dụng đất|bảng giá đất|bồi thường|giải phóng mặt bằng|tái định cư|địa chính|chuyển mục đích|giấy chứng nhận", trich_yeu, re.I):
            linh_vuc = "Đất đai / GPMB / Tái định cư"
        elif re.search(r"quy hoạch|đô thị|nông thôn mới|phân khu|1/500|1/2000|kiến trúc", trich_yeu, re.I):
            linh_vuc = "Quy hoạch / Đô thị"
        elif re.search(r"đấu thầu|lựa chọn nhà thầu|thẩm định|thẩm tra|quyết toán|nghiệm thu|chủ đầu tư|hợp đồng thi công", trich_yeu, re.I):
            linh_vuc = "Đấu thầu / Thẩm định / Quyết toán"
        else:
            linh_vuc = "Xây dựng / Hạ tầng / Giao thông"
    else:
        linh_vuc = nhom_goc

    # 3. cum_du_an
    low = trich_yeu.lower()
    if not is_keep:
        cum = f"Ngoài ĐTXD - {nhom_goc}"
    elif "suối đá" in low:
        cum = "Kè Suối Đá / Chống sạt lở - ngập úng"
    elif "suối ráng" in low:
        cum = "Dự án / Công trình Suối Ráng"
    elif "suối muồng" in low:
        cum = "Dự án / Công trình Suối Muồng"
    elif "vành đai bàu bàng" in low or "bàu bàng" in low:
        cum = "Đường vành đai Bàu Bàng"
    elif "bình trung" in low and ("tái định cư" in low or "khu dân cư" in low or "kdc" in low):
        cum = "KDC Tái định cư ấp Bình Trung"
    elif re.search(r"2026\s*[-–]\s*2030|đầu tư công|giải ngân|kế hoạch vốn|vốn đầu tư", low):
        cum = "Kế hoạch ĐTC 2026-2030 & Giải ngân"
    elif re.search(r"chống ngập|sạt lở|kè\b|thủy lợi|thoát nước|cấp nước", low):
        cum = "Hạ tầng thủy lợi / Chống ngập - sạt lở"
    elif re.search(r"bồi thường|giải phóng mặt bằng|thu hồi đất|tái định cư|bảng giá đất|giao đất", low):
        cum = "Bồi thường GPMB / Thu hồi đất / Tái định cư"
    elif re.search(r"ven biển|khu dân cư|cụm công nghiệp|nhà ở xã hội", low):
        cum = "Dự án ven biển / KDC / Cụm CN"
    elif re.search(r"quy hoạch|đô thị|nông thôn mới|1/500|1/2000", low):
        cum = "Quy hoạch xây dựng & Đô thị"
    elif re.search(r"đấu thầu|thẩm định|thẩm tra|quyết toán|nghiệm thu", low):
        cum = "Thẩm định / Đấu thầu / Quyết toán"
    else:
        cum = "Đường giao thông / Hạ tầng xã"

    # 4. muc_uu_tien
    if han_xu_ly or nhom_goc == "Hỏa tốc / Khẩn" or re.search(r"khẩn|hỏa tốc", trich_yeu, re.I):
        uu_tien = "1 - Khẩn / Có hạn"
    elif vai_tro == "XLC":
        uu_tien = "2 - Xử lý chính (XLC)"
    elif vai_tro == "PH":
        uu_tien = "3 - Phối hợp (PH)"
    else:
        uu_tien = "4 - Xem để biết"

    # 5. quyet_dinh
    if is_keep:
        quyet_dinh = "GIU_LAI"
    elif section == "Văn bản đến chờ xử lý" and vai_tro == "XLC":
        quyet_dinh = "CAN_DUYET_XLC"
    else:
        quyet_dinh = "KET_THUC"

    ma_du_an = match_du_an_noi_bo(trich_yeu, folders) if is_keep else ""

    return {
        "is_dtxd_keep": 1 if is_keep else 0,
        "linh_vuc_con": linh_vuc,
        "cum_du_an": cum,
        "ma_du_an_noi_bo": ma_du_an,
        "muc_uu_tien": uu_tien,
        "quyet_dinh": quyet_dinh,
    }


def init_db(conn: sqlite3.Connection) -> None:
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS van_ban (
            doc_key TEXT PRIMARY KEY,
            section TEXT,
            stt TEXT,
            nhom_goc TEXT,
            vai_tro TEXT,
            loai_vb TEXT,
            so_den TEXT,
            so_ky_hieu TEXT,
            ngay_vb TEXT,
            ngay_den TEXT,
            han_xu_ly TEXT,
            don_vi TEXT,
            files TEXT,
            trich_yeu TEXT,
            is_dtxd_keep INTEGER,
            linh_vuc_con TEXT,
            cum_du_an TEXT,
            ma_du_an_noi_bo TEXT,
            muc_uu_tien TEXT,
            quyet_dinh TEXT,
            trang_thai_xu_ly TEXT DEFAULT 'Mới',
            can_bo_phoi_hop TEXT DEFAULT '',
            ghi_chu TEXT DEFAULT '',
            da_doc_qlvb INTEGER DEFAULT 0,
            da_ket_thuc_qlvb INTEGER DEFAULT 0,
            updated_at TEXT
        );

        CREATE TABLE IF NOT EXISTS du_an_nhiem_vu (
            cum_du_an TEXT PRIMARY KEY,
            so_vb INTEGER,
            so_xlc INTEGER,
            so_khan_co_han INTEGER,
            ma_du_an_noi_bo TEXT,
            vb_moi_nhat TEXT
        );

        CREATE TABLE IF NOT EXISTS nhat_ky_thao_tac (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            thoi_gian TEXT,
            pha TEXT,
            muc TEXT,
            so_luong INTEGER,
            bo_qua_mat INTEGER,
            ghi_chu TEXT
        );
        """
    )
    conn.commit()


def parse_vn_date(s: str) -> tuple:
    m = re.match(r"(\d{2})/(\d{2})/(\d{4})", (s or "").strip())
    if m:
        return (int(m.group(3)), int(m.group(2)), int(m.group(1)))
    return (0, 0, 0)


def rebuild_du_an_table(conn: sqlite3.Connection) -> None:
    rows = conn.execute(
        """
        SELECT cum_du_an, vai_tro, muc_uu_tien, ma_du_an_noi_bo, ngay_vb
        FROM van_ban
        WHERE is_dtxd_keep = 1
        """
    ).fetchall()
    grouped = defaultdict(list)
    for r in rows:
        grouped[r[0]].append(r)

    if grouped:
        placeholders = ",".join("?" for _ in grouped)
        conn.execute(
            f"DELETE FROM du_an_nhiem_vu WHERE cum_du_an NOT IN ({placeholders})",
            tuple(grouped.keys()),
        )
    else:
        conn.execute("DELETE FROM du_an_nhiem_vu")

    for cum, items in grouped.items():
        so_vb = len(items)
        so_xlc = sum(1 for x in items if x[1] == "XLC")
        so_khan = sum(1 for x in items if x[2].startswith("1 -"))
        ma = next((x[3] for x in items if x[3]), "")
        latest = max((x[4] for x in items if x[4]), key=parse_vn_date, default="")
        conn.execute(
            """
            INSERT INTO du_an_nhiem_vu (cum_du_an, so_vb, so_xlc, so_khan_co_han, ma_du_an_noi_bo, vb_moi_nhat)
            VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT(cum_du_an) DO UPDATE SET
                so_vb = excluded.so_vb,
                so_xlc = excluded.so_xlc,
                so_khan_co_han = excluded.so_khan_co_han,
                ma_du_an_noi_bo = excluded.ma_du_an_noi_bo,
                vb_moi_nhat = excluded.vb_moi_nhat
            """,
            (cum, so_vb, so_xlc, so_khan, ma, latest),
        )
    conn.commit()


def ingest_csv(conn: sqlite3.Connection) -> tuple[int, int]:
    folders = scan_du_an_folders()
    now = datetime.datetime.now().isoformat(timespec="seconds")
    inserted = 0
    skipped_mat = 0

    with open(CSV_PATH, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if is_classified(row):
                skipped_mat += 1
                continue

            section = (row.get("section") or "").strip()
            so_ky_hieu = (row.get("so_ky_hieu") or "").strip()
            ngay_vb = (row.get("ngay_vb") or "").strip()
            so_den = (row.get("so_den") or "").strip()
            stt = (row.get("stt") or "").strip()
            doc_key = f"{section}|{so_ky_hieu}|{ngay_vb}|{so_den or stt}"

            c = classify_row(row, folders)
            conn.execute(
                """
                INSERT INTO van_ban (
                    doc_key, section, stt, nhom_goc, vai_tro, loai_vb, so_den, so_ky_hieu,
                    ngay_vb, ngay_den, han_xu_ly, don_vi, files, trich_yeu,
                    is_dtxd_keep, linh_vuc_con, cum_du_an, ma_du_an_noi_bo, muc_uu_tien, quyet_dinh,
                    updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(doc_key) DO UPDATE SET
                    stt=excluded.stt,
                    nhom_goc=excluded.nhom_goc,
                    vai_tro=excluded.vai_tro,
                    loai_vb=excluded.loai_vb,
                    ngay_den=excluded.ngay_den,
                    han_xu_ly=excluded.han_xu_ly,
                    don_vi=excluded.don_vi,
                    files=excluded.files,
                    trich_yeu=excluded.trich_yeu,
                    is_dtxd_keep=excluded.is_dtxd_keep,
                    linh_vuc_con=excluded.linh_vuc_con,
                    cum_du_an=excluded.cum_du_an,
                    ma_du_an_noi_bo=excluded.ma_du_an_noi_bo,
                    muc_uu_tien=excluded.muc_uu_tien,
                    quyet_dinh=CASE
                        WHEN van_ban.quyet_dinh IN ('GIU_LAI', 'KET_THUC', 'CAN_DUYET_XLC')
                        THEN excluded.quyet_dinh
                        ELSE van_ban.quyet_dinh
                    END,
                    updated_at=excluded.updated_at
                """,
                (
                    doc_key,
                    section,
                    stt,
                    (row.get("nhom") or "").strip(),
                    (row.get("vai_tro") or "").strip(),
                    (row.get("loai_vb") or "").strip(),
                    so_den,
                    so_ky_hieu,
                    ngay_vb,
                    (row.get("ngay_den") or "").strip(),
                    (row.get("han_xu_ly") or "").strip(),
                    (row.get("don_vi") or "").strip(),
                    (row.get("files") or "").strip(),
                    (row.get("trich_yeu") or "").strip(),
                    c["is_dtxd_keep"],
                    c["linh_vuc_con"],
                    c["cum_du_an"],
                    c["ma_du_an_noi_bo"],
                    c["muc_uu_tien"],
                    c["quyet_dinh"],
                    now,
                ),
            )
            inserted += 1

    conn.commit()
    rebuild_du_an_table(conn)
    return inserted, skipped_mat


def style_sheet(ws, headers: list[str], widths: list[int], start_row: int = 1) -> None:
    thin = Side(border_style="thin", color="D0D7DE")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    header_fill = PatternFill("solid", fgColor="1F4E78")
    header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")

    for idx, h in enumerate(headers, start=1):
        cell = ws.cell(row=start_row, column=idx, value=h)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = border
        ws.column_dimensions[get_column_letter(idx)].width = widths[idx - 1]

    ws.row_dimensions[start_row].height = 28
    ws.freeze_panes = f"A{start_row + 1}"
    if ws.max_row >= start_row:
        ws.auto_filter.ref = f"A{start_row}:{get_column_letter(len(headers))}{ws.max_row}"


def export_excel(conn: sqlite3.Connection) -> None:
    wb = openpyxl.Workbook()
    thin = Side(border_style="thin", color="D0D7DE")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    body_font = Font(name="Calibri", size=10)
    bold_font = Font(name="Calibri", size=10, bold=True)

    fill_red = PatternFill("solid", fgColor="FCE4D6")
    fill_yellow = PatternFill("solid", fgColor="FFF2CC")
    fill_green = PatternFill("solid", fgColor="E2EFDA")
    fill_blue = PatternFill("solid", fgColor="D9E1F2")
    fill_gray = PatternFill("solid", fgColor="F2F2F2")

    all_rows = conn.execute("SELECT * FROM van_ban").fetchall()
    cols = [d[0] for d in conn.execute("SELECT * FROM van_ban LIMIT 1").description]
    docs = [dict(zip(cols, r)) for r in all_rows]

    # Sheet 1: Dashboard_TongHop
    ws1 = wb.active
    ws1.title = "Dashboard_TongHop"
    ws1["A1"] = "CƠ SỞ DỮ LIỆU CÔNG VIỆC QLVB — UBND XÃ BÌNH CHÂU"
    ws1["A1"].font = Font(name="Calibri", size=14, bold=True, color="1F4E78")
    ws1["A2"] = f"Cập nhật lúc: {datetime.datetime.now().strftime('%d/%m/%Y %H:%M:%S')} | Tổng văn bản thường trong CSDL: {len(docs)} (7 văn bản MẬT được bảo vệ, không đọc/không lưu)"
    ws1["A2"].font = Font(name="Calibri", size=10, italic=True, color="595959")

    def write_summary_table(start_r: int, title: str, data_pairs: list[tuple[str, int]]):
        ws1.cell(row=start_r, column=1, value=title).font = Font(name="Calibri", size=11, bold=True, color="1F4E78")
        r = start_r + 1
        for k, v in data_pairs:
            c1 = ws1.cell(row=r, column=1, value=k)
            c2 = ws1.cell(row=r, column=2, value=v)
            c1.font = body_font
            c2.font = bold_font
            c1.border = border
            c2.border = border
            r += 1
        return r + 1

    qd_counts = Counter(d["quyet_dinh"] for d in docs)
    next_r = write_summary_table(
        4,
        "1. Phân loại hành động (Dry-Run Pha 2)",
        [
            ("GIU_LAI (ĐTXD / Đất đai / Quy hoạch / ĐTC mở rộng)", qd_counts.get("GIU_LAI", 0)),
            ("CAN_DUYET_XLC (Xử lý chính ngoài ĐTXD — cần bạn duyệt)", qd_counts.get("CAN_DUYET_XLC", 0)),
            ("KET_THUC (Hành chính, Giấy mời, Báo cáo, Chi thường xuyên)", qd_counts.get("KET_THUC", 0)),
            ("Tổng cộng trong CSDL", len(docs)),
        ],
    )

    kept_docs = [d for d in docs if d["is_dtxd_keep"] == 1]
    lv_counts = Counter(d["linh_vuc_con"] for d in kept_docs)
    next_r = write_summary_table(
        next_r,
        "2. Chi tiết nhóm GIỮ LẠI (ĐTXD / Đất đai / Quy hoạch / ĐTC)",
        sorted(lv_counts.items(), key=lambda x: -x[1]),
    )

    ut_counts = Counter(d["muc_uu_tien"] for d in kept_docs)
    next_r = write_summary_table(
        next_r,
        "3. Theo mức ưu tiên (trong nhóm GIỮ LẠI)",
        sorted(ut_counts.items(), key=lambda x: x[0]),
    )

    sec_counts = Counter(d["section"] for d in docs)
    read_counts = sum(1 for d in docs if d["da_doc_qlvb"] == 1)
    closed_counts = sum(1 for d in docs if d["da_ket_thuc_qlvb"] == 1)
    write_summary_table(
        next_r,
        "4. Tình trạng đồng bộ trên QLVB",
        [
            ("Văn bản đến chờ xử lý (trong CSDL)", sec_counts.get("Văn bản đến chờ xử lý", 0)),
            ("Văn bản xem để biết (trong CSDL)", sec_counts.get("Văn bản xem để biết", 0)),
            ("Đã đánh dấu đã đọc trên QLVB", read_counts),
            ("Đã kết thúc trên QLVB", closed_counts),
        ],
    )
    ws1.column_dimensions["A"].width = 58
    ws1.column_dimensions["B"].width = 18

    # Sheet 2: Viec_DTXD_CanXuLy
    ws2 = wb.create_sheet("Viec_DTXD_CanXuLy")
    h2 = [
        "STT", "Mức ưu tiên", "Mục QLVB", "Vai trò", "Hạn xử lý", "Lĩnh vực con",
        "Cụm Dự án / Nhiệm vụ", "Mã dự án (E:\\DU AN)", "Số ký hiệu", "Ngày VB",
        "Đơn vị ban hành", "Trích yếu", "Trạng thái xử lý", "Cán bộ / Đơn vị phối hợp",
        "Ghi chú", "Đã đọc QLVB", "Số file",
    ]
    w2 = [6, 22, 22, 9, 13, 28, 34, 24, 22, 12, 26, 62, 18, 24, 30, 14, 9]
    kept_sorted = sorted(
        kept_docs,
        key=lambda d: (
            d["muc_uu_tien"],
            0 if d["han_xu_ly"] else 1,
            tuple(-x for x in parse_vn_date(d["ngay_den"] or d["ngay_vb"])),
        ),
    )
    for idx, d in enumerate(kept_sorted, start=1):
        r = idx + 1
        vals = [
            idx, d["muc_uu_tien"], d["section"], d["vai_tro"], d["han_xu_ly"], d["linh_vuc_con"],
            d["cum_du_an"], d["ma_du_an_noi_bo"], d["so_ky_hieu"], d["ngay_vb"],
            d["don_vi"], d["trich_yeu"], d["trang_thai_xu_ly"], d["can_bo_phoi_hop"],
            d["ghi_chu"], "Đã đọc" if d["da_doc_qlvb"] else "Chưa", d["files"],
        ]
        row_fill = fill_red if d["muc_uu_tien"].startswith("1") else (fill_yellow if d["muc_uu_tien"].startswith("2") else (fill_blue if d["muc_uu_tien"].startswith("3") else None))
        for c_i, v in enumerate(vals, start=1):
            cell = ws2.cell(row=r, column=c_i, value=v)
            cell.font = bold_font if c_i in (2, 9) else body_font
            cell.alignment = Alignment(vertical="top", wrap_text=True, horizontal="center" if c_i in (1, 4, 5, 10, 16, 17) else "left")
            cell.border = border
            if row_fill and c_i <= 4:
                cell.fill = row_fill
    style_sheet(ws2, h2, w2, 1)

    # Sheet 3: Nhom_Theo_DuAn
    ws3 = wb.create_sheet("Nhom_Theo_DuAn")
    h3 = ["STT", "Cụm Dự án / Nhiệm vụ", "Số VB", "Số XLC", "Khẩn / Có hạn", "Mã dự án (E:\\DU AN)", "Ngày VB mới nhất", "Số ký hiệu tiêu biểu"]
    w3 = [6, 38, 10, 10, 15, 26, 16, 55]
    da_rows = conn.execute(
        "SELECT cum_du_an, so_vb, so_xlc, so_khan_co_han, ma_du_an_noi_bo, vb_moi_nhat FROM du_an_nhiem_vu ORDER BY so_xlc DESC, so_vb DESC"
    ).fetchall()
    for idx, (cum, so_vb, so_xlc, so_khan, ma, latest) in enumerate(da_rows, start=1):
        r = idx + 1
        samples = [d["so_ky_hieu"] for d in kept_sorted if d["cum_du_an"] == cum][:5]
        vals = [idx, cum, so_vb, so_xlc, so_khan, ma, latest, "; ".join(samples)]
        for c_i, v in enumerate(vals, start=1):
            cell = ws3.cell(row=r, column=c_i, value=v)
            cell.font = bold_font if c_i == 2 else body_font
            cell.alignment = Alignment(vertical="top", wrap_text=True, horizontal="center" if c_i in (1, 3, 4, 5, 7) else "left")
            cell.border = border
    style_sheet(ws3, h3, w3, 1)

    # Sheet 4: DryRun_DuyetKetThuc
    ws4 = wb.create_sheet("DryRun_DuyetKetThuc")
    ws4["A1"] = "HƯỚNG DẪN DUYỆT TRƯỚC PHA 2: Kiểm tra cột [Quyet_Dinh] (đặc biệt các dòng màu vàng CAN_DUYET_XLC ở đầu bảng). Đổi thành GIU_LAI hoặc KET_THUC nếu muốn thay đổi, lưu file rồi báo AI chạy Pha 2."
    ws4["A1"].font = Font(name="Calibri", size=10, bold=True, color="9C0006")
    ws4["A1"].fill = fill_yellow
    ws4.merge_cells("A1:N1")

    h4 = [
        "STT", "Quyet_Dinh", "Mục QLVB", "Vai trò", "Hạn xử lý", "Nhóm gốc",
        "Lĩnh vực con", "Số ký hiệu", "Ngày VB", "Đơn vị ban hành", "Trích yếu",
        "Đã đọc QLVB", "Đã kết thúc QLVB", "doc_key",
    ]
    w4 = [6, 18, 22, 9, 12, 26, 28, 22, 12, 26, 62, 13, 15, 32]
    order_map = {"CAN_DUYET_XLC": 0, "GIU_LAI": 1, "KET_THUC": 2}
    dry_sorted = sorted(
        docs,
        key=lambda d: (
            order_map.get(d["quyet_dinh"], 9),
            d["section"],
            tuple(-x for x in parse_vn_date(d["ngay_den"] or d["ngay_vb"])),
        ),
    )
    for idx, d in enumerate(dry_sorted, start=1):
        r = idx + 2
        vals = [
            idx, d["quyet_dinh"], d["section"], d["vai_tro"], d["han_xu_ly"], d["nhom_goc"],
            d["linh_vuc_con"], d["so_ky_hieu"], d["ngay_vb"], d["don_vi"], d["trich_yeu"],
            "Đã đọc" if d["da_doc_qlvb"] else "Chưa",
            "Đã kết thúc" if d["da_ket_thuc_qlvb"] else "Chưa",
            d["doc_key"],
        ]
        q_fill = fill_yellow if d["quyet_dinh"] == "CAN_DUYET_XLC" else (fill_green if d["quyet_dinh"] == "GIU_LAI" else fill_gray)
        for c_i, v in enumerate(vals, start=1):
            cell = ws4.cell(row=r, column=c_i, value=v)
            cell.font = bold_font if c_i == 2 else body_font
            cell.alignment = Alignment(vertical="top", wrap_text=True, horizontal="center" if c_i in (1, 2, 4, 5, 9, 12, 13) else "left")
            cell.border = border
            if c_i <= 3:
                cell.fill = q_fill
    style_sheet(ws4, h4, w4, 2)
    ws4.column_dimensions["N"].hidden = True

    # Sheet 5: LuuTru_ToanBo
    ws5 = wb.create_sheet("LuuTru_ToanBo")
    h5 = [
        "STT", "Mục QLVB", "Số đến", "Số ký hiệu", "Ngày VB", "Ngày đến", "Hạn xử lý",
        "Vai trò", "Loại VB", "Nhóm gốc", "Lĩnh vực con", "Cụm Dự án", "Quyet_Dinh",
        "Đơn vị ban hành", "Trích yếu", "Đã đọc QLVB", "Đã kết thúc QLVB",
    ]
    w5 = [6, 22, 10, 22, 12, 12, 12, 9, 14, 24, 26, 30, 16, 26, 60, 12, 14]
    for idx, d in enumerate(docs, start=1):
        r = idx + 1
        vals = [
            idx, d["section"], d["so_den"], d["so_ky_hieu"], d["ngay_vb"], d["ngay_den"], d["han_xu_ly"],
            d["vai_tro"], d["loai_vb"], d["nhom_goc"], d["linh_vuc_con"], d["cum_du_an"], d["quyet_dinh"],
            d["don_vi"], d["trich_yeu"],
            "Đã đọc" if d["da_doc_qlvb"] else "Chưa",
            "Đã kết thúc" if d["da_ket_thuc_qlvb"] else "Chưa",
        ]
        for c_i, v in enumerate(vals, start=1):
            cell = ws5.cell(row=r, column=c_i, value=v)
            cell.font = body_font
            cell.alignment = Alignment(vertical="top", wrap_text=True, horizontal="center" if c_i in (1, 3, 5, 6, 7, 8, 16, 17) else "left")
            cell.border = border
    style_sheet(ws5, h5, w5, 1)

    wb.save(XLSX_PATH)


def cmd_build() -> None:
    BASE_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    init_db(conn)
    inserted, skipped_mat = ingest_csv(conn)
    export_excel(conn)

    qd = Counter(r[0] for r in conn.execute("SELECT quyet_dinh FROM van_ban").fetchall())
    total = conn.execute("SELECT COUNT(*) FROM van_ban").fetchone()[0]
    print(f"BUILD_OK total={total} ingested={inserted} skipped_mat={skipped_mat}")
    print("Quyet_Dinh:", dict(qd))

    spot_ids = ["6048/UBND-KT", "202/CV-TTCUDVC", "28957/SNNMT-QLĐ", "38552/SNNMT-BTTĐC", "53/TTr-VP", "26/GM-TTCUDVC"]
    for skh in spot_ids:
        row = conn.execute("SELECT section, quyet_dinh, linh_vuc_con FROM van_ban WHERE so_ky_hieu=?", (skh,)).fetchone()
        print(f"SPOT {skh}: {row}")
    conn.close()


def cmd_mark_read_log(section: str, count: int, skipped_mat: int, note: str) -> None:
    conn = sqlite3.connect(DB_PATH)
    init_db(conn)
    now = datetime.datetime.now().isoformat(timespec="seconds")
    conn.execute("UPDATE van_ban SET da_doc_qlvb=1, updated_at=? WHERE section=?", (now, section))
    conn.execute(
        "INSERT INTO nhat_ky_thao_tac (thoi_gian, pha, muc, so_luong, bo_qua_mat, ghi_chu) VALUES (?, ?, ?, ?, ?, ?)",
        (now, "Pha 1 - Đánh dấu đã đọc", section, count, skipped_mat, note),
    )
    conn.commit()
    export_excel(conn)
    print(f"MARK_READ_LOG_OK section={section!r} count={count} skipped_mat={skipped_mat}")
    conn.close()


def cmd_import_dryrun() -> None:
    conn = sqlite3.connect(DB_PATH)
    init_db(conn)
    wb = openpyxl.load_workbook(XLSX_PATH)
    ws4 = wb["DryRun_DuyetKetThuc"]
    now = datetime.datetime.now().isoformat(timespec="seconds")
    updated = 0
    for r in range(3, ws4.max_row + 1):
        qd = (ws4.cell(row=r, column=2).value or "").strip()
        doc_key = (ws4.cell(row=r, column=14).value or "").strip()
        if doc_key and qd in ("GIU_LAI", "CAN_DUYET_XLC", "KET_THUC"):
            conn.execute("UPDATE van_ban SET quyet_dinh=?, updated_at=? WHERE doc_key=?", (qd, now, doc_key))
            updated += 1
    conn.commit()
    print(f"IMPORT_DRYRUN_OK updated={updated}")
    conn.close()


def main() -> None:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("build")
    p_log = sub.add_parser("mark-read-log")
    p_log.add_argument("--section", required=True)
    p_log.add_argument("--count", type=int, required=True)
    p_log.add_argument("--skipped-mat", type=int, default=0)
    p_log.add_argument("--note", default="")
    sub.add_parser("import-dryrun")

    args = parser.parse_args()
    if args.cmd == "build":
        cmd_build()
    elif args.cmd == "mark-read-log":
        cmd_mark_read_log(args.section, args.count, args.skipped_mat, args.note)
    elif args.cmd == "import-dryrun":
        cmd_import_dryrun()


if __name__ == "__main__":
    main()
