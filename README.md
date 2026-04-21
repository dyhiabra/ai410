# AI 410 — Agentic Workflows Labs

Labs for AI 410, focused on building and evaluating autonomous agents using modern AI SDKs.

## Tech Stack

- Python 3.12+
- [uv](https://github.com/astral-sh/uv) — environment and package management
- `anthropic`, `openai`, `google-generativeai`
- `langgraph`, `llama-index`

---

## Sprint 1 — Pomodoro Orchestrator

A terminal-based Pomodoro timer with a persistent task list, built as a TUI application.

### Features

- 25-minute work sessions with live countdown
- Short (5 min) and long (15 min) break management
- Long break offered automatically after every 4 Pomodoros
- Persistent task list with per-task Pomodoro counts (survives restarts)
- Atomic JSON storage with corruption recovery
- Cancel sessions mid-session without counting the Pomodoro
- Cross-platform (Windows, macOS, Linux)

### Project Structure

```
sprint1/
├── pomodoro_orchestrator/   # Application package
│   ├── app.py               # Main controller and event loop
│   ├── config.py            # Session durations and thresholds
│   ├── models.py            # Task and AppState dataclasses
│   ├── storage.py           # JSON persistence (atomic writes)
│   ├── timer.py             # Threaded countdown timer
│   └── ui.py                # Rich-based TUI rendering
├── tests/
│   ├── unit/                # Models, storage, and timer unit tests
│   └── integration/         # Full app-flow integration tests
├── specs/001-pomodoro-orchestrator/   # Design artifacts
│   ├── spec.md
│   ├── plan.md
│   ├── data-model.md
│   └── quickstart.md
└── pyproject.toml
```

### Setup

```bash
cd sprint1
uv sync
```

### Run

```bash
uv run pomodoro
```

### Test

```bash
uv run pytest
```

### Keyboard Shortcuts

| Key | Action |
|-----|--------|
| `↑` / `k` | Move selection up |
| `↓` / `j` | Move selection down |
| `a` | Add a new task |
| `d` | Delete selected task |
| `Enter` / `s` | Start Pomodoro session |
| `Esc` / `q` | Cancel timer / Quit |
| `s` | Short break (after session) |
| `l` | Long break (after 4 Pomodoros) |
| `n` | Skip break |

### Data Storage

Tasks are persisted to a platform-specific directory:

| OS | Path |
|----|------|
| Windows | `%APPDATA%\pomodoro-orchestrator\tasks.json` |
| macOS/Linux | `~/.local/share/pomodoro-orchestrator/tasks.json` |

Corrupted files are automatically backed up to `tasks.json.bak` and the app starts fresh.

---

## Development Conventions

- Use `uv` exclusively to run scripts and manage dependencies.
- All tests live in `/tests` and use `pytest`.
- Follow ethical AI and digital mindfulness principles in agent design.
