---
name: model-advisor
description: Check live Antigravity quota (`agy usage`) and available models (`agy models`) to recommend the optimal model, Orchestrator mode, or CLI command for the user's current task. Use when the user asks which model to use, asks to check quota, or wants to optimize model usage.
---

# Model Advisor

When the user asks which model to use, asks to check quota, or wants to switch models for a task:

1. Run `agy usage` and (if needed) `agy models` via `run_command` to get live quota and model IDs.
2. Never recommend a model from a pool with `0%` remaining quota.
3. Map the user's task to the best available model:
   - **Multi-step plan + execute (default best all-rounder):** `Orchestrator (Neon)` (`gemini-pro-orchestrator-neon`) — automatically uses strong reasoning for planning and a faster model for execution.
   - **Fast / lightweight Q&A, quick edits, simple commands:** `Gemini 4 Carbon (Low)` or `(Medium)` (`gemini-4-carbon-low` / `gemini-4-carbon-medium`).
   - **Daily coding, refactoring, docs:** `Gemini 4 Neon (Medium)` (`gemini-4-neon-medium`), or `Claude Sonnet 5.5 (Medium)` when Claude quota > 15%.
   - **Hard architecture, deep debugging, complex audits:** `Gemini 4 Neon (High)` / `(XHigh)` (`gemini-4-neon-high`), or `Claude Opus 5.5 (Medium/High)` when Claude quota > 15%.
4. Provide both the UI choice (Settings / model picker) and the exact PowerShell shortcut (`agy-smart`, `agy-auto`, `agy-fast`, `agy-dev`, `agy-deep`).
