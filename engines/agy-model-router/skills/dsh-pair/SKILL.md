---
name: dsh-pair
description: Coordinate parallel development between Antigravity (Architect & Reviewer) and DeepSeek Harness `dsh` (Parallel Worker in an isolated `git worktree`) using `.agents/HANDOFF.md`. Use when delegating implementation slices to `dsh`, setting up a parallel worktree, or reviewing/merging a `dsh/*` branch.
---

# Antigravity + DeepSeek Harness (`dsh`) Parallel Workflow

Use this workflow when running **Antigravity** (architecture, planning, browser/MCP work, final review) in parallel with **DeepSeek Harness (`dsh`)** (high-speed coding/prototyping via `fcc-dsh` or `DEEPSEEK_API_KEY`).

## 1. Before Delegating: Write `.agents/HANDOFF.md`
Create or update `.agents/HANDOFF.md` in the repository root with strict file ownership so Antigravity and `dsh` never edit the same file simultaneously:

```markdown
# Task Handoff for DeepSeek Harness (`dsh`)

- **Goal:** <1-2 sentences describing what to build/fix>
- **Branch / Worktree:** `dsh/<task-slug>`
- **Files You Own (may create/edit):**
  - `<path/or/glob>`
- **Do Not Touch (owned by Antigravity):**
  - `<path/or/glob>`
- **Acceptance Criteria:**
  1. <Concrete requirement>
  2. <Concrete requirement>
- **Verification Commands (run before finishing):**
  - `<test / build command>`
```

## 2. User Launches `dsh` in Isolated Worktree
Instruct the user to run in PowerShell from the repo root:
```powershell
dsh-wt <task-slug>
```
`dsh-wt` creates a sibling worktree `..\<repo>-dsh-<task-slug>` on branch `dsh/<task-slug>`, copies `.agents/HANDOFF.md` into it, and launches `fcc-dsh web` (or pass `-Direct` for `dsh web`). Inside `dsh`, the user simply tells it: *"Read `.agents/HANDOFF.md` and complete the task."*

## 3. Review, Verify & Merge Back
When `dsh` finishes:
1. Inspect changes from the main repo: `git diff HEAD...dsh/<task-slug>` and `git status`.
2. Verify no out-of-scope ("Do Not Touch") files were modified.
3. Merge or cherry-pick into the main branch, then run the full test/build suite in Antigravity before reporting completion.
4. Remind the user to clean up the worktree with:
   ```powershell
   dsh-wt-clean <task-slug>
   ```
