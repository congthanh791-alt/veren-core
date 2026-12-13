# DDC Construction Skills Plugin for Antigravity

Packages all **238 skills** from `E:\AI\02_active-engines\ddc-construction-skills` into a single, context-efficient Antigravity plugin (`ddc-construction`) with:

- Complete searchable catalog (`catalog.json` + `CATALOG.md`) covering all 6 DDC categories
- Zero-dependency bilingual (EN/VI) search CLI (`ddc_skills.py`)
- Isolated Python 3.12 virtual environment with `pandas`, `openpyxl`, `ifcopenshell`, and `pdfplumber`

## Usage

Invoke `/ddc-construction` or simply ask any construction/BIM/QTO/BOQ/CWICR/OpenConstructionERP question in Antigravity.

To refresh the index after pulling updates to the DDC repository:

```powershell
& "C:\Users\Thanh\.gemini\config\plugins\ddc-construction\.venv\Scripts\python.exe" "C:\Users\Thanh\.gemini\config\plugins\ddc-construction\skills\ddc-construction\scripts\ddc_skills.py" rebuild-index
```
