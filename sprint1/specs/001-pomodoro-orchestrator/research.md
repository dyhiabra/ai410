# Research: Pomodoro Task Orchestrator

**Phase**: 0 — Outline & Research  
**Branch**: `001-pomodoro-orchestrator`  
**Date**: 2026-04-18

---

## Decision 1: Live Terminal Rendering Library

**Decision**: Use `rich` (specifically `rich.live.Live` + `rich.table.Table` / `rich.panel.Panel`)

**Rationale**: `rich` provides a `Live` context manager that redraws a section of the terminal at a configurable refresh rate without flickering. It handles ANSI codes on Windows (via its own compatibility layer), requires no native curses bindings, and is already a transitive dependency in many Python AI projects. It gives sufficient capability (colored output, live countdowns, styled task lists) without the full widget/event-loop overhead of `textual`.

**Alternatives considered**:
- `textual` — full reactive TUI framework; better for complex multi-panel apps, but significantly more setup and a heavier dependency for this scope.
- `curses` (stdlib) — cross-platform but complex API, poor Windows support without `windows-curses`, and more code to maintain.
- `urwid` — mature but older API, less active ecosystem.

---

## Decision 2: Timer Engine

**Decision**: Background thread using `threading.Thread` + `time.sleep(1)` loop, communicating state back to the main thread via a shared `threading.Event` for cancellation.

**Rationale**: The countdown needs to tick every second independently of user input. A background thread is the simplest model: tick → decrement → signal UI refresh. `asyncio` would work but requires the entire app to be async-first, which adds complexity without benefit for a single-user desktop tool. The `threading.Event` pattern gives clean cancellation (interrupt key sets the event, the timer thread wakes and exits).

**Alternatives considered**:
- `asyncio` with `asyncio.sleep(1)` — cleaner for fully async apps, but requires async-safe UI updates and async input handling, increasing complexity.
- `sched` module — designed for one-shot or periodic events but does not integrate as cleanly with a live terminal refresh loop.

---

## Decision 3: Persistence Format and Location

**Decision**: JSON file stored in the platform-appropriate user-data directory, resolved via the `platformdirs` library (`platformdirs.user_data_dir("pomodoro-orchestrator")`).

**Rationale**: JSON is human-readable, requires no migration tooling for schema changes at this scale, and is stdlib-parseable. `platformdirs` correctly maps to `~/.local/share/` (Linux), `~/Library/Application Support/` (macOS), and `%APPDATA%\` (Windows) without custom logic.

**Alternatives considered**:
- SQLite — appropriate if query patterns become complex; overkill for a list of <1000 tasks with integer counters.
- Plain text / CSV — less structured, harder to extend with new fields.
- Hardcoded `~/.pomodoro.json` — not XDG-compliant; pollutes home directory.

---

## Decision 4: Input Handling

**Decision**: Use `readchar` (or `pynput` as fallback) for single-keypress reading in the task-list menu, so users navigate without pressing Enter. During an active timer, only the interrupt key (`q` / `Ctrl+C`) is listened for.

**Rationale**: `readchar` provides a simple cross-platform `readchar.readkey()` that blocks until a key is pressed, without requiring a full event loop. It works on Windows and POSIX. This keeps input handling synchronous and easy to test.

**Alternatives considered**:
- `pynput` — more powerful (global hotkeys), heavier dependency.
- `input()` — requires Enter press; breaks the "live" feel.
- `curses.getch()` — would require switching the entire rendering to curses.

---

## Decision 5: Session Duration Configuration

**Decision**: Durations are compile-time constants (25 / 5 / 15 minutes) in a `config.py` module, readable but not user-configurable in v1.

**Rationale**: The spec explicitly uses standard Pomodoro defaults and notes custom durations as a future enhancement. Hard-coding as named constants keeps the implementation simple and still allows easy modification by a developer. No CLI flags or config file needed for v1.

---

## Decision 6: Testing Strategy

**Decision**: `pytest` with unit tests for models, storage, and timer logic; integration tests for the full add → session → persist cycle. The `rich.live.Live` rendering is not unit-tested (it requires a real terminal); instead, a thin UI layer is tested via a stub renderer.

**Rationale**: Consistent with CLAUDE.md (`pytest` in `/tests`). The timer logic and storage are pure functions/classes that can be tested without a terminal. A stub/mock renderer keeps UI tests fast and CI-friendly.
