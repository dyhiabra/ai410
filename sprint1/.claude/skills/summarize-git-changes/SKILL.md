---
name: summarize-git-changes
description: Analyze all changes in the current git repository and display a structured summary covering commits, file changes, and uncommitted work.
argument-hint: "Optional: branch or commit range to compare (e.g. main, HEAD~5, v1.0..HEAD)"
user-invocable: true
disable-model-invocation: false
---

## User Input

```text
$ARGUMENTS
```

If the user provided a branch name or commit range, use it as the comparison base.
Otherwise default to comparing the current branch against its upstream (`@{u}`) if one exists,
or against `main` / `master` (whichever is present), or show all commits on the current branch.

## Execution Steps

### 1. Detect repository and resolve scope

Run the following to confirm you are inside a git repo and get basic context:

```bash
git rev-parse --is-inside-work-tree 2>/dev/null
git branch --show-current
git remote -v 2>/dev/null | head -4
```

If `git rev-parse` fails, stop and report: "Not inside a git repository."

Resolve the comparison base in this priority order:
1. User-provided argument (branch name, tag, or range like `HEAD~5..HEAD`)
2. Upstream tracking branch: `git rev-parse --abbrev-ref @{u} 2>/dev/null`
3. `main` if it exists: `git rev-parse --verify main 2>/dev/null`
4. `master` if it exists: `git rev-parse --verify master 2>/dev/null`
5. Fall back to `HEAD~10` (last 10 commits) if none of the above resolve

### 2. Gather raw git data

Run all of the following commands and collect their output:

```bash
# Commit log since base (one line per commit)
git log <BASE>..HEAD --oneline --no-merges

# Commit log with author and date (for attribution)
git log <BASE>..HEAD --pretty=format:"%h %ad %an — %s" --date=short --no-merges

# Overall diff statistics (files changed, insertions, deletions)
git diff <BASE>..HEAD --stat

# List of changed files with change type (A=added, M=modified, D=deleted, R=renamed)
git diff <BASE>..HEAD --name-status

# Uncommitted changes (staged + unstaged)
git status --short

# Staged diff summary (if any staged changes)
git diff --cached --stat 2>/dev/null

# Unstaged diff summary (if any unstaged changes)
git diff --stat 2>/dev/null
```

Replace `<BASE>` with the resolved comparison base from Step 1.

### 3. Analyze and categorize the changes

From the raw data, extract and group:

**Commits**: Count total commits, list them grouped by author if there are multiple authors.

**Changed files**: Categorize every file path by:
- **Type of change**: Added / Modified / Deleted / Renamed
- **Area** (infer from path prefix, e.g. `src/`, `tests/`, `docs/`, `specs/`, config files at root)

**Net diff size**: Total lines added and removed across the range.

**Uncommitted work**: Separate staged vs. unstaged changes, if any.

### 4. Produce the summary report

Output the following structured Markdown report directly to the user (do not write any files):

---

## Git Change Summary

**Repository**: `<repo root directory name>`
**Branch**: `<current branch>`
**Comparing**: `<BASE>` → `HEAD`
**Date**: `<today's date>`

---

### Commits (`<N>` total)

| Hash | Date | Author | Message |
|------|------|--------|---------|
| `abc1234` | 2026-04-18 | Alice | Add Task model and storage layer |
| … | … | … | … |

> If there are more than 20 commits, show the 20 most recent and note how many were omitted.

---

### Files Changed (`<N>` files — `+<insertions>` / `-<deletions>` lines)

Group files by area (path prefix). Within each group list each file with its change type icon:
- ✅ Added
- ✏️ Modified
- ❌ Deleted
- 🔀 Renamed

Example layout:

```
pomodoro_orchestrator/   (5 files)
  ✅ __init__.py
  ✅ models.py
  ✏️ app.py

tests/unit/              (3 files)
  ✅ test_models.py
  ✏️ test_timer.py

specs/                   (2 files)
  ✏️ 001-pomodoro-orchestrator/plan.md
  ✅ 001-pomodoro-orchestrator/tasks.md
```

---

### What Changed (plain-language summary)

Write 3–8 bullet points that describe **what was done and why** at a human level — not a mechanical file list. Focus on:
- New features or modules introduced
- Existing behaviour that was modified
- Tests added or updated
- Configuration / infrastructure changes
- Documentation or spec updates

Example:
- Introduced `CountdownTimer` (threading-based) with clean cancellation via `threading.Event`
- Added atomic JSON persistence for the task list, with corruption recovery
- Wired full TUI event loop: task selection, session start, break offer, quit
- All 21 unit and integration tests pass

---

### Uncommitted Changes

If `git status --short` is empty: output "> Working tree is clean — no uncommitted changes."

Otherwise show:

**Staged** (will be included in the next commit):
```
M  pomodoro_orchestrator/app.py
```

**Unstaged** (not yet staged):
```
?? scratch.py
```

---

### Quick Stats

| Metric | Value |
|--------|-------|
| Commits in range | N |
| Files changed | N |
| Lines added | +N |
| Lines deleted | -N |
| Authors | N |
| Uncommitted files | N |

---

### 5. Offer next actions

After the report, offer these options based on what was found:

- If there are uncommitted changes: "Run `/speckit-git-commit` to commit outstanding changes."
- If on a feature branch with commits: "Ready to open a pull request? Run `gh pr create`."
- If no changes in range: "No commits found between `<BASE>` and HEAD. Try a wider range, e.g. `/summarize-git-changes HEAD~20`."
