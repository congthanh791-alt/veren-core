# Model Tiering & Quota-Aware Routing Rule

Follow these model selection rules to optimize speed, quality, and quota usage:

## 1. Subagent Model Tiering (`invoke_subagent`)
Always match the `Model` parameter to task complexity instead of defaulting blindly to heavy models:
- **`flash_lite`**: Trivial, mechanical, or high-volume tasks (log scanning, simple summarization, formatting, boilerplate checks).
- **`flash`**: Codebase exploration, documentation lookup, browser automation, straightforward single-file edits, or quick verification.
- **`inherit`**: Standard multi-file implementation or tasks requiring the parent model's full capability.
- **`pro`**: Only for genuinely hard architecture design, subtle root-cause debugging, or high-stakes reviews when the parent model is lighter.

## 2. Swarm Model Selection (`/swarm`)
- When adding workers in an active swarm, choose models from a pool with available quota (check `SessionStart` quota notice or `agy usage`).
- If a worker hits quota/capacity limits, use `swarm(action="model", ...)` to move it to an available model instead of killing it.

## 3. Quota Awareness
- Never recommend switching to a model pool whose remaining quota is reported as `0%` (for example, if Claude/GPT weekly quota is `0%`, recommend `Orchestrator (Neon)` or `Gemini 4 Neon` / `Carbon` instead).

## 4. Parallel Work with DeepSeek Harness (`dsh`)
- Never edit the same files concurrently with `dsh`. When offloading a parallel task to `dsh`, write `.agents/HANDOFF.md` with explicit file ownership and instruct the user to launch `dsh-wt <task-slug>`.
- Before merging any `dsh/*` branch, inspect `git diff HEAD...dsh/<task-slug>` and re-run verification commands.
