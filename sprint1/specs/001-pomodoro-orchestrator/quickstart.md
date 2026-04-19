# Quickstart: Pomodoro Task Orchestrator

**Phase**: 1 — Design  
**Branch**: `001-pomodoro-orchestrator`  
**Date**: 2026-04-18

---

## Prerequisites

- Python 3.12+
- `uv` (project package manager per CLAUDE.md)

---

## Setup

```bash
# From the sprint1 project root
uv add rich platformdirs readchar
```

The app requires no external services, databases, or environment variables.

---

## Running the App

```bash
uv run python -m pomodoro_orchestrator
```

To use a custom data directory (useful for testing):
```bash
uv run python -m pomodoro_orchestrator --data-dir /tmp/my-test-data
```

---

## First Run Walkthrough

1. Launch the app — the task list opens (empty on first run).
2. Press `a` to add your first task, type a name, press Enter.
3. Press Enter (or `s`) to start a 25-minute Pomodoro session.
4. Watch the live countdown in the terminal.
5. When the timer ends, choose a break or start the next Pomodoro.
6. Press `q` at any time to quit — your tasks and counts are saved automatically.

---

## Running Tests

```bash
uv run pytest tests/ -v
```

Unit tests cover: task creation/deletion, Pomodoro count increments, storage read/write, timer tick logic, and corrupt-file recovery. Integration tests cover the full work-session flow end-to-end.

---

## Project Layout

```text
pomodoro_orchestrator/
├── __init__.py
├── __main__.py      # Entry point: parse args, launch app
├── config.py        # Session durations, long-break threshold
├── models.py        # Task, AppState dataclasses
├── storage.py       # JSON persistence (load, save, atomic write)
├── timer.py         # Countdown thread, cancellation event
├── ui.py            # Rich Live renderer, key-input loop
└── app.py           # Application controller (wires all modules)

tests/
├── unit/
│   ├── test_models.py
│   ├── test_storage.py
│   └── test_timer.py
└── integration/
    └── test_app_flow.py
```

---

## Data File

Tasks are auto-saved to a platform-appropriate user-data directory (see `cli-contract.md`). To inspect or back up your data:

```bash
# Linux/macOS
cat ~/.local/share/pomodoro-orchestrator/tasks.json

# Windows (PowerShell)
Get-Content "$env:APPDATA\pomodoro-orchestrator\tasks.json"
```
