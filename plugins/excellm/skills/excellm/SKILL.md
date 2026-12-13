---
name: excellm
description: Automate Microsoft Excel on Windows using the ExceLLM MCP server (dual-engine: Live Excel via Windows COM/pywin32 for open workbooks, VBA/macros, native charts/PivotTables, and screen capture; plus cross-platform .xlsx file mode via openpyxl). Use when reading, writing, formatting, searching, charting, running VBA macros, or inspecting open Excel workbooks and .xlsx files.
---

# ExceLLM (Excel MCP)

Local MCP server (`excellm`) installed at `E:\AI\02_active-engines\excellm` with dual-engine support:
- **Live COM Engine (Windows):** Controls workbooks currently open in Microsoft Excel (`pywin32`), including native charts, PivotTables, UI selection, `capture_sheet` screenshots, and `execute_vba` (`EXCELLM_ENABLE_VBA=true` is enabled in `mcp_config.json`).
- **File Engine (`openpyxl`):** Reads and edits `.xlsx` files directly on disk without requiring Excel to be open.

## Recommended Workflow

1. **Inspect first:** Call `inspect_workbook()` or `list_open_workbooks()` to see open workbooks and sheets, then `explore(scope, mode="quick")` to locate used ranges before reading large sheets.
2. **Read efficiently:** Use `read(...)` with `max_rows` or `batch=[...]` for multiple ranges, or `search(...)` to filter server-side.
3. **Edit & format:** Use `write(...)`, `copy_range(...)`, `find_replace(...)`, `sort_range(...)`, `format(...)`, `merge_cells(...)`, `create_table(...)`, `create_chart(...)`, and `create_pivot_table(...)`. Validate formulas with `validate_formula(...)` before applying complex formulas.
4. **Large datasets (>25–50 rows):** Use `create_transform_session(...)` and `process_chunk(...)` instead of one giant write.
5. **Visual verification (Live COM):** Use `capture_sheet(workbook_name, sheet_name, range_ref)` to visually verify layout and formatting in open Excel.
6. **VBA macros (Live COM):** Use `execute_vba(workbook_name, vba_code)` only when native tools cannot achieve the task (e.g., custom Excel macro logic). Ensure Excel's Trust Center allows programmatic access if interacting with VBA project objects.

## Live COM Prerequisite

For Live COM operations (working on unsaved/open workbooks, VBA, `get_current_selection`, `capture_sheet`), **Microsoft Excel must be open** with at least one workbook loaded. If passing a file path on disk, ExceLLM automatically uses the File Engine.
