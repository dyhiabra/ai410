# Implementation Plan: Pomodoro Task Orchestrator

**Branch**: `001-pomodoro-orchestrator` | **Date**: 2026-04-18 | **Spec**: [spec.md](spec.md)  
**Input**: Feature specification from `specs/001-pomodoro-orchestrator/spec.md`

## Summary

Build a terminal-based Pomodoro timer integrated with a persistent task list. The app renders a live, second-by-second countdown using `rich.live.Live`, manages tasks via a keyboard-driven TUI, and persists all task data and Pomodoro counts to a platform-appropriate JSON file. A background thread drives the timer; the main thread handles rendering and input.

## Technical Context

**Language/Version**: Python 3.12+  
**Primary Dependencies**: `rich` (TUI rendering + live countdown), `platformdirs` (XDG-compliant data paths), `readchar` (single-keypress input)  
**Storage**: Local JSON file (atomic write via tmp-rename pattern)  
**Testing**: `pytest` (unit + integration); `/tests` directory per CLAUDE.md  
**Target Platform**: Linux, macOS, Windows — cross-platform terminal  
**Project Type**: CLI / TUI desktop app  
**Performance Goals**: Countdown tick latency < 50ms drift per second; startup < 2 seconds  
**Constraints**: No network, no external services, offline-only; < 20MB memory footprint  
**Scale/Scope**: Single user, single machine, up to ~1000 tasks (well within JSON file limits)

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

The project constitution (`constitution.md`) is currently a placeholder template with no ratified principles. No constitutional gates are defined. All design decisions default to the CLAUDE.md guidelines:

| Guideline | Status |
|-----------|--------|
| Use `uv` exclusively for running scripts | ✓ Reflected in quickstart.md |
| Unit tests in `/tests`, using `pytest` | ✓ Reflected in project structure |
| Ethical AI / digital mindfulness | ✓ Pomodoro method promotes healthy work habits |
| Technical, concise, professional tone | ✓ Applied throughout |

**Result**: PASS — no violations.

## Project Structure

### Documentation (this feature)

```text
specs/001-pomodoro-orchestrator/
├── plan.md              # This file
├── research.md          # Phase 0 — library and pattern decisions
├── data-model.md        # Phase 1 — Task, Session, AppState entities
├── quickstart.md        # Phase 1 — setup and run instructions
├── contracts/
│   └── cli-contract.md  # Phase 1 — keyboard, display, data file contracts
└── tasks.md             # Phase 2 output (/speckit-tasks — NOT created here)
```

### Source Code (repository root)

```text
pomodoro_orchestrator/
├── __init__.py
├── __main__.py      # Entry point: arg parsing, launch app controller
├── config.py        # Constants: WORK_DURATION=1500, SHORT_BREAK=300, LONG_BREAK=900, LONG_BREAK_THRESHOLD=4
├── models.py        # Task, AppState dataclasses + JSON serialisation helpers
├── storage.py       # load_state(), save_state() with atomic write + corruption recovery
├── timer.py         # CountdownTimer (threading.Thread subclass, threading.Event for cancel)
├── ui.py            # Rich Live renderer: task list view, timer view, break-offer view
└── app.py           # App controller: event loop, wires timer ↔ ui ↔ storage

tests/
├── unit/
│   ├── test_models.py       # Task creation, Pomodoro increment, validation
│   ├── test_storage.py      # load/save round-trip, corruption recovery, atomic write
│   └── test_timer.py        # Tick countdown, cancellation event, completion callback
└── integration/
    └── test_app_flow.py     # Add task → start session → completion → persist cycle
```

**Structure Decision**: Single-project layout (Option 1). No frontend/backend split required for a terminal app. All code under `pomodoro_orchestrator/` package; tests under `tests/`.

## Phase 0: Research Summary

All unknowns resolved. See [research.md](research.md) for full rationale.

| Decision | Chosen | Key Reason |
|----------|--------|-----------|
| TUI rendering | `rich` + `Live` | Cross-platform, live refresh, minimal overhead |
| Timer engine | `threading.Thread` + `Event` | Simple cancellation, no async complexity |
| Persistence | JSON + `platformdirs` | Human-readable, XDG-compliant paths, stdlib parsing |
| Input handling | `readchar` | Single-keypress, cross-platform, no curses required |
| Session durations | Compile-time constants | Spec defers custom durations to future enhancement |
| Testing | `pytest`, stub renderer | Consistent with CLAUDE.md; decouples UI from logic tests |

## Phase 1: Design Summary

All design artifacts generated. See linked documents for details.

| Artifact | Location | Status |
|----------|----------|--------|
| Data model | [data-model.md](data-model.md) | Complete |
| CLI / keyboard contract | [contracts/cli-contract.md](contracts/cli-contract.md) | Complete |
| Quickstart guide | [quickstart.md](quickstart.md) | Complete |

### Key Design Decisions

1. **Atomic writes**: `save_state()` writes to `tasks.json.tmp` then renames to `tasks.json`, preventing partial writes on crash.
2. **Corruption recovery**: On bad JSON, the corrupt file is renamed to `tasks.json.bak` and a fresh state is initialised. User is warned but the app does not crash.
3. **Transient session**: `Session` is never persisted. An interrupted Pomodoro is simply discarded; only `Task.pomodoros_completed` (incremented on natural completion) is written to disk.
4. **Long-break threshold**: `daily_pomodoro_count` is tracked in `AppState` and resets when the app restarts (per standard Pomodoro Technique — long breaks are within a daily work session).
5. **`readchar` input during countdown**: While the timer thread counts down, the main thread calls `readchar.readkey()` in a loop, exiting when it receives `q`/`Esc`/`Ctrl+C` or the timer's completion event is set.

## Constitution Check (Post-Design)

Re-evaluated after Phase 1. No new violations introduced. All complexity is justified by feature requirements.

## Next Step

Run `/speckit-tasks` to generate the dependency-ordered `tasks.md` implementation task list.
