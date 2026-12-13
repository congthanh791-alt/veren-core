#!/usr/bin/env python3
"""Search, inspect, and re-index the 238 DDC Construction Skills.

Zero third-party dependencies — runs on any Python 3.10+ interpreter.
"""

from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys
import unicodedata

DEFAULT_REPO_ROOT = pathlib.Path(
    r"E:\AI\02_active-engines\ddc-construction-skills"
)
SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
CATALOG_JSON = SCRIPT_DIR.parent / "references" / "catalog.json"
CATALOG_MD = SCRIPT_DIR.parent / "references" / "CATALOG.md"

# Vietnamese -> English construction domain keyword expansions
VI_ALIASES: dict[str, list[str]] = {
    "du toan": ["cost", "estimate", "estimation", "cwicr", "boq", "pricing"],
    "boc tach": ["qto", "quantity", "takeoff", "ifc", "bim"],
    "khoi luong": ["qto", "quantity", "takeoff", "boq"],
    "tien do": ["schedule", "4d", "critical", "path", "delay", "gantt"],
    "bao cao ngay": ["daily", "progress", "report"],
    "bao cao": ["report", "dashboard", "kpi"],
    "cong truong": ["field", "site", "photo", "daily"],
    "hinh anh": ["photo", "image", "vision", "defect"],
    "ban ve": ["cad", "dwg", "dgn", "rvt", "revit", "drawing"],
    "mo hinh": ["bim", "ifc", "revit", "rvt", "digital", "twin"],
    "xung dot": ["clash", "detection", "coordination"],
    "an toan": ["safety", "hazard", "incident", "ppe"],
    "chat luong": ["quality", "qa", "qc", "punch", "defect", "inspection"],
    "nghiem thu": ["punch", "closeout", "as-built", "warranty", "commissioning"],
    "hoan cong": ["as-built", "closeout", "handover"],
    "hop dong": ["contract", "claim", "change", "order", "legal"],
    "dau thau": ["bid", "tender", "tendering", "procurement", "rfq"],
    "nha thau": ["subcontractor", "vendor", "procurement", "payment"],
    "thanh toan": ["payment", "application", "cash", "flow", "invoice"],
    "dong tien": ["cash", "flow", "budget", "variance"],
    "ngan sach": ["budget", "variance", "cost", "5d"],
    "vat lieu": ["material", "delivery", "passport", "procurement", "inventory"],
    "nhan cong": ["labor", "crew", "productivity", "resource"],
    "thiet bi": ["equipment", "fleet", "iot", "sensor"],
    "rui ro": ["risk", "assessment", "prediction", "delay"],
    "phat thai": ["carbon", "co2", "esg", "embodied", "sustainability"],
    "tai lieu": ["document", "pdf", "docx", "xlsx", "pptx", "specification", "ocr"],
    "quy trinh": ["workflow", "n8n", "etl", "pipeline", "automation"],
    "du lieu": ["data", "etl", "silo", "pipeline", "database"],
    "viet nam": ["vietnam", "vn", "openconstructionerp", "cwicr"],
}


def _strip_accents(text: str) -> str:
    nfkd = unicodedata.normalize("NFKD", text)
    stripped = "".join(ch for ch in nfkd if not unicodedata.combining(ch))
    return stripped.replace("đ", "d").replace("Đ", "D")


def _parse_frontmatter(text: str) -> tuple[str, str]:
    m = re.match(r"^---\r?\n(.*?)\r?\n---", text, re.S)
    if not m:
        return "", ""
    fm = m.group(1)
    nm = re.search(r"^name:\s*(.+)$", fm, re.M)
    dm = re.search(r"^description:\s*(.+)$", fm, re.M)
    name = nm.group(1).strip().strip('"').strip("'") if nm else ""
    desc = dm.group(1).strip().strip('"').strip("'") if dm else ""
    return name, desc


def build_index(repo_root: pathlib.Path = DEFAULT_REPO_ROOT) -> list[dict]:
    entries: list[dict] = []
    for skill_md in sorted(repo_root.rglob("SKILL.md")):
        rel = skill_md.relative_to(repo_root)
        parts = rel.parts
        category = parts[0] if len(parts) > 1 else "root"
        subcategory = "/".join(parts[1:-2]) if len(parts) > 3 else (parts[1] if len(parts) == 3 else "")
        text = skill_md.read_text(encoding="utf-8", errors="replace")
        name, desc = _parse_frontmatter(text)
        if not name:
            name = skill_md.parent.name
        skill_id = rel.parent.as_posix()
        entries.append(
            {
                "id": skill_id,
                "name": name,
                "category": category,
                "subcategory": subcategory,
                "description": desc,
                "skill_md": str(skill_md),
                "has_instructions": (skill_md.parent / "instructions.md").exists(),
            }
        )

    CATALOG_JSON.parent.mkdir(parents=True, exist_ok=True)
    CATALOG_JSON.write_text(
        json.dumps(
            {"repo_root": str(repo_root), "count": len(entries), "skills": entries},
            indent=2,
            ensure_ascii=False,
        )
        + "\n",
        encoding="utf-8",
    )

    # Also build human-readable CATALOG.md
    lines = [
        "# DDC Construction Skills Catalog",
        "",
        f"Source repository: `{repo_root}`  ",
        f"Total indexed skills: **{len(entries)}**",
        "",
    ]
    by_cat: dict[str, list[dict]] = {}
    for e in entries:
        by_cat.setdefault(e["category"], []).append(e)

    for cat, items in by_cat.items():
        lines.append(f"## {cat} ({len(items)} skills)")
        lines.append("")
        lines.append("| Skill | Subcategory | Description | Relative Path |")
        lines.append("|---|---|---|---|")
        for item in items:
            desc_clean = item["description"].replace("|", "\\|").replace("\n", " ")
            if len(desc_clean) > 140:
                desc_clean = desc_clean[:137] + "..."
            lines.append(
                f"| `{item['name']}` | `{item['subcategory'] or '-'}` | {desc_clean} | `{item['id']}` |"
            )
        lines.append("")

    CATALOG_MD.write_text("\n".join(lines), encoding="utf-8")
    return entries


def load_catalog() -> dict:
    if not CATALOG_JSON.exists():
        build_index()
    return json.loads(CATALOG_JSON.read_text(encoding="utf-8"))


def expand_query_tokens(query: str) -> list[str]:
    norm = _strip_accents(query).lower()
    tokens = [t for t in re.split(r"[^a-z0-9_-]+", norm) if t]
    expanded = list(tokens)
    for phrase, aliases in VI_ALIASES.items():
        if phrase in norm:
            expanded.extend(aliases)
    return list(dict.fromkeys(expanded))


def search_skills(
    query: str, category: str | None = None, limit: int = 10
) -> list[tuple[int, dict]]:
    data = load_catalog()
    tokens = expand_query_tokens(query)
    scored: list[tuple[int, dict]] = []
    q_norm = _strip_accents(query).lower().strip()

    for skill in data["skills"]:
        if category and category.lower() not in skill["category"].lower():
            continue
        name_l = skill["name"].lower()
        id_l = skill["id"].lower()
        sub_l = skill["subcategory"].lower()
        desc_l = skill["description"].lower()

        score = 0
        if q_norm and q_norm == name_l:
            score += 100
        elif q_norm and q_norm in name_l:
            score += 40
        for tok in tokens:
            if tok in name_l:
                score += 12
            if tok in sub_l:
                score += 6
            if tok in id_l:
                score += 4
            if tok in desc_l:
                score += 5
        if score > 0:
            scored.append((score, skill))

    scored.sort(key=lambda pair: (-pair[0], pair[1]["id"]))
    return scored[:limit]


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(
        description="Search and inspect DDC Construction AI Skills."
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_build = sub.add_parser("rebuild-index", help="Rebuild catalog.json and CATALOG.md")
    p_build.add_argument("--repo", default=str(DEFAULT_REPO_ROOT))

    p_cats = sub.add_parser("categories", help="List categories and skill counts")

    p_search = sub.add_parser("search", help="Search skills by keyword (EN or VI)")
    p_search.add_argument("query", nargs="+")
    p_search.add_argument("--category", "-c", default=None)
    p_search.add_argument("--limit", "-n", type=int, default=10)

    p_show = sub.add_parser("show", help="Show exact file paths for a skill name or id")
    p_show.add_argument("target")

    args = parser.parse_args(argv)

    if args.cmd == "rebuild-index":
        entries = build_index(pathlib.Path(args.repo))
        print(f"Indexed {len(entries)} skills -> {CATALOG_JSON}")
        return 0

    if args.cmd == "categories":
        data = load_catalog()
        counts: dict[str, int] = {}
        for s in data["skills"]:
            counts[s["category"]] = counts.get(s["category"], 0) + 1
        print(f"Total skills: {data['count']} (repo: {data['repo_root']})")
        for cat, cnt in counts.items():
            print(f"  {cat}: {cnt}")
        return 0

    if args.cmd == "search":
        q = " ".join(args.query)
        results = search_skills(q, category=args.category, limit=args.limit)
        if not results:
            print(f"No skills matched '{q}'. Try broader keywords or run 'categories'.")
            return 1
        for score, s in results:
            print(f"[{score:3d}] {s['name']}  ({s['id']})")
            print(f"      {s['description']}")
            print(f"      SKILL.md: {s['skill_md']}")
        return 0

    if args.cmd == "show":
        data = load_catalog()
        target = args.target.lower().strip()
        matches = [
            s
            for s in data["skills"]
            if s["name"].lower() == target or s["id"].lower() == target
        ]
        if not matches:
            matches = [
                s
                for s in data["skills"]
                if target in s["id"].lower() or target in s["name"].lower()
            ]
        if not matches:
            print(f"Skill '{args.target}' not found.")
            return 1
        for s in matches:
            print(json.dumps(s, indent=2, ensure_ascii=False))
        return 0

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
