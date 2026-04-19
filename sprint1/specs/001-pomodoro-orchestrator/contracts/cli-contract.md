# CLI Contract: Pomodoro Task Orchestrator

**Phase**: 1 — Design  
**Branch**: `001-pomodoro-orchestrator`  
**Date**: 2026-04-18

---

## Invocation

```
python -m pomodoro_orchestrator [OPTIONS]
```

| Flag | Default | Description |
|------|---------|-------------|
| `--help` | — | Print usage and exit |
| `--version` | — | Print version string and exit |
| `--data-dir PATH` | Platform default | Override the directory used for the JSON task file |

Exit codes:
- `0` — clean exit (user quit)
- `1` — unrecoverable error (e.g., permission denied writing data file)

---

## Interactive Keyboard Contract

The app is a keyboard-driven TUI. All interaction is via single keypresses (no Enter required except when entering task names).

### Task List View (IDLE state)

| Key | Action |
|-----|--------|
| `↑` / `k` | Move selection up |
| `↓` / `j` | Move selection down |
| `a` | Add a new task (prompts for name inline) |
| `d` | Delete the selected task (confirmation prompt) |
| `Enter` / `s` | Start a Pomodoro work session on the selected task |
| `q` / `Ctrl+C` | Quit the application |

### Active Timer View (WORK / BREAK state)

| Key | Action |
|-----|--------|
| `q` / `Esc` / `Ctrl+C` | Cancel the active session (returns to IDLE; Pomodoro not counted) |

### Prompts

**Add task prompt**:
```
Task name: _
```
- User types a name and presses Enter.
- Empty input or whitespace-only: prompt is re-displayed with message "Name cannot be empty."
- `Esc` cancels without adding a task.

**Delete task confirmation**:
```
Delete "Write project spec"? [y/N]: _
```
- `y` or `Y`: deletes and saves.
- Any other key: cancels deletion.

---

## Display Contract

### Task List View

```
╔══════════════════════════════════════════╗
║   Pomodoro Orchestrator                  ║
╠══════════════════════════════════════════╣
║  #  Task                        🍅       ║
║  ─  ───────────────────────────  ──      ║
║ ▶ 1  Write project spec          3       ║
║   2  Review pull requests        1       ║
║   3  Fix login bug               0       ║
╠══════════════════════════════════════════╣
║  [a] Add  [d] Delete  [Enter] Start  [q] Quit  ║
╚══════════════════════════════════════════╝
```

### Active Timer View

```
╔══════════════════════════════════════════╗
║   WORK SESSION — Write project spec      ║
╠══════════════════════════════════════════╣
║                                          ║
║              24:37                       ║
║                                          ║
║   Daily Pomodoros: 3   Next: Long Break  ║
╠══════════════════════════════════════════╣
║              [q] Cancel                  ║
╚══════════════════════════════════════════╝
```

- The countdown (`MM:SS`) updates every second in-place without scrolling.
- When the session ends naturally, the display briefly shows "Session complete!" before transitioning.

### Break Offer View (shown after WORK completion)

```
╔══════════════════════════════════════════╗
║   Session complete! 🎉                   ║
╠══════════════════════════════════════════╣
║                                          ║
║   [s] Short break (5 min)                ║
║   [l] Long break  (15 min)   ← after 4  ║
║   [n] Skip break & start next Pomodoro   ║
║   [q] Quit                               ║
║                                          ║
╚══════════════════════════════════════════╝
```

- Long-break option (`[l]`) is only offered when `daily_pomodoro_count % 4 == 0`.
- All other times only `[s]`, `[n]`, `[q]` are shown.

---

## Data File Contract

| Platform | Default path |
|----------|-------------|
| Linux | `~/.local/share/pomodoro-orchestrator/tasks.json` |
| macOS | `~/Library/Application Support/pomodoro-orchestrator/tasks.json` |
| Windows | `%APPDATA%\pomodoro-orchestrator\tasks.json` |

The file is written atomically (write to `.tmp`, then rename) to prevent corruption on crash.
