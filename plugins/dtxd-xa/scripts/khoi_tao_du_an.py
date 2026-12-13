# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Khởi tạo thư mục dự án đầu tư xây dựng chuẩn tại E:\\DU AN\\<ma>_<ten>\\.

Ví dụ:
    uv run khoi_tao_du_an.py --ma DT-2026-001 --ten "Duong giao thong thon 3" \
        --ten-day-du "Đường giao thông liên thôn 3, xã X" \
        --tmdt 40000000000 --nguon-von "Ngân sách cấp xã" \
        --nhom C --cap "Giao thông, cấp III" --chu-dau-tu "UBND xã X" \
        --giai-doan "02_Du an-BCKTKT"
"""
from __future__ import annotations

import argparse
import re
import sys
import unicodedata
from datetime import date
from pathlib import Path

DEFAULT_ROOT = Path(r"E:\DU AN")
FOLDERS = [
    "00_AI_Ra soat",
    "01_Chu truong",
    "02_Du an-BCKTKT",
    "03_Thiet ke-Du toan",
    "04_Lua chon nha thau",
    "05_Hop dong-Thi cong",
    "06_Nghiem thu-Thanh toan",
    "07_Quyet toan",
]


def safe_slug(s: str) -> str:
    s = unicodedata.normalize("NFD", s)
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    s = s.replace("đ", "d").replace("Đ", "D")
    s = re.sub(r"[^A-Za-z0-9 _-]+", "", s).strip()
    s = re.sub(r"\s+", " ", s)
    return s[:60]


def fmt_vnd(val: int) -> str:
    return f"{val:,}".replace(",", ".") + " đồng"


def main() -> int:
    ap = argparse.ArgumentParser(description="Khởi tạo thư mục dự án chuẩn dtxd-xa")
    ap.add_argument("--root", default=str(DEFAULT_ROOT), help="Thư mục gốc (mặc định E:\\DU AN)")
    ap.add_argument("--ma", required=True, help="Mã dự án (vd: DT-2026-001)")
    ap.add_argument("--ten", required=True, help="Tên ngắn cho thư mục (vd: Duong GT thon 3)")
    ap.add_argument("--ten-day-du", default="", help="Tên đầy đủ tiếng Việt có dấu")
    ap.add_argument("--tmdt", type=int, default=0, help="Tổng mức đầu tư (VNĐ, số nguyên)")
    ap.add_argument("--nguon-von", default="Ngân sách cấp xã")
    ap.add_argument("--nhom", default="C", help="Nhóm dự án (A/B/C)")
    ap.add_argument("--cap", default="", help="Loại và cấp công trình")
    ap.add_argument("--chu-dau-tu", default="UBND xã")
    ap.add_argument("--giai-doan", default="01_Chu truong")
    ap.add_argument("--ke-hoach-von", type=int, default=0, help="Kế hoạch vốn năm hiện tại (VNĐ)")
    ap.add_argument("--da-giai-ngan", type=int, default=0, help="Đã giải ngân lũy kế (VNĐ)")
    ap.add_argument("--dia-diem", default="")
    ap.add_argument("--thoi-gian-thuc-hien", default="")
    ap.add_argument("--ghi-chu", default="")
    ap.add_argument("--force", action="store_true", help="Ghi đè HO-SO-TOM-TAT.md nếu đã tồn tại")
    args = ap.parse_args()

    folder_name = f"{safe_slug(args.ma)}_{safe_slug(args.ten)}" if args.ten else safe_slug(args.ma)
    proj = Path(args.root) / folder_name
    proj.mkdir(parents=True, exist_ok=True)
    for sub in FOLDERS:
        (proj / sub).mkdir(exist_ok=True)

    summary = proj / "HO-SO-TOM-TAT.md"
    if summary.exists() and not args.force:
        print(f"Thư mục đã có sẵn HO-SO-TOM-TAT.md (dùng --force để ghi đè): {summary}")
        return 0

    ten_dd = args.ten_day_du or args.ten
    today = date.today().isoformat()
    content = f"""---
ma_du_an: "{args.ma}"
ten: "{ten_dd}"
tong_muc_dau_tu: {args.tmdt}
nguon_von: "{args.nguon_von}"
nhom_du_an: "{args.nhom}"
loai_cap_cong_trinh: "{args.cap}"
chu_dau_tu: "{args.chu_dau_tu}"
nguoi_quyet_dinh_dau_tu: "Chủ tịch UBND xã"
dia_diem: "{args.dia_diem}"
thoi_gian_thuc_hien: "{args.thoi_gian_thuc_hien}"
giai_doan_hien_tai: "{args.giai_doan}"
ke_hoach_von: {args.ke_hoach_von}
da_giai_ngan: {args.da_giai_ngan}
ngay_khoi_tao: "{today}"
---

# HỒ SƠ TÓM TẮT DỰ ÁN: {ten_dd}

- **Mã dự án:** `{args.ma}`
- **Tổng mức đầu tư:** {fmt_vnd(args.tmdt)}
- **Nguồn vốn:** {args.nguon_von}
- **Nhóm dự án:** Nhóm {args.nhom}
- **Loại, cấp công trình:** {args.cap or "(chưa cập nhật)"}
- **Chủ đầu tư:** {args.chu_dau_tu}
- **Địa điểm xây dựng:** {args.dia_diem or "(chưa cập nhật)"}
- **Thời gian thực hiện:** {args.thoi_gian_thuc_hien or "(chưa cập nhật)"}
- **Giai đoạn hiện tại:** `{args.giai_doan}`
- **Kế hoạch vốn / Đã giải ngân:** {fmt_vnd(args.ke_hoach_von)} / {fmt_vnd(args.da_giai_ngan)}
{f"- **Ghi chú:** {args.ghi_chu}" if args.ghi_chu else ""}

## Hướng dẫn lưu hồ sơ gốc (CHỈ ĐỌC đối với AI)

| Thư mục | Hồ sơ lưu vào đây |
|---|---|
| `01_Chu truong` | Báo cáo đề xuất chủ trương, báo cáo thẩm định nguồn vốn/chủ trương, nghị quyết/QĐ phê duyệt chủ trương |
| `02_Du an-BCKTKT` | BCNCKT / BCKTKT, báo cáo khảo sát, hồ sơ năng lực tư vấn, báo cáo thẩm tra, tờ trình & báo cáo thẩm định, QĐ phê duyệt dự án |
| `03_Thiet ke-Du toan` | Thiết kế triển khai sau TKCS, dự toán xây dựng công trình, báo cáo thẩm tra TK-DT, báo cáo thẩm định, QĐ phê duyệt |
| `04_Lua chon nha thau` | KHLCNT, QĐ duyệt KHLCNT, E-HSMT, báo cáo đánh giá E-HSDT, thẩm định, QĐ phê duyệt KQLCNT (lưu ý bảo mật trước khi công khai) |
| `05_Hop dong-Thi cong` | Hợp đồng & phụ lục, bảo lãnh thực hiện HĐ, bảo lãnh tạm ứng, giấy phép XD (nếu có), bảo hiểm, nhật ký thi công, hồ sơ giám sát |
| `06_Nghiem thu-Thanh toan` | Biên bản nghiệm thu (công việc, giai đoạn, hoàn thành), bảng xác định khối lượng, hồ sơ đề nghị thanh toán/tạm ứng, chứng từ giải ngân |
| `07_Quyet toan` | Báo cáo quyết toán vốn đầu tư dự án hoàn thành, báo cáo thẩm tra quyết toán, QĐ phê duyệt quyết toán, biên bản bàn giao, bảo hành |
| `00_AI_Ra soat` | **Do AI ghi:** phiếu rà soát của 5 agent, phiếu tổng hợp, bản xuất Word, bản text trích xuất |

## TÌNH TRẠNG RÀ SOÁT AI
<!-- Chỉ agent điều phối (dieu-phoi-dtxd) được cập nhật mục này -->

| Ngày | Giai đoạn | Các agent đã chạy | Không đạt (Đỏ/Vàng/Xanh) | Thiếu HS | Bất đồng | Phiếu tổng hợp |
|---|---|---|---|---:|---:|---|
| *(chưa rà soát)* | — | — | — | — | — | — |
"""
    summary.write_text(content, encoding="utf-8")
    print(f"Đã khởi tạo dự án tại: {proj}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
