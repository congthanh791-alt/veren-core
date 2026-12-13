---
name: autocad-mcp
description: Control live AutoCAD 2024 (Windows COM) or process DXF/DWG drawings headlessly (ezdxf) using the AutoCAD MCP Pro server (257 tools for drafting, layers, blocks, dimensions, P&ID, mechanical parts, architecture, takeoffs, and QA critique). Use when reading, drawing, modifying, inspecting, rendering, or extracting quantities from AutoCAD or DXF/DWG files.
---

# AutoCAD MCP Pro

Local MCP server (`autocad-mcp`) installed at `E:\AI\02_active-engines\autocad-mcp` (`[full]` extras: `pywin32`, `Pillow`, `matplotlib`, `openpyxl`, `ezdxf`, `fastmcp`).

## Tool Discovery Mode (`DISCOVERY_MODE=search`)

By default, `autocad-mcp` advertises 6 tools (`search_tools`, `describe_tool`, `call_tool`, plus pinned `cad_batch`, `drawing_info`, `entity_list`) to keep prompt token overhead low, while **all 257 tools remain callable**:
- Use `search_tools(query)` with AutoCAD command names (e.g., `"FILLET"`, `"QSELECT"`, `"LAYER"`, `"DIMENSION"`) or plain descriptions to find the right tool.
- Use `describe_tool(name)` for full parameter schema, and `call_tool(name, arguments)` (or direct tool call) to execute.

## Live AutoCAD 2024 (COM) vs. Headless (`ezdxf`)

- **`AUTOCAD_MCP_BACKEND=auto`:** Attaches to a running AutoCAD 2024 session (`CAD_PROGID=AutoCAD.Application`) when available, or uses `ezdxf` headlessly for `.dxf` files.
- **Live COM tips:**
  - Keep AutoCAD 2024 open with the target `.dwg` active for fastest attachment and to avoid `CAD_LAUNCH` startup delays.
  - New geometry goes to Model Space unless `layout_set_current` selects a paper layout.
  - Use `view_screenshot` to visually inspect the live AutoCAD window (DPI-aware capture).
  - Use `cad_batch` for multi-step edits (atomic rollback on error) and `entity_modify_where` for bulk property updates.
- **Headless DXF & QA:**
  - Use `drawing_open`, `drawing_info`, `entity_list`, `drawing_critique(focus=None, summary=True)`, and `view_render` for offline inspection and PNG/PDF rendering without opening AutoCAD.
  - Opening `.dwg` headlessly requires ODA File Converter or AutoCAD `accoreconsole.exe`; otherwise open `.dwg` directly in live AutoCAD 2024.
