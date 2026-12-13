"""Long-term memory & briefing CLI for the P-C-R-E executive workflow."""

import argparse
import datetime
import json
import os
import sqlite3
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sync_qlvb_db

DB_PATH = sync_qlvb_db.DB_PATH
RE_MAT_CASE = sync_qlvb_db.RE_MAT_CASE
RE_MAT_ICASE = sync_qlvb_db.RE_MAT_ICASE
XUAT_WORD_SCRIPT = Path(r"C:\Users\Thanh\.gemini\config\plugins\dtxd-xa\scripts\xuat_word.py")
NHAT_KY_DIR = Path(r"E:\AI\03_projects\qlvb-csdl-cong-viec\nhat-ky-pcre")

VALID_TIERS = ("10_LON_DUOI_700TY", "90_NHO_DUOI_100TY", "CHUA_PHAN_LOAI")
VALID_BOTTLENECK_TYPES = ("HE_THONG", "CUC_BO")
VALID_BOTTLENECK_STATUS = ("MO", "DANG_GO", "DA_GO")
VALID_MODES = ("DAU_NGAY", "TRUOC_KHI_KY", "CUOI_NGAY", "TOAN_TRINH")


def has_mat(text: str) -> bool:
    s = text or ""
    return bool(RE_MAT_CASE.search(s) or RE_MAT_ICASE.search(s))


def assert_no_mat(*texts: str) -> None:
    for t in texts:
        if has_mat(t):
            raise SystemExit("BLOCKED_MAT: Phat hien tu khoa MAT/TOI MAT/TUYET MAT. Dung ghi du lieu.")


def cmd_migrate() -> None:
    conn = sqlite3.connect(DB_PATH)
    existing_cols = {r[1] for r in conn.execute("PRAGMA table_info(du_an_nhiem_vu)").fetchall()}
    additions = [
        ("nhom_90_10", "TEXT DEFAULT 'CHUA_PHAN_LOAI'"),
        ("muc_dau_tu_ty", "REAL"),
        ("dau_moi_chiu_trach_nhiem", "TEXT DEFAULT ''"),
    ]
    added_cols = []
    for col, col_def in additions:
        if col not in existing_cols:
            conn.execute(f"ALTER TABLE du_an_nhiem_vu ADD COLUMN {col} {col_def}")
            added_cols.append(col)

    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS diem_nghen_he_thong (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ngay_phat_hien TEXT NOT NULL,
            cum_du_an TEXT DEFAULT '',
            loai_mau_thuan TEXT NOT NULL,
            mo_ta TEXT NOT NULL,
            goc_re_tam_ly_loi_ich TEXT DEFAULT '',
            dau_moi TEXT DEFAULT '',
            giai_phap_de_xuat TEXT DEFAULT '',
            trang_thai TEXT DEFAULT 'MO',
            ngay_cap_nhat TEXT NOT NULL
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS nhat_ky_xoay_oc (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ngay TEXT NOT NULL,
            che_do TEXT NOT NULL,
            diem_dot_pha TEXT NOT NULL,
            ket_qua_vat_ly TEXT DEFAULT '',
            cong_cu_can_bo_sua TEXT DEFAULT '',
            kien_nghi_the_che TEXT DEFAULT '',
            file_bao_cao TEXT DEFAULT '',
            created_at TEXT NOT NULL
        )
        """
    )
    conn.commit()
    NHAT_KY_DIR.mkdir(parents=True, exist_ok=True)
    conn.close()
    print(f"MIGRATE_OK added_cols={added_cols} nhat_ky_dir={NHAT_KY_DIR}")


def date_sort_key(d: str) -> tuple[int, int, int]:
    return sync_qlvb_db.parse_vn_date(d or "")


def fetch_briefing_data(top_n: int = 15) -> dict:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row

    counts = {}
    for row in conn.execute(
        "SELECT quyet_dinh, COUNT(*) AS cnt FROM van_ban GROUP BY quyet_dinh"
    ):
        counts[row["quyet_dinh"]] = row["cnt"]

    xlc_keep = conn.execute(
        "SELECT COUNT(*) FROM van_ban WHERE quyet_dinh='GIU_LAI' AND vai_tro='XLC'"
    ).fetchone()[0]
    khan_keep = conn.execute(
        "SELECT COUNT(*) FROM van_ban WHERE quyet_dinh='GIU_LAI' AND muc_uu_tien LIKE '1 -%'"
    ).fetchone()[0]

    proj_cols = {r[1] for r in conn.execute("PRAGMA table_info(du_an_nhiem_vu)").fetchall()}
    has_tier = "nhom_90_10" in proj_cols
    proj_sql = (
        "SELECT cum_du_an, so_vb, so_xlc, so_khan_co_han, ma_du_an_noi_bo, vb_moi_nhat, "
        + ("nhom_90_10, muc_dau_tu_ty, dau_moi_chiu_trach_nhiem " if has_tier else "'CHUA_PHAN_LOAI' AS nhom_90_10, NULL AS muc_dau_tu_ty, '' AS dau_moi_chiu_trach_nhiem ")
        + "FROM du_an_nhiem_vu"
    )
    projects = [dict(r) for r in conn.execute(proj_sql).fetchall()]
    projects.sort(
        key=lambda p: (
            0 if p["nhom_90_10"] == "10_LON_DUOI_700TY" else (1 if p["nhom_90_10"] == "90_NHO_DUOI_100TY" else 2),
            -(p["so_khan_co_han"] or 0),
            -(p["so_xlc"] or 0),
            -(p["so_vb"] or 0),
        )
    )

    urgent_rows = [
        dict(r)
        for r in conn.execute(
            """
            SELECT section, vai_tro, muc_uu_tien, so_ky_hieu, ngay_vb, han_xu_ly,
                   don_vi, cum_du_an, linh_vuc_con, trich_yeu
            FROM van_ban
            WHERE quyet_dinh = 'GIU_LAI'
              AND (muc_uu_tien LIKE '1 -%' OR (han_xu_ly IS NOT NULL AND TRIM(han_xu_ly) != ''))
            """
        ).fetchall()
        if not has_mat(f"{r['so_ky_hieu']} {r['trich_yeu']}")
    ]
    urgent_rows.sort(
        key=lambda r: (
            1 if (r["han_xu_ly"] or "").strip() else 0,
            date_sort_key(r["han_xu_ly"] or r["ngay_vb"]),
            date_sort_key(r["ngay_vb"]),
        ),
        reverse=True,
    )

    newest_xlc = [
        dict(r)
        for r in conn.execute(
            """
            SELECT so_ky_hieu, ngay_vb, han_xu_ly, don_vi, cum_du_an, muc_uu_tien, trich_yeu
            FROM van_ban
            WHERE quyet_dinh = 'GIU_LAI' AND vai_tro = 'XLC'
            """
        ).fetchall()
        if not has_mat(f"{r['so_ky_hieu']} {r['trich_yeu']}")
    ]
    newest_xlc.sort(key=lambda r: date_sort_key(r["ngay_vb"]), reverse=True)

    tables = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()}
    bottlenecks = []
    if "diem_nghen_he_thong" in tables:
        bottlenecks = [
            dict(r)
            for r in conn.execute(
                """
                SELECT id, ngay_phat_hien, cum_du_an, loai_mau_thuan, mo_ta, dau_moi, giai_phap_de_xuat, trang_thai
                FROM diem_nghen_he_thong
                WHERE trang_thai IN ('MO', 'DANG_GO')
                ORDER BY id DESC
                """
            ).fetchall()
        ]

    spirals = []
    if "nhat_ky_xoay_oc" in tables:
        spirals = [
            dict(r)
            for r in conn.execute(
                """
                SELECT id, ngay, che_do, diem_dot_pha, ket_qua_vat_ly, cong_cu_can_bo_sua, kien_nghi_the_che
                FROM nhat_ky_xoay_oc
                ORDER BY id DESC
                LIMIT 3
                """
            ).fetchall()
        ]

    conn.close()
    return {
        "generated_at": datetime.datetime.now().isoformat(timespec="seconds"),
        "kpi": {
            "giu_lai_total": counts.get("GIU_LAI", 0),
            "giu_lai_xlc": xlc_keep,
            "giu_lai_khan": khan_keep,
            "can_duyet_xlc": counts.get("CAN_DUYET_XLC", 0),
            "da_ket_thuc": counts.get("KET_THUC", 0),
            "diem_nghen_mo": len(bottlenecks),
        },
        "projects": projects,
        "urgent_and_due": urgent_rows[:top_n],
        "newest_xlc": newest_xlc[:top_n],
        "open_bottlenecks": bottlenecks,
        "recent_spirals": spirals,
    }


def format_briefing_md(data: dict) -> str:
    k = data["kpi"]
    lines = [
        f"# DỮ LIỆU SỐNG QLVB & TRÍ NHỚ P-C-R-E ({data['generated_at']})",
        "",
        "## 1. Chỉ số tổng hợp",
        f"- **Giữ lại chuyên môn (`GIU_LAI`):** {k['giu_lai_total']} VB (**{k['giu_lai_xlc']} XLC**, **{k['giu_lai_khan']} Khẩn/Có hạn**)",
        f"- **Chờ duyệt phân loại (`CAN_DUYET_XLC`):** {k['can_duyet_xlc']} VB",
        f"- **Đã kết thúc trên QLVB:** {k['da_ket_thuc']} VB",
        f"- **Điểm nghẽn đang mở:** {k['diem_nghen_mo']}",
        "",
        "## 2. 12 Cụm dự án / nhiệm vụ (Ưu tiên nhóm 10% -> Khẩn -> XLC)",
        "| Cụm dự án | Phân tầng 90/10 | Mức ĐT (tỷ) | Đầu mối | Tổng VB | XLC | Khẩn | Mới nhất |",
        "|---|---|---:|---|---:|---:|---:|---|",
    ]
    for p in data["projects"]:
        mdt = f"{p['muc_dau_tu_ty']:.1f}" if p["muc_dau_tu_ty"] is not None else "-"
        lines.append(
            f"| {p['cum_du_an']} | {p['nhom_90_10']} | {mdt} | {p['dau_moi_chiu_trach_nhiem'] or '-'} | "
            f"{p['so_vb']} | {p['so_xlc']} | {p['so_khan_co_han']} | {p['vb_moi_nhat']} |"
        )

    lines += [
        "",
        f"## 3. Việc Khẩn / Có hạn xử lý (Top {len(data['urgent_and_due'])})",
        "| Vai trò | Ngày VB | Hạn XL | Số ký hiệu | Đơn vị | Cụm dự án | Trích yếu |",
        "|---|---|---|---|---|---|---|",
    ]
    for r in data["urgent_and_due"]:
        ty = (r["trich_yeu"] or "").replace("|", "/")[:110]
        lines.append(
            f"| {r['vai_tro'] or 'Xem'} | {r['ngay_vb']} | {r['han_xu_ly'] or '-'} | "
            f"{r['so_ky_hieu']} | {r['don_vi']} | {r['cum_du_an']} | {ty} |"
        )

    lines += [
        "",
        f"## 4. Việc Xử lý chính mới nhất (Top {len(data['newest_xlc'])})",
        "| Ngày VB | Số ký hiệu | Cụm dự án | Đơn vị | Trích yếu |",
        "|---|---|---|---|---|",
    ]
    for r in data["newest_xlc"]:
        ty = (r["trich_yeu"] or "").replace("|", "/")[:110]
        lines.append(
            f"| {r['ngay_vb']} | {r['so_ky_hieu']} | {r['cum_du_an']} | {r['don_vi']} | {ty} |"
        )

    lines += ["", "## 5. Điểm nghẽn hệ thống đang mở"]
    if not data["open_bottlenecks"]:
        lines.append("- *(Chưa ghi nhận điểm nghẽn mở trong bảng `diem_nghen_he_thong`)*")
    else:
        for b in data["open_bottlenecks"]:
            lines.append(
                f"- **#{b['id']} [{b['loai_mau_thuan']} | {b['trang_thai']}] {b['cum_du_an']}**: "
                f"{b['mo_ta']} *(Đầu mối: {b['dau_moi'] or '-'})*"
            )

    lines += ["", "## 6. Bài học xoáy ốc gần nhất"]
    if not data["recent_spirals"]:
        lines.append("- *(Chưa có bản ghi trong `nhat_ky_xoay_oc`)*")
    else:
        for s in data["recent_spirals"]:
            lines.append(
                f"- **{s['ngay']} [{s['che_do']}]**: Đột phá: {s['diem_dot_pha']} | "
                f"Công cụ cần sửa: {s['cong_cu_can_bo_sua'] or '-'}"
            )
    return "\n".join(lines)


def cmd_set_tier(cum: str, tier: str, muc_dau_tu: float | None, dau_moi: str) -> None:
    assert_no_mat(cum, dau_moi)
    conn = sqlite3.connect(DB_PATH)
    cur = conn.execute(
        """
        UPDATE du_an_nhiem_vu
        SET nhom_90_10 = ?,
            muc_dau_tu_ty = COALESCE(?, muc_dau_tu_ty),
            dau_moi_chiu_trach_nhiem = CASE WHEN ? != '' THEN ? ELSE dau_moi_chiu_trach_nhiem END
        WHERE cum_du_an = ?
        """,
        (tier, muc_dau_tu, dau_moi, dau_moi, cum),
    )
    conn.commit()
    conn.close()
    if cur.rowcount == 0:
        raise SystemExit(f"NOT_FOUND cum_du_an='{cum}'")
    print(f"SET_TIER_OK cum='{cum}' tier={tier}")


def cmd_add_bottleneck(cum: str, loai: str, mo_ta: str, goc_re: str, dau_moi: str, giai_phap: str) -> None:
    assert_no_mat(cum, mo_ta, goc_re, dau_moi, giai_phap)
    today = datetime.date.today().strftime("%Y-%m-%d")
    conn = sqlite3.connect(DB_PATH)
    cur = conn.execute(
        """
        INSERT INTO diem_nghen_he_thong
        (ngay_phat_hien, cum_du_an, loai_mau_thuan, mo_ta, goc_re_tam_ly_loi_ich, dau_moi, giai_phap_de_xuat, trang_thai, ngay_cap_nhat)
        VALUES (?, ?, ?, ?, ?, ?, ?, 'MO', ?)
        """,
        (today, cum, loai, mo_ta, goc_re, dau_moi, giai_phap, today),
    )
    conn.commit()
    bid = cur.lastrowid
    conn.close()
    print(f"ADD_BOTTLENECK_OK id={bid}")


def cmd_update_bottleneck(bid: int, trang_thai: str, giai_phap: str) -> None:
    assert_no_mat(giai_phap)
    today = datetime.date.today().strftime("%Y-%m-%d")
    conn = sqlite3.connect(DB_PATH)
    cur = conn.execute(
        """
        UPDATE diem_nghen_he_thong
        SET trang_thai = ?,
            giai_phap_de_xuat = CASE WHEN ? != '' THEN ? ELSE giai_phap_de_xuat END,
            ngay_cap_nhat = ?
        WHERE id = ?
        """,
        (trang_thai, giai_phap, giai_phap, today, bid),
    )
    conn.commit()
    conn.close()
    if cur.rowcount == 0:
        raise SystemExit(f"NOT_FOUND id={bid}")
    print(f"UPDATE_BOTTLENECK_OK id={bid} trang_thai={trang_thai}")


def cmd_log_spiral(che_do: str, diem_dot_pha: str, ket_qua: str, cong_cu_sua: str, kien_nghi: str, file_bao_cao: str) -> None:
    assert_no_mat(diem_dot_pha, ket_qua, cong_cu_sua, kien_nghi, file_bao_cao)
    now = datetime.datetime.now().isoformat(timespec="seconds")
    today = datetime.date.today().strftime("%Y-%m-%d")
    conn = sqlite3.connect(DB_PATH)
    cur = conn.execute(
        """
        INSERT INTO nhat_ky_xoay_oc
        (ngay, che_do, diem_dot_pha, ket_qua_vat_ly, cong_cu_can_bo_sua, kien_nghi_the_che, file_bao_cao, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (today, che_do, diem_dot_pha, ket_qua, cong_cu_sua, kien_nghi, file_bao_cao, now),
    )
    conn.commit()
    sid = cur.lastrowid
    conn.close()
    print(f"LOG_SPIRAL_OK id={sid}")


def cmd_export_word(md_path: str) -> None:
    p = Path(md_path)
    if not p.exists():
        raise SystemExit(f"FILE_NOT_FOUND: {p}")
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    res = subprocess.run(
        ["uv", "run", str(XUAT_WORD_SCRIPT), str(p)],
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    if res.stdout:
        print(res.stdout.strip())
    if res.stderr:
        print(res.stderr.strip(), file=sys.stderr)
    if res.returncode != 0:
        raise SystemExit(res.returncode)


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="P-C-R-E Memory & Briefing CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("migrate")

    p_b = sub.add_parser("briefing")
    p_b.add_argument("--format", choices=["md", "json"], default="md")
    p_b.add_argument("--top", type=int, default=15)

    p_t = sub.add_parser("set-tier")
    p_t.add_argument("--cum", required=True)
    p_t.add_argument("--tier", required=True, choices=VALID_TIERS)
    p_t.add_argument("--muc-dau-tu", type=float, default=None)
    p_t.add_argument("--dau-moi", default="")

    p_ab = sub.add_parser("add-bottleneck")
    p_ab.add_argument("--cum", default="")
    p_ab.add_argument("--loai", required=True, choices=VALID_BOTTLENECK_TYPES)
    p_ab.add_argument("--mo-ta", required=True)
    p_ab.add_argument("--goc-re", default="")
    p_ab.add_argument("--dau-moi", default="")
    p_ab.add_argument("--giai-phap", default="")

    p_ub = sub.add_parser("update-bottleneck")
    p_ub.add_argument("--id", type=int, required=True)
    p_ub.add_argument("--trang-thai", required=True, choices=VALID_BOTTLENECK_STATUS)
    p_ub.add_argument("--giai-phap", default="")

    p_ls = sub.add_parser("log-spiral")
    p_ls.add_argument("--che-do", required=True, choices=VALID_MODES)
    p_ls.add_argument("--diem-dot-pha", required=True)
    p_ls.add_argument("--ket-qua", default="")
    p_ls.add_argument("--cong-cu-sua", default="")
    p_ls.add_argument("--kien-nghi", default="")
    p_ls.add_argument("--file", default="")

    p_ew = sub.add_parser("export-word")
    p_ew.add_argument("md_path")

    args = parser.parse_args()
    if args.cmd == "migrate":
        cmd_migrate()
    elif args.cmd == "briefing":
        data = fetch_briefing_data(args.top)
        print(json.dumps(data, ensure_ascii=False, indent=2) if args.format == "json" else format_briefing_md(data))
    elif args.cmd == "set-tier":
        cmd_set_tier(args.cum, args.tier, args.muc_dau_tu, args.dau_moi)
    elif args.cmd == "add-bottleneck":
        cmd_add_bottleneck(args.cum, args.loai, args.mo_ta, args.goc_re, args.dau_moi, args.giai_phap)
    elif args.cmd == "update-bottleneck":
        cmd_update_bottleneck(args.id, args.trang_thai, args.giai_phap)
    elif args.cmd == "log-spiral":
        cmd_log_spiral(args.che_do, args.diem_dot_pha, args.ket_qua, args.cong_cu_sua, args.kien_nghi, args.file)
    elif args.cmd == "export-word":
        cmd_export_word(args.md_path)


if __name__ == "__main__":
    main()
