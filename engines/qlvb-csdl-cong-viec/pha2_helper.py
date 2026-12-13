import argparse
import datetime
import json
import re
import sqlite3
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sync_qlvb_db

DB_PATH = sync_qlvb_db.DB_PATH
RE_MAT_CASE = sync_qlvb_db.RE_MAT_CASE
RE_MAT_ICASE = sync_qlvb_db.RE_MAT_ICASE


def nfc(s: str) -> str:
    return unicodedata.normalize("NFC", s or "").strip()


def cell_text(cell: dict) -> str:
    texts = []

    def walk(node: dict) -> None:
        name = node.get("name")
        if name:
            texts.append(nfc(name))
        for ch in node.get("children", []):
            walk(ch)

    walk(cell)
    return texts[0] if texts else ""


def row_has_mat(row: dict) -> bool:
    s = nfc(json.dumps(row, ensure_ascii=False))
    return bool(RE_MAT_CASE.search(s) or RE_MAT_ICASE.search(s))


def cmd_match_page(snapshot_path: str, checkboxes_path: str, section: str, out_keys: str) -> None:
    conn = sqlite3.connect(DB_PATH)
    rows_db = conn.execute(
        """
        SELECT doc_key, so_ky_hieu, ngay_vb
        FROM van_ban
        WHERE section = ? AND quyet_dinh = 'KET_THUC' AND da_ket_thuc_qlvb = 0
        """,
        (section,),
    ).fetchall()
    conn.close()

    target_map: dict[tuple[str, str], list[str]] = {}
    for doc_key, skh, nvb in rows_db:
        key = (nfc(skh), nfc(nvb))
        target_map.setdefault(key, []).append(doc_key)

    snap = json.loads(Path(snapshot_path).read_text(encoding="utf-8"))
    cbs_data = json.loads(Path(checkboxes_path).read_text(encoding="utf-8"))

    rows = snap["data"]["tree"]["children"]
    cbs = cbs_data["data"]["matches"]

    if len(rows) != len(cbs):
        print(f"ALIGNMENT_MISMATCH rows={len(rows)} cbs={len(cbs)}")
        sys.exit(2)

    matched_items = []
    mat_skipped = 0
    skh_idx = 3
    nvb_idx = 5 if section == "Văn bản đến chờ xử lý" else 4

    for i in range(1, len(rows)):
        row = rows[i]
        if row_has_mat(row):
            mat_skipped += 1
            continue
        cells = row.get("children", [])
        if len(cells) <= max(skh_idx, nvb_idx):
            continue
        skh = cell_text(cells[skh_idx])
        nvb = cell_text(cells[nvb_idx])
        key = (skh, nvb)
        if key in target_map and target_map[key]:
            doc_key = target_map[key].pop(0)
            matched_items.append({
                "row_idx": i,
                "ref_id": cbs[i]["ref_id"],
                "doc_key": doc_key,
                "so_ky_hieu": skh,
                "ngay_vb": nvb,
            })

    Path(out_keys).write_text(json.dumps(matched_items, ensure_ascii=False, indent=2), encoding="utf-8")
    commands = [{"command": "check", "args": {"ref_id": m["ref_id"], "timeout_ms": 15000}} for m in reversed(matched_items)]
    print(f"MATCHED={len(matched_items)} MAT_SKIPPED={mat_skipped} TOTAL_DATA_ROWS={len(rows) - 1} REMAINING_IN_DB={len(rows_db)}")
    print("BATCH_JSON=" + json.dumps(commands, ensure_ascii=False))


def cmd_mark_closed(keys_file: str, section: str, skipped_mat: int, note: str, no_export: bool) -> None:
    items = json.loads(Path(keys_file).read_text(encoding="utf-8"))
    doc_keys = [it["doc_key"] for it in items]
    if not doc_keys:
        print("MARK_CLOSED_OK count=0")
        return

    conn = sqlite3.connect(DB_PATH)
    sync_qlvb_db.init_db(conn)
    now = datetime.datetime.now().isoformat(timespec="seconds")
    for dk in doc_keys:
        conn.execute(
            "UPDATE van_ban SET da_ket_thuc_qlvb=1, trang_thai_xu_ly='Đã kết thúc', updated_at=? WHERE doc_key=?",
            (now, dk),
        )
    conn.execute(
        "INSERT INTO nhat_ky_thao_tac (thoi_gian, pha, muc, so_luong, bo_qua_mat, ghi_chu) VALUES (?, ?, ?, ?, ?, ?)",
        (now, "Pha 2 - Kết thúc hàng loạt", section, len(doc_keys), skipped_mat, note),
    )
    conn.commit()
    if not no_export:
        sync_qlvb_db.export_excel(conn)
    conn.close()
    print(f"MARK_CLOSED_OK section={section!r} count={len(doc_keys)} skipped_mat={skipped_mat}")


def main() -> None:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_m = sub.add_parser("match-page")
    p_m.add_argument("--snapshot", required=True)
    p_m.add_argument("--checkboxes", required=True)
    p_m.add_argument("--section", required=True)
    p_m.add_argument("--out-keys", required=True)

    p_c = sub.add_parser("mark-closed")
    p_c.add_argument("--keys-file", required=True)
    p_c.add_argument("--section", required=True)
    p_c.add_argument("--skipped-mat", type=int, default=0)
    p_c.add_argument("--note", default="")
    p_c.add_argument("--no-export", action="store_true")

    args = parser.parse_args()
    if args.cmd == "match-page":
        cmd_match_page(args.snapshot, args.checkboxes, args.section, args.out_keys)
    elif args.cmd == "mark-closed":
        cmd_mark_closed(args.keys_file, args.section, args.skipped_mat, args.note, args.no_export)


if __name__ == "__main__":
    main()
