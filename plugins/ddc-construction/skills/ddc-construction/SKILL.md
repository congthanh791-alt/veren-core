---
name: ddc-construction
description: >-
  Router and runner for all 238 Data-Driven Construction (DDC) AI skills at
  E:\AI\02_active-engines\ddc-construction-skills. Use whenever the user
  asks for construction automation, BIM/IFC/Revit/DWG/DGN quantity takeoff
  (QTO) or conversion, CWICR cost estimation, BOQ, 4D/5D scheduling, site
  progress reports, safety/QA/punch-list, construction contracts/tendering,
  n8n construction workflows, carbon/ESG/digital-twin construction AI, or
  OpenConstructionERP (including Vietnam VN cost bases).
---

# DDC Construction Skills (238 Skills)

This skill indexes and activates all **238 Data-Driven Construction (DDC) skills** stored in `E:\AI\02_active-engines\ddc-construction-skills` without crowding the agent's context budget.

## Categories

| Category | Skills | Focus |
|---|---|---|
| `1_DDC_Toolkit` | 85 | Production tools: CWICR cost DB, CAD/BIM converters (RVT/IFC/DWG/DGN → Excel), BIM QTO/clash, cost, schedule, KPI, safety, closeout |
| `2_DDC_Book` | 67 | Methodology from *Data-Driven Construction* (Parts I–V): data silos, classification, ETL, cost estimation, ML, strategy |
| `3_DDC_Insights` | 20 | Practical workflows: n8n daily/photo reports, Telegram/field automation, AI agents, open data |
| `4_DDC_Curated` | 20 | Document generation (PDF, Excel, DOCX, PPTX) & construction QA checks |
| `5_DDC_Innovative` | 34 | Advanced AI/ML: CV defect detection, IoT/sensors, digital twins, embodied carbon/ESG, EU AI Act, material passports, generative design |
| `6_OpenConstructionERP` | 12 | OpenConstructionERP platform: load cost bases (incl. Vietnam `VN`), BOQ & estimating, BIM takeoff, 4D/5D, MCP, tendering, field ops |

## How to Run Any DDC Skill

### Step 1: Locate the exact skill(s)

Run the bundled search helper (supports **English and Vietnamese** queries):

```powershell
& "C:\Users\Thanh\.gemini\config\plugins\ddc-construction\.venv\Scripts\python.exe" "C:\Users\Thanh\.gemini\config\plugins\ddc-construction\skills\ddc-construction\scripts\ddc_skills.py" search "<query>"
```

Useful commands:
- `categories` — list all 6 categories and counts
- `search "<query>" --category 1_DDC_Toolkit --limit 10` — filter by category
- `show <skill-name-or-id>` — inspect exact `SKILL.md` path (disambiguates the 7 duplicate skill names across categories)
- `rebuild-index` — re-scan `E:\AI\02_active-engines\ddc-construction-skills` after updating the repo

Or browse the full human-readable catalog at [references/CATALOG.md](./references/CATALOG.md).

### Step 2: Read the target `SKILL.md` before implementing

Once you identify the 1–3 best matching skills, **always read their full `SKILL.md`** from `E:\AI\02_active-engines\ddc-construction-skills\...` using `read_file` (and check sibling `instructions.md` if present). Treat the skill's code patterns, schemas, and validation steps as the blueprint and adapt them to the user's real files and standards.

### Step 3: Gather clean construction context (when underspecified)

Follow the repo's `OPTIMIZER_GUIDE.md` structure when requirements are missing:
1. **Objective** — target output (BOQ, QTO Excel, 4D schedule, daily report, dashboard, etc.)
2. **Project context** — building type, phase, standard/market (e.g., Vietnam `VN` / TCVN / CWICR / CSI)
3. **Inputs** — exact local `.ifc`, `.rvt`, `.dwg`, `.xlsx`, `.pdf`, or photo folders
4. **Outputs** — desired file format and grouping level

### Step 4: Execute Python scripts in the dedicated DDC environment

Use the pre-installed isolated Python 3.12 environment (includes `pandas`, `openpyxl`, `ifcopenshell`, `pdfplumber`):

```powershell
& "C:\Users\Thanh\.gemini\config\plugins\ddc-construction\.venv\Scripts\python.exe" <script.py>
```

Install any additional skill-specific packages into that same `.venv` using `uv pip install --python "C:\Users\Thanh\.gemini\config\plugins\ddc-construction\.venv\Scripts\python.exe" <package>` — never install into global Python.
