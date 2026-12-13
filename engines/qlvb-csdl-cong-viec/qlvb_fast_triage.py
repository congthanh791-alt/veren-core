# -*- coding: utf-8 -*-
r"""
Công cụ trinh sát & kiểm tra nhanh QLVB (0đ cloud quota):
- `stats`: Thống kê nhanh văn bản mở trong `qlvb_congviec.db`.
- `inspect <so_ky_hieu>`: Tra DB + quét tệp gốc trên đĩa bằng `\\?\` stream reader,
  luôn chạy bộ lọc bảo mật `MẬT` trên 2 trang đầu trước khi hiển thị trích đoạn.
"""

from __future__ import annotations

import argparse
import io
import os
import re
import sqlite3
import sys
import unicodedata
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DB_PATH = Path(r"E:\AI\03_projects\qlvb-csdl-cong-viec\qlvb_congviec.db")
CONG_VAN_DEN_DIR = Path(r"G:\My Drive\0. Cong van\1. Cong Van den")

MAT_REGEX = re.compile(
    r"\bTỐI\s+MẬT\b|\bTUYỆT\s+MẬT\b|\bBÍ\s+MẬT\s+NHÀ\s+NƯỚC\b|(?<!\w)MẬT(?!\w)",
    re.IGNORECASE,
)


def lp(path: str | Path) -> str:
    ap = os.path.abspath(str(path))
    return ap if ap.startswith("\\\\?\\") else "\\\\?\\" + ap


def normalize_code(s: str) -> str:
    return re.sub(
        r"[^a-z0-9]+",
        "",
        unicodedata.normalize("NFKD", (s or "").lower()).encode("ascii", "ignore").decode("ascii"),
    )


def find_matching_files(so_ky_hieu: str, files_col: str = "") -> list[str]:
    if not CONG_VAN_DEN_DIR.exists():
        return []
    code_norm = normalize_code(so_ky_hieu)
    num_match = re.match(r"^([0-9]+)", so_ky_hieu or "")
    num_part = num_match.group(1) if num_match else ""
    parts = re.split(r"[/\-]+", so_ky_hieu or "")
    agency = normalize_code(parts[1]) if len(parts) >= 2 else ""
    file_tokens = [f.strip().lower() for f in re.split(r"[;\n,|]+", files_col or "") if len(f.strip()) > 4]

    matches: list[str] = []
    for root, _dirs, fns in os.walk(lp(CONG_VAN_DEN_DIR)):
        for fn in fns:
            ext = os.path.splitext(fn)[1].lower()
            if ext not in {".pdf", ".docx"}:
                continue
            full = os.path.join(root, fn)
            if full.startswith("\\\\?\\"):
                full = full[4:]
            nname = normalize_code(fn)
            fn_l = fn.lower()
            if any(tok in fn_l for tok in file_tokens):
                matches.append(full)
            elif code_norm and len(code_norm) >= 5 and code_norm in nname:
                matches.append(full)
            elif num_part and len(num_part) >= 3 and num_part in fn and agency and agency[:3] in nname:
                matches.append(full)
    return list(dict.fromkeys(matches))[:5]


def safe_read_excerpt(fp: str, max_chars: int = 1200) -> dict:
    ext = os.path.splitext(fp)[1].lower()
    out = {"path": fp, "mat_blocked": False, "reason": "", "excerpt": "", "error": ""}
    try:
        with open(lp(fp), "rb") as f:
            raw = f.read()
        if ext == ".pdf":
            import pymupdf as fitz

            doc = fitz.open(stream=raw, filetype="pdf")
            first = "\n".join(doc[i].get_text("text") for i in range(min(2, len(doc))))
            m = MAT_REGEX.search(first)
            if m:
                out["mat_blocked"] = True
                out["reason"] = f"MAT_BLOCKED: Phat hien tu khoa '{m.group(0)}' trong 2 trang dau"
                return out
            out["excerpt"] = re.sub(r"\s+", " ", first).strip()[:max_chars]
        elif ext == ".docx":
            import docx

            d = docx.Document(io.BytesIO(raw))
            txt = "\n".join(p.text for p in d.paragraphs if p.text.strip())
            m = MAT_REGEX.search(txt[:3000])
            if m:
                out["mat_blocked"] = True
                out["reason"] = f"MAT_BLOCKED: Phat hien tu khoa '{m.group(0)}' trong phan dau DOCX"
                return out
            out["excerpt"] = re.sub(r"\s+", " ", txt).strip()[:max_chars]
    except Exception as exc:
        out["error"] = str(exc)
    return out


def cmd_stats() -> None:
    conn = sqlite3.connect(DB_PATH)
    rows = conn.execute(
        "SELECT section, vai_tro, COUNT(*) FROM van_ban WHERE da_ket_thuc_qlvb=0 GROUP BY section, vai_tro ORDER BY COUNT(*) DESC"
    ).fetchall()
    print("=== VAN BAN MO TRONG qlvb_congviec.db ===")
    for sec, vt, cnt in rows:
        print(f"  - {sec} | {vt or '(none)'}: {cnt}")
    cums = conn.execute(
        "SELECT cum_du_an, COUNT(*) FROM van_ban WHERE section='Văn bản đến chờ xử lý' AND da_ket_thuc_qlvb=0 GROUP BY cum_du_an ORDER BY COUNT(*) DESC LIMIT 10"
    ).fetchall()
    print("=== TOP 10 CUM DU AN (CHO XU LY) ===")
    for cum, cnt in cums:
        print(f"  - {cum}: {cnt}")


def cmd_inspect(query: str) -> None:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        "SELECT * FROM van_ban WHERE so_ky_hieu LIKE ? ORDER BY ngay_den DESC LIMIT 5",
        (f"%{query}%",),
    ).fetchall()
    if not rows:
        print(f"Khong tim thay '{query}' trong qlvb_congviec.db")
        return
    for r in rows:
        print("=" * 60)
        print(f"So ky hieu : {r['so_ky_hieu']} | Vai tro: {r['vai_tro']} | Uu tien: {r['muc_uu_tien']}")
        print(f"Ngay VB    : {r['ngay_vb']} | Han XL: {r['han_xu_ly']} | QLVB open: {r['da_ket_thuc_qlvb'] == 0}")
        print(f"Cum du an  : {r['cum_du_an']}")
        print(f"Trich yeu  : {r['trich_yeu']}")
        files = find_matching_files(r["so_ky_hieu"], r["files"] or "")
        if not files:
            print("Tep goc    : [KHONG TIM THAY TREN DIA]")
            continue
        for fp in files:
            res = safe_read_excerpt(fp)
            if res["mat_blocked"]:
                print(f"Tep goc    : {fp}")
                print(f"CANH BAO   : {res['reason']} (DA DUNG DOC)")
            elif res["error"]:
                print(f"Tep goc    : {fp} | ERROR: {res['error']}")
            else:
                print(f"Tep goc    : {fp}")
                print(f"Trich doan : {res['excerpt'][:500]}...")


def main() -> None:
    parser = argparse.ArgumentParser(description="QLVB Fast Triage CLI (0d cloud quota)")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("stats", help="Thong ke nhanh van ban mo")
    p_ins = sub.add_parser("inspect", help="Tra cuu DB + doc an toan tep goc")
    p_ins.add_argument("query", help="So ky hieu hoac mot phan so ky hieu")
    args = parser.parse_args()
    if args.cmd == "stats":
        cmd_stats()
    elif args.cmd == "inspect":
        cmd_inspect(args.query)


if __name__ == "__main__":
    main()
