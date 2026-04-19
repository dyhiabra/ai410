# Tasks: Pomodoro Task Orchestrator

**Input**: Design documents from `specs/001-pomodoro-orchestrator/`  
**Prerequisites**: plan.md ✓, spec.md ✓, research.md ✓, data-model.md ✓, contracts/cli-contract.md ✓, quickstart.md ✓

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no shared dependencies)
- **[Story]**: Which user story this task belongs to (US1, US2, US3)

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Initialize the Python package, directory layout, and dependency management.

- [x] T001 Initialize `pomodoro_orchestrator/` Python package: create `pomodoro_orchestrator/__init__.py` and `pyproject.toml` with `rich`, `platformdirs`, and `readchar` dependencies (managed via `uv`)
- [x] T002 [P] Create test directory structure: `tests/__init__.py`, `tests/unit/__init__.py`, `tests/integration/__init__.py`
- [x] T003 [P] Add `pytest` as a dev dependency in `pyproject.toml` and verify `uv run pytest tests/` resolves correctly

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core data layer that every user story depends on. No user story can begin until this phase is complete.

**⚠️ CRITICAL**: No user story work can begin until this phase is complete.

- [x] T004 Implement `pomodoro_orchestrator/config.py`: define `WORK_DURATION = 1500`, `SHORT_BREAK = 300`, `LONG_BREAK = 900`, `LONG_BREAK_THRESHOLD = 4` as named module-level constants
- [x] T005 Implement `pomodoro_orchestrator/models.py`: define `Task` dataclass (id: str UUID4, name: str, pomodoros_completed: int, created_at: str ISO8601) and `AppState` dataclass (version: int = 1, tasks: list[Task], daily_pomodoro_count: int = 0); include `to_dict()` / `from_dict()` JSON helpers and name-validation (reject blank/whitespace-only)
- [x] T006 [P] Implement `pomodoro_orchestrator/storage.py`: `load_state(data_dir) -> AppState` (handles missing file → fresh state with warning; corrupt JSON → rename to `.bak`, start fresh with warning); `save_state(state, data_dir)` using atomic write (write to `.tmp`, then `os.replace`)
- [x] T007 [P] Write `tests/unit/test_models.py`: Task creation with auto-ID and timestamp, name-validation rejection of blank input, `pomodoros_completed` increment, JSON round-trip for Task and AppState
- [x] T008 [P] Write `tests/unit/test_storage.py`: load/save round-trip with tmp directory, missing-file → fresh state, corrupt-file → `.bak` rename + fresh state, atomic write (`.tmp` renamed to final)
- [x] T009 Implement `pomodoro_orchestrator/__main__.py`: argparse with `--version`, `--help`, `--data-dir PATH`; resolve data directory via `platformdirs.user_data_dir("pomodoro-orchestrator")` (or override); call `app.run(data_dir)`

**Checkpoint**: `uv run pytest tests/unit/` passes; `uv run python -m pomodoro_orchestrator --help` prints usage.

---

## Phase 3: User Story 1 — Run a Pomodoro Session on a Task (Priority: P1) 🎯 MVP

**Goal**: User selects a task and runs a 25-minute Pomodoro session with a live, second-by-second countdown. On natural completion, the task's Pomodoro count increments and is saved. On interrupt, the Pomodoro is discarded.

**Independent Test**: Pre-populate `tasks.json` with one task (`pomodoros_completed: 0`). Launch the app, press Enter to start. Verify the countdown shows `24:59` after one second and ticks down. Let it run to zero (or use a 3-second test fixture). Verify `pomodoros_completed` is `1` in the saved file. Cancel a second session mid-way; verify count stays at `1`.

- [x] T010 Implement `pomodoro_orchestrator/timer.py`: `CountdownTimer` as `threading.Thread` subclass; constructor takes `duration_seconds`, `on_tick(remaining: int)` callback, `on_complete()` callback; exposes `cancel_event: threading.Event`; ticks every second, fires `on_tick`, stops when `cancel_event` is set or count reaches zero (fires `on_complete` only if not cancelled)
- [x] T011 [P] Write `tests/unit/test_timer.py`: countdown decrements each tick, `on_complete` fires on natural expiry, `on_complete` does NOT fire when cancelled, `cancel_event.set()` stops the thread
- [x] T012 [US1] Implement `app.py` skeleton: `class App` with `__init__(data_dir)` loading `AppState` via `storage.load_state`; `run()` method entering the main event loop (initially just a placeholder that exits cleanly)
- [x] T013 [US1] Implement timer view in `pomodoro_orchestrator/ui.py`: `render_timer_view(session_type: str, task_name: str, remaining_seconds: int) -> rich.panel.Panel` returning a styled panel with `MM:SS` countdown, session label, and `[q] Cancel` hint; add `format_time(seconds: int) -> str` utility
- [x] T014 [US1] Implement `App.start_work_session(task: Task)` in `app.py`: create `Session(type=WORK, task_id=task.id, duration_seconds=WORK_DURATION)`; start `CountdownTimer` with `on_tick` refreshing a `rich.live.Live` display using `render_timer_view`; in a parallel thread, poll `readchar.readkey()` for `q`/`\x1b`/`\x03` to set `cancel_event`; on natural completion call `_complete_work_session(task)`, on cancel return to idle
- [x] T015 [US1] Implement `App._complete_work_session(task: Task)` in `app.py`: increment `task.pomodoros_completed`, increment `AppState.daily_pomodoro_count`, call `storage.save_state`, display "Session complete! 🍅" notification via `rich.print`
- [x] T016 [US1] Implement minimal task-list view in `ui.py`: `render_task_list(tasks: list[Task], selected_idx: int) -> rich.panel.Panel` showing a table with task names and Pomodoro counts, the selected row highlighted; add `[Enter] Start  [q] Quit` hint (add/delete controls added in US2)
- [x] T017 [US1] Wire task-list navigation in `App.run()`: display task list via `rich.live.Live`; handle `↑`/`k` and `↓`/`j` to move selection, `Enter`/`s` to call `start_work_session` on selected task, `q`/`Ctrl+C` to exit; guard against empty task list (print warning, do not allow starting session)

**Checkpoint**: `uv run python -m pomodoro_orchestrator` with a pre-populated `tasks.json` shows the task list; pressing Enter starts a live countdown that ticks every second; Pomodoro count in the saved file increments on natural completion.

---

## Phase 4: User Story 2 — Manage a Persistent Task List (Priority: P2)

**Goal**: User can add and delete named tasks from within the TUI. All changes persist across app restarts.

**Independent Test**: Launch the app (empty task list). Press `a`, type "Write spec", press Enter — verify the task appears. Press `a` again, add "Review PR". Press `d` on "Write spec", confirm with `y` — verify it disappears. Quit. Re-launch — verify "Review PR" is present with its Pomodoro count unchanged.

- [x] T018 [US2] Implement add-task flow in `App.run()` in `app.py`: on `a` keypress, pause Live display, prompt inline "Task name: ", read line input, validate non-empty (re-prompt with "Name cannot be empty." on blank), create `Task` via `models.py` factory, append to `AppState.tasks`, call `storage.save_state`, resume display; `Esc` cancels without adding
- [x] T019 [US2] Implement delete-task flow in `App.run()` in `app.py`: on `d` keypress, show confirmation prompt `Delete "[name]"? [y/N]: ` via `rich.print`, read single keypress; `y`/`Y` removes task from `AppState.tasks` and calls `storage.save_state`; any other key cancels
- [x] T020 [US2] Update `ui.py` `render_task_list` panel footer to include full keyboard hint: `[a] Add  [d] Delete  [Enter] Start  [q] Quit`
- [x] T021 [US2] Write `tests/integration/test_app_flow.py`: using a tmp data directory, call `storage.save_state` with two tasks, call `storage.load_state` in a fresh call, assert both tasks and their `pomodoros_completed` counts match exactly (simulates app restart)

**Checkpoint**: `uv run python -m pomodoro_orchestrator` — add two tasks, delete one, quit, re-launch. Only the remaining task is shown with its correct Pomodoro count.

---

## Phase 5: User Story 3 — Take a Break (Priority: P3)

**Goal**: After a Pomodoro completes, the user is offered a short break (5 min) or a long break (15 min after every 4 Pomodoros). The break timer uses the same live countdown display. After the break, the user is prompted for the next action.

**Independent Test**: Manually set `daily_pomodoro_count: 4` in the saved JSON. Complete a work session. Verify the break-offer view shows both `[s] Short break` and `[l] Long break` options. Start the long break and verify a 15-minute countdown runs. With `daily_pomodoro_count: 1`, verify only `[s]` and `[n]` appear (no `[l]`).

- [x] T022 [US3] Implement break-offer view in `ui.py`: `render_break_offer(long_break_eligible: bool) -> rich.panel.Panel` showing "Session complete! 🎉" with `[s] Short break (5 min)`, optionally `[l] Long break (15 min)` (only when `long_break_eligible`), `[n] Skip break & start next Pomodoro`, `[q] Quit`
- [x] T023 [US3] Implement `App._show_break_offer()` in `app.py`: compute `long_break_eligible = (AppState.daily_pomodoro_count % LONG_BREAK_THRESHOLD == 0)`; display `render_break_offer` panel; read single keypress and route: `s` → `start_break_session(SHORT_BREAK)`, `l` (if eligible) → `start_break_session(LONG_BREAK)`, `n` → return to task list, `q`/`Ctrl+C` → exit
- [x] T024 [US3] Implement `App.start_break_session(duration: int)` in `app.py`: create `Session(type=SHORT_BREAK or LONG_BREAK, task_id=None, duration_seconds=duration)`; start `CountdownTimer` with `on_tick` refreshing `render_timer_view` (session_type="Break", task_name=""); on natural completion display "Break over! 🔔" and call `_show_post_break_prompt()`; on cancel return to task list
- [x] T025 [US3] Implement `App._show_post_break_prompt()` in `app.py`: display "Ready for your next Pomodoro? [Enter] Start  [q] Quit"; read keypress; `Enter` returns to task list so user can select and start, `q` exits
- [x] T026 [US3] Wire `_show_break_offer()` into `_complete_work_session()` in `app.py`: after saving state and printing notification, call `self._show_break_offer()` instead of returning directly to task list

**Checkpoint**: Complete a work session → break-offer panel appears → start short break → 5-minute countdown runs → "Break over!" shown → prompted to start next Pomodoro.

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Final hardening, edge cases, and end-to-end validation across all user stories.

- [x] T027 [P] Add terminal bell notification on session/break completion in `ui.py`: `print("\a", end="", flush=True)` wrapped in a try/except (silent on terminals that don't support it); emit immediately before the "Session complete!" or "Break over!" message
- [x] T028 [P] Harden empty-task-list guard in `App.run()` in `app.py`: if `AppState.tasks` is empty and user presses Enter, display "No tasks yet. Press [a] to add one." inline instead of starting a session (satisfies FR-011/FR-012 edge cases)
- [x] T029 Validate full quickstart.md walkthrough: run `uv add rich platformdirs readchar`, `uv run python -m pomodoro_orchestrator --data-dir /tmp/pomo-test`, add a task, start and cancel a session, verify data file at `/tmp/pomo-test/tasks.json` contains correct state
- [x] T030 [P] Run full test suite `uv run pytest tests/ -v` and confirm all unit and integration tests pass; fix any failures

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies — start immediately
- **Foundational (Phase 2)**: Depends on Phase 1 completion — **blocks all user stories**
- **User Story 1 (Phase 3)**: Depends on Phase 2 — no dependency on US2 or US3
- **User Story 2 (Phase 4)**: Depends on Phase 2 — no dependency on US1 (uses same models/storage)
- **User Story 3 (Phase 5)**: Depends on Phase 3 (reuses `start_work_session` and `CountdownTimer`)
- **Polish (Phase 6)**: Depends on all desired user stories being complete

### User Story Dependencies

- **US1 (P1)**: Independent after Phase 2. No dependency on US2 or US3.
- **US2 (P2)**: Independent after Phase 2. Shares models/storage with US1 but does not call US1 code.
- **US3 (P3)**: Depends on US1 (`_complete_work_session` triggers break offer; reuses `CountdownTimer`).

### Within Each Phase

- Models before services (T005 before T006)
- Services before app controller (T006 before T012–T017)
- Timer logic (T010) before UI (T013) before integration (T014)
- Tests (T007, T008, T011) can be written in parallel with implementation tasks that target different files

### Parallel Opportunities

- T002 and T003 in Phase 1 (different config files)
- T006, T007, T008 in Phase 2 (different files, no inter-dependency)
- T011, T013 in Phase 3 (timer tests and UI renderer are independent)
- T027, T028, T030 in Phase 6 (different files)

---

## Parallel Example: Phase 3 (User Story 1)

```bash
# After T010 (timer.py) is complete, these can run in parallel:
Task T011: "Write tests/unit/test_timer.py"
Task T013: "Implement render_timer_view in ui.py"

# After T012 (App skeleton) and T013 (timer view) are complete:
Task T014: "Implement App.start_work_session in app.py"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL — blocks all stories)
3. Complete Phase 3: User Story 1 (T010–T017)
4. **STOP and VALIDATE**: Pre-populate `tasks.json`, run app, start a session, verify countdown and Pomodoro count
5. Ship/demo the MVP

### Incremental Delivery

1. **Foundation** (Phase 1 + 2) → package installs, models, storage tested
2. **+ US1** (Phase 3) → live countdown, Pomodoro tracking (**MVP!**)
3. **+ US2** (Phase 4) → add/delete tasks, full persistence
4. **+ US3** (Phase 5) → break timer, long-break eligibility
5. **+ Polish** (Phase 6) → hardening, bell notification, full test suite

### Parallel Team Strategy

Once Phase 2 is complete:
- **Developer A**: User Story 1 (timer + session logic)
- **Developer B**: User Story 2 (task management UI + persistence integration test)
- Developer B's work does not conflict with A's — different methods in `app.py` and independent UI helpers

---

## Notes

- `[P]` tasks target different files and have no shared in-progress dependencies
- Each user story phase ends with a **Checkpoint** describing how to manually verify it independently
- US3 depends on US1 being complete (reuses `CountdownTimer` and `_complete_work_session`)
- `daily_pomodoro_count` resets on app restart — this matches standard Pomodoro Technique (long breaks are intra-session)
- All saves go through `storage.save_state` atomic write — never write the JSON file directly elsewhere
- `readchar` polling during the countdown runs on the main thread; `CountdownTimer` runs on a background thread — avoid shared mutable state except through the `threading.Event`
