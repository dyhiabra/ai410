# Data Model: Pomodoro Task Orchestrator

**Phase**: 1 — Design  
**Branch**: `001-pomodoro-orchestrator`  
**Date**: 2026-04-18

---

## Entities

### Task

Represents a named unit of work the user wants to track.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| `id` | `str` (UUID4) | Required, immutable, unique | Stable identifier across renames |
| `name` | `str` | Required, non-empty, max 200 chars | Display name shown in the task list |
| `pomodoros_completed` | `int` | Required, ≥ 0, default 0 | Total completed Pomodoro sessions |
| `created_at` | `str` (ISO 8601) | Required, immutable | Timestamp of task creation |

**State transitions**: Tasks have no active state machine. `pomodoros_completed` increments by 1 when a work session ends naturally (not interrupted).

**Validation rules**:
- `name` must not be blank (whitespace-only is rejected)
- `name` is trimmed of leading/trailing whitespace before storage
- `pomodoros_completed` is never decremented

---

### Session (transient, not persisted)

Represents the currently active timer interval. Held in memory only; not written to disk.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| `type` | `enum` | `WORK`, `SHORT_BREAK`, `LONG_BREAK` | Kind of session |
| `task_id` | `str` \| `None` | Present only when `type == WORK` | The task being worked on |
| `duration_seconds` | `int` | 1500 (work), 300 (short), 900 (long) | Total session length |
| `remaining_seconds` | `int` | Starts at `duration_seconds`, counts down | Updated each tick |
| `cancelled` | `bool` | Default `False` | Set to `True` when user interrupts |

**State transitions**:
```
IDLE → WORK (user starts session)
WORK → SHORT_BREAK (natural completion, < 4 Pomodoros)
WORK → LONG_BREAK (natural completion, at 4th Pomodoro)
WORK → IDLE (interrupted)
SHORT_BREAK / LONG_BREAK → WORK (user starts next Pomodoro)
SHORT_BREAK / LONG_BREAK → IDLE (user quits break early)
```

---

### AppState (persisted)

The full serialisable state written to the JSON file after every mutation.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| `version` | `int` | Required, default `1` | Schema version for future migrations |
| `tasks` | `list[Task]` | Required, ordered by creation | All user tasks |
| `daily_pomodoro_count` | `int` | ≥ 0 | Counts toward the long-break threshold within a session |

**Persistence schema (JSON)**:
```json
{
  "version": 1,
  "daily_pomodoro_count": 0,
  "tasks": [
    {
      "id": "550e8400-e29b-41d4-a716-446655440000",
      "name": "Write project spec",
      "pomodoros_completed": 3,
      "created_at": "2026-04-18T09:00:00Z"
    }
  ]
}
```

---

## Relationships

```
AppState
  └── tasks: list[Task]      (1 AppState owns N Tasks)

Session (transient)
  └── task_id → Task.id      (optional FK, present only for WORK sessions)
```

---

## Computed Values

| Value | Derived From | Rule |
|-------|-------------|------|
| Long-break eligibility | `daily_pomodoro_count % 4 == 0 and count > 0` | Offer long break every 4 completed Pomodoros |
| Display time | `Session.remaining_seconds` | Format as `MM:SS` |

---

## Error / Corruption Handling

- If the JSON file is missing: initialise a fresh `AppState` with empty task list; warn user.
- If the JSON file fails to parse or fails schema validation (`version` missing, `tasks` not a list): treat as missing (warn + start fresh); do not overwrite the corrupted file automatically — move it to `<filename>.bak`.
- If a task referenced by `task_id` in an in-memory session no longer exists (race condition / manual file edit): abort the session gracefully and return to IDLE.
