# -*- coding: utf-8 -*-
"""
Bộ máy tự động học & tra cứu CSDL công văn cục bộ (SQLite FTS5, 0 quota cloud).
Nguồn đọc duy nhất (chỉ đọc): G:\\My Drive\\0. Cong van\\
Kho tri thức đầu ra: E:\\AI\\03_projects\\qlvb-csdl-cong-viec\\cong_van_kb.db
"""

from __future__ import annotations

import argparse
import datetime
import io
import os
import re
import sqlite3
import sys
from pathlib import Path
from typing import Iterable

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

SOURCE_ROOT = Path(r"G:\My Drive\0. Cong van")
PROJECT_ROOT = Path(__file__).resolve().parent
DB_PATH = PROJECT_ROOT / "cong_van_kb.db"
DIGEST_DIR = PROJECT_ROOT / "nhat-ky-kb"

TARGETS: list[tuple[str, Path]] = [
    ("DEN", SOURCE_ROOT / "1. Cong Van den"),
    ("DI", SOURCE_ROOT / "2. Cong van di"),
    ("PHAP_LY", SOURCE_ROOT / "3. PHAP LY" / "_KB" / "van-ban"),
]

SUPPORTED_EXTS = {".pdf", ".docx", ".xlsx", ".xlsm", ".md", ".txt", ".csv"}
MAT_PATTERN = re.compile(r"\b(MẬT|TỐI MẬT|TUYỆT MẬT|BÍ MẬT NHÀ NƯỚC)\b", re.IGNORECASE)
DATE_PREFIX_RE = re.compile(r"^(\d{4}-\d{2}-\d{2})_(.+)$")
SO_HIEU_RE = re.compile(r"(\d+[/-][A-ZĐƯƠĂÂÊÔa-zđươơăâêô0-9&.-]+)")


def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(conn: sqlite3.Connection) -> None:
    conn.executescript(
        """
        PRAGMA journal_mode=WAL;
        CREATE TABLE IF NOT EXISTS documents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            rel_path TEXT UNIQUE NOT NULL,
            abs_path TEXT NOT NULL,
            nhom TEXT NOT NULL,
            filename TEXT NOT NULL,
            ext TEXT NOT NULL,
            size_bytes INTEGER NOT NULL,
            mtime INTEGER NOT NULL,
            ngay_vb TEXT DEFAULT '',
            loai_vb TEXT DEFAULT '',
            so_hieu TEXT DEFAULT '',
            co_quan TEXT DEFAULT '',
            trich_yeu TEXT DEFAULT '',
            status TEXT NOT NULL,
            is_scan INTEGER DEFAULT 0,
            char_count INTEGER DEFAULT 0,
            indexed_at TEXT NOT NULL
        );

        CREATE VIRTUAL TABLE IF NOT EXISTS documents_fts USING fts5(
            rel_path,
            nhom,
            so_hieu,
            co_quan,
            trich_yeu,
            content,
            tokenize='unicode61'
        );

        CREATE TABLE IF NOT EXISTS sync_runs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            run_at TEXT NOT NULL,
            scanned INTEGER NOT NULL,
            added INTEGER NOT NULL,
            updated INTEGER NOT NULL,
            skipped_unchanged INTEGER NOT NULL,
            skipped_mat INTEGER NOT NULL,
            scan_queue INTEGER NOT NULL,
            errors INTEGER NOT NULL,
            digest_path TEXT NOT NULL
        );
        """
    )
    conn.commit()


def parse_filename_metadata(rel_path: str, filename: str) -> tuple[str, str, str]:
    stem = Path(filename).stem
    ngay_vb = ""
    rest = stem
    m = DATE_PREFIX_RE.match(stem)
    if m:
        ngay_vb, rest = m.group(1), m.group(2)
    else:
        parent_name = Path(rel_path).parent.name
        pm = DATE_PREFIX_RE.match(parent_name)
        if pm:
            ngay_vb = pm.group(1)

    so_hieu = ""
    sm = SO_HIEU_RE.search(rest)
    if sm:
        so_hieu = sm.group(1)
    trich_yeu = rest.replace("_", " ").strip()
    return ngay_vb, so_hieu, trich_yeu


def win_long_path(fp: Path) -> str:
    s = os.path.abspath(str(fp))
    if os.name == "nt" and not s.startswith("\\\\?\\"):
        return "\\\\?\\" + s
    return s


def extract_text_safe(fp: Path, ext: str) -> tuple[str, str, int]:
    """Trả về (first_page_text, full_text, is_scan)."""
    safe_fp = win_long_path(fp)
    if ext == ".pdf":
        import fitz  # pymupdf

        with open(safe_fp, "rb") as f:
            doc = fitz.open(stream=f.read(), filetype="pdf")
        first_page = doc[0].get_text() if len(doc) > 0 else ""
        if MAT_PATTERN.search(first_page):
            return first_page, "", 0
        parts = []
        total_chars = 0
        for i, page in enumerate(doc):
            if i >= 60:
                parts.append(f"\n[...cắt tại trang 60/{len(doc)}...]")
                break
            txt = page.get_text().strip()
            total_chars += len(txt)
            if txt:
                parts.append(txt)
        is_scan = 1 if total_chars < 80 else 0
        return first_page, "\n".join(parts), is_scan

    if ext == ".docx":
        import docx

        with open(safe_fp, "rb") as f:
            d = docx.Document(io.BytesIO(f.read()))
        paras = [p.text.strip() for p in d.paragraphs if p.text.strip()]
        first_page = "\n".join(paras[:40])
        if MAT_PATTERN.search(first_page):
            return first_page, "", 0
        for tbl in d.tables[:20]:
            for row in tbl.rows[:100]:
                row_txt = " | ".join(c.text.strip().replace("\n", " ") for c in row.cells)
                if row_txt.strip(" |"):
                    paras.append(row_txt)
        full_text = "\n".join(paras)
        return first_page, full_text, 0

    if ext in (".xlsx", ".xlsm"):
        import openpyxl

        wb = openpyxl.load_workbook(safe_fp, data_only=True, read_only=True)
        lines: list[str] = []
        first_lines: list[str] = []
        for s_idx, sname in enumerate(wb.sheetnames[:10]):
            ws = wb[sname]
            lines.append(f"[Sheet: {sname}]")
            for r_idx, row in enumerate(ws.iter_rows(values_only=True)):
                if r_idx >= 150:
                    lines.append("[...cắt tại dòng 150...]")
                    break
                vals = [str(c).strip() if c is not None else "" for c in row[:20]]
                if any(vals):
                    line = " | ".join(vals)
                    lines.append(line)
                    if s_idx == 0 and len(first_lines) < 40:
                        first_lines.append(line)
        first_page = "\n".join(first_lines)
        if MAT_PATTERN.search(first_page):
            return first_page, "", 0
        return first_page, "\n".join(lines), 0

    if ext in (".md", ".txt", ".csv"):
        raw = Path(safe_fp).read_text(encoding="utf-8", errors="replace")
        first_page = "\n".join(raw.splitlines()[:40])
        if MAT_PATTERN.search(first_page):
            return first_page, "", 0
        return first_page, raw, 0

    return "", "", 0


def iter_source_files() -> Iterable[tuple[str, Path]]:
    for nhom, folder in TARGETS:
        if not folder.exists():
            continue
        for dp, _, fns in os.walk(folder):
            for fn in sorted(fns):
                if fn.startswith("~$") or fn.lower() == "desktop.ini":
                    continue
                fp = Path(dp) / fn
                if fp.suffix.lower() in SUPPORTED_EXTS:
                    yield nhom, fp


def upsert_fts(conn: sqlite3.Connection, rel_path: str, nhom: str, so_hieu: str, co_quan: str, trich_yeu: str, content: str) -> None:
    conn.execute("DELETE FROM documents_fts WHERE rel_path = ?", (rel_path,))
    conn.execute(
        "INSERT INTO documents_fts (rel_path, nhom, so_hieu, co_quan, trich_yeu, content) VALUES (?, ?, ?, ?, ?, ?)",
        (rel_path, nhom, so_hieu, co_quan, trich_yeu, content),
    )


def cmd_sync(force: bool = False) -> None:
    if not SOURCE_ROOT.exists():
        raise SystemExit(f"SOURCE_NOT_FOUND: {SOURCE_ROOT}")

    DIGEST_DIR.mkdir(parents=True, exist_ok=True)
    conn = get_conn()
    init_db(conn)

    existing = {
        row["rel_path"]: (row["size_bytes"], row["mtime"], row["status"])
        for row in conn.execute("SELECT rel_path, size_bytes, mtime, status FROM documents")
    }

    now_iso = datetime.datetime.now().isoformat(timespec="seconds")
    today = datetime.date.today().strftime("%Y-%m-%d")

    scanned = added = updated = skipped_unchanged = skipped_mat = scan_queue = errors = 0
    new_items: list[tuple[str, str, str, int, int]] = []
    mat_alerts: list[str] = []
    err_notes: list[str] = []

    for nhom, fp in iter_source_files():
        scanned += 1
        try:
            rel_path = str(fp.relative_to(SOURCE_ROOT))
            st = os.stat(win_long_path(fp))
            size_bytes = int(st.st_size)
            mtime = int(st.st_mtime)
        except OSError as exc:
            errors += 1
            err_notes.append(f"{fp}: {exc}")
            continue

        prev = existing.get(rel_path)
        if not force and prev and prev[0] == size_bytes and prev[1] == mtime:
            skipped_unchanged += 1
            continue

        ngay_vb, so_hieu, trich_yeu = parse_filename_metadata(rel_path, fp.name)
        if MAT_PATTERN.search(fp.name):
            skipped_mat += 1
            mat_alerts.append(f"{rel_path} (tên tệp)")
            conn.execute(
                """
                INSERT INTO documents (rel_path, abs_path, nhom, filename, ext, size_bytes, mtime, ngay_vb, so_hieu, trich_yeu, status, is_scan, char_count, indexed_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'SKIPPED_MAT', 0, 0, ?)
                ON CONFLICT(rel_path) DO UPDATE SET
                    size_bytes=excluded.size_bytes, mtime=excluded.mtime, status='SKIPPED_MAT', char_count=0, indexed_at=excluded.indexed_at
                """,
                (rel_path, str(fp), nhom, fp.name, fp.suffix.lower(), size_bytes, mtime, ngay_vb, so_hieu, trich_yeu, now_iso),
            )
            conn.execute("DELETE FROM documents_fts WHERE rel_path = ?", (rel_path,))
            continue

        try:
            first_page, full_text, is_scan = extract_text_safe(fp, fp.suffix.lower())
        except Exception as exc:
            errors += 1
            err_notes.append(f"{rel_path}: {exc}")
            conn.execute(
                """
                INSERT INTO documents (rel_path, abs_path, nhom, filename, ext, size_bytes, mtime, ngay_vb, so_hieu, trich_yeu, status, is_scan, char_count, indexed_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'ERROR', 0, 0, ?)
                ON CONFLICT(rel_path) DO UPDATE SET
                    size_bytes=excluded.size_bytes, mtime=excluded.mtime, status='ERROR', indexed_at=excluded.indexed_at
                """,
                (rel_path, str(fp), nhom, fp.name, fp.suffix.lower(), size_bytes, mtime, ngay_vb, so_hieu, trich_yeu, now_iso),
            )
            continue

        if MAT_PATTERN.search(first_page):
            skipped_mat += 1
            mat_alerts.append(f"{rel_path} (trang đầu)")
            conn.execute(
                """
                INSERT INTO documents (rel_path, abs_path, nhom, filename, ext, size_bytes, mtime, ngay_vb, so_hieu, trich_yeu, status, is_scan, char_count, indexed_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'SKIPPED_MAT', 0, 0, ?)
                ON CONFLICT(rel_path) DO UPDATE SET
                    size_bytes=excluded.size_bytes, mtime=excluded.mtime, status='SKIPPED_MAT', char_count=0, indexed_at=excluded.indexed_at
                """,
                (rel_path, str(fp), nhom, fp.name, fp.suffix.lower(), size_bytes, mtime, ngay_vb, so_hieu, trich_yeu, now_iso),
            )
            conn.execute("DELETE FROM documents_fts WHERE rel_path = ?", (rel_path,))
            continue

        if is_scan:
            scan_queue += 1
        status = "SCAN_PENDING" if is_scan else "INDEXED"
        char_count = len(full_text)

        conn.execute(
            """
            INSERT INTO documents (rel_path, abs_path, nhom, filename, ext, size_bytes, mtime, ngay_vb, so_hieu, trich_yeu, status, is_scan, char_count, indexed_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(rel_path) DO UPDATE SET
                abs_path=excluded.abs_path, nhom=excluded.nhom, size_bytes=excluded.size_bytes, mtime=excluded.mtime,
                ngay_vb=excluded.ngay_vb, so_hieu=excluded.so_hieu, trich_yeu=excluded.trich_yeu,
                status=excluded.status, is_scan=excluded.is_scan, char_count=excluded.char_count, indexed_at=excluded.indexed_at
            """,
            (rel_path, str(fp), nhom, fp.name, fp.suffix.lower(), size_bytes, mtime, ngay_vb, so_hieu, trich_yeu, status, is_scan, char_count, now_iso),
        )
        upsert_fts(conn, rel_path, nhom, so_hieu, "", trich_yeu, full_text)
        if prev:
            updated += 1
        else:
            added += 1
        new_items.append((nhom, rel_path, ngay_vb, char_count, is_scan))

        if (added + updated) % 100 == 0:
            conn.commit()

    digest_path = DIGEST_DIR / f"{today}_cap-nhat-cong-van.md"
    total_docs = conn.execute("SELECT COUNT(*) FROM documents").fetchone()[0]
    total_scans = conn.execute("SELECT COUNT(*) FROM documents WHERE is_scan=1").fetchone()[0]
    total_mat = conn.execute("SELECT COUNT(*) FROM documents WHERE status='SKIPPED_MAT'").fetchone()[0]

    lines = [
        f"# NHẬT KÝ TỰ ĐỘNG HỌC CSDL CÔNG VĂN — {today}",
        f"*Cập nhật lúc `{now_iso}` từ `{SOURCE_ROOT}` (chỉ đọc, 0 quota cloud).*",
        "",
        "## 1. Thống kê phiên đồng bộ",
        f"- Quét tổng cộng: **{scanned}** tệp (`+{added}` mới, `~{updated}` cập nhật, `{skipped_unchanged}` không đổi)",
        f"- Tổng tài liệu trong `cong_van_kb.db`: **{total_docs}** (trong đó **{total_scans}** PDF scan ít text cần OCR qua `local-rag`/`qwen2.5vl:7b`, **{total_mat}** tệp bị chặn do dấu `MẬT`, **{errors}** lỗi đọc)",
        "",
    ]
    if mat_alerts:
        lines.append("## 2. CẢNH BÁO BẢO MẬT (ĐÃ DỪNG ĐỌC)")
        for m_item in mat_alerts:
            lines.append(f"- `MẬT`: {m_item}")
        lines.append("")

    lines.append("## 3. Tài liệu mới / cập nhật trong đợt")
    if not new_items:
        lines.append("- Không có tài liệu mới hoặc thay đổi so với lần đồng bộ trước.")
    else:
        for nhom, rp, nvb, cc, sc in new_items[:50]:
            tag = " [SCAN]" if sc else ""
            lines.append(f"- `[{nhom}]` `{rp}` ({nvb or 'chưa rõ ngày'}, {cc} ký tự{tag})")
        if len(new_items) > 50:
            lines.append(f"- *...và {len(new_items) - 50} tài liệu khác.*")

    if err_notes:
        lines.append("\n## 4. Lỗi đọc tệp")
        for en in err_notes[:20]:
            lines.append(f"- {en}")

    digest_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    conn.execute(
        """
        INSERT INTO sync_runs (run_at, scanned, added, updated, skipped_unchanged, skipped_mat, scan_queue, errors, digest_path)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (now_iso, scanned, added, updated, skipped_unchanged, skipped_mat, scan_queue, errors, str(digest_path)),
    )
    conn.commit()
    conn.close()

    print(f"SYNC_OK scanned={scanned} added={added} updated={updated} unchanged={skipped_unchanged} mat={skipped_mat} scans={scan_queue} errors={errors}")
    print(f"DIGEST={digest_path}")


def cmd_search(query: str, nhom: str | None, limit: int) -> None:
    conn = get_conn()
    sql = """
        SELECT d.nhom, d.ngay_vb, d.so_hieu, d.rel_path, d.abs_path, d.is_scan,
               snippet(documents_fts, 5, '[', ']', '...', 24) AS snip
        FROM documents_fts
        JOIN documents d ON d.rel_path = documents_fts.rel_path
        WHERE documents_fts MATCH ?
    """
    params: list[object] = [query]
    if nhom:
        sql += " AND d.nhom = ?"
        params.append(nhom)
    sql += " ORDER BY bm25(documents_fts) LIMIT ?"
    params.append(limit)

    rows = conn.execute(sql, params).fetchall()
    conn.close()
    print(f"SEARCH_HITS={len(rows)} query={query!r}")
    for i, r in enumerate(rows, 1):
        scan_tag = " [SCAN]" if r["is_scan"] else ""
        print(f"{i}. [{r['nhom']}] ({r['ngay_vb'] or '-'}) {r['rel_path']}{scan_tag}")
        print(f"   Path: {r['abs_path']}")
        if r["snip"]:
            print(f"   Snippet: {r['snip'].replace(chr(10), ' ')}")


def cmd_recent(days: int, limit: int) -> None:
    conn = get_conn()
    cutoff = int((datetime.datetime.now() - datetime.timedelta(days=days)).timestamp())
    rows = conn.execute(
        """
        SELECT nhom, ngay_vb, rel_path, char_count, is_scan
        FROM documents
        WHERE mtime >= ? AND status != 'SKIPPED_MAT'
        ORDER BY mtime DESC
        LIMIT ?
        """,
        (cutoff, limit),
    ).fetchall()
    conn.close()
    print(f"RECENT_HITS={len(rows)} days={days}")
    for i, r in enumerate(rows, 1):
        tag = " [SCAN]" if r["is_scan"] else ""
        print(f"{i}. [{r['nhom']}] ({r['ngay_vb'] or '-'}) {r['rel_path']} ({r['char_count']} chars{tag})")


def cmd_stats() -> None:
    conn = get_conn()
    total = conn.execute("SELECT COUNT(*) FROM documents").fetchone()[0]
    by_nhom = conn.execute("SELECT nhom, COUNT(*), SUM(is_scan) FROM documents GROUP BY nhom").fetchall()
    mat = conn.execute("SELECT COUNT(*) FROM documents WHERE status='SKIPPED_MAT'").fetchone()[0]
    last_run = conn.execute("SELECT * FROM sync_runs ORDER BY id DESC LIMIT 1").fetchone()
    conn.close()
    print(f"TOTAL_DOCS={total} SKIPPED_MAT={mat}")
    for r in by_nhom:
        print(f"  - {r[0]}: {r[1]} docs (scans={r[2] or 0})")
    if last_run:
        print(f"LAST_SYNC: {last_run['run_at']} scanned={last_run['scanned']} added={last_run['added']} updated={last_run['updated']} unchanged={last_run['skipped_unchanged']} errors={last_run['errors']}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Incremental Knowledge Base for G:\\My Drive\\0. Cong van")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_sync = sub.add_parser("sync")
    p_sync.add_argument("--force", action="store_true")

    p_s = sub.add_parser("search")
    p_s.add_argument("query")
    p_s.add_argument("--nhom", choices=["DEN", "DI", "PHAP_LY"], default=None)
    p_s.add_argument("--limit", type=int, default=10)

    p_r = sub.add_parser("recent")
    p_r.add_argument("--days", type=int, default=14)
    p_r.add_argument("--limit", type=int, default=20)

    sub.add_parser("stats")

    args = parser.parse_args()
    if args.cmd == "sync":
        cmd_sync(force=args.force)
    elif args.cmd == "search":
        cmd_search(args.query, args.nhom, args.limit)
    elif args.cmd == "recent":
        cmd_recent(args.days, args.limit)
    elif args.cmd == "stats":
        cmd_stats()


if __name__ == "__main__":
    main()
