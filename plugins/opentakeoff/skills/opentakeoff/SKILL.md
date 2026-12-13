---
name: opentakeoff
description: >-
  Drive the local OpenTakeoff construction quantity takeoff engine (70 MCP tools
  and local Web Canvas at E:\AI\02_active-engines\opentakeoff). Use when measuring PDF floor
  plans or blueprints, reading finish schedules, calibrating drawing scale,
  tracing rooms/walls/counts, pricing estimates, or exporting marked-up PDFs,
  Excel/CSV reports, and DXF files.
---

# OpenTakeoff — Construction Plan Takeoff Engine

Local installation: `E:\AI\02_active-engines\opentakeoff`  
MCP Server: `opentakeoff` (`node E:\AI\02_active-engines\opentakeoff\mcp\dist\server.js`, 70 tools over stdio)  
Web Canvas: `cd E:\AI\02_active-engines\opentakeoff\web && npm run dev` → `http://localhost:5173`

## Mandatory Rules When Driving OpenTakeoff MCP

1. **Read the wiki resource first** (`takeoff://wiki`) before loading a plan if you need tool-stage or coordinate details.
2. **Scale is a hard gate**: Never guess or skip scale. Read the scale note (`read_sheet_text` / `sheet_context`), calibrate with `set_scale`, and verify against a known dimension before measuring.
3. **Trace rooms on innermost wall faces**: Use `measure_polygon` (One-Click Area is gated). Cross door openings along the wall centerline.
4. **Visually verify every ring**: Call `view_sheet` with overlay after measuring before moving on or exporting.
5. **Agent output stays a proposal**: Agent shapes land as dashed proposals until a human opens the exported takeoff in the Web Canvas (`http://localhost:5173`) and accepts/approves them.
6. **Never invent unit prices**: Only pass prices supplied by the user into `set_pricing`.

## Standard Takeoff Workflow

1. `load_plan` — load a local PDF plan set (e.g., `E:\AI\02_active-engines\opentakeoff\demo\sample-finish-plan.pdf`)
2. `sheet_info` / `read_sheet_text` / `find_schedule` — inspect sheets, scale notes, and finish schedules
3. `set_scale` — set the verified drawing scale on the target sheet
4. `measure_polygon` / `cut_out` / `measure_line` / `measure_surface` / `place_count` — perform measurements
5. `derive_base` / `derive_transitions` / `symbol_sweep` — derive perimeter base, door transitions, or repeated symbols
6. `view_sheet` — render and visually inspect the overlay
7. `set_pricing` + `estimate_summary` (optional, if user provides unit prices)
8. `export_marked_pdf` / `export_takeoff` / `export_report` / `export_dxf` / `export_estimate` / `export_proposal` — produce deliverables

## Launching the Browser Canvas Locally

```powershell
cd E:\AI\02_active-engines\opentakeoff\web
npm run dev
```

Open `http://localhost:5173` in a browser. Drag in any PDF/image/ZIP plan set, or import an `.opentakeoff` JSON exported by the MCP agent to inspect and approve proposals.
