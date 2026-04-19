from __future__ import annotations

import sys
import threading
from pathlib import Path
from typing import Optional

import readchar
from rich.console import Console
from rich.live import Live

from . import config
from .models import AppState, Task
from .storage import load_state, save_state
from .timer import CountdownTimer
from . import ui

console = Console()

_KEYS_UP = (readchar.key.UP, "k")
_KEYS_DOWN = (readchar.key.DOWN, "j")
_KEYS_START = (readchar.key.ENTER, "s", "\r", "\n")
_KEYS_QUIT = ("q", readchar.key.CTRL_C)
_KEYS_CANCEL = ("q", readchar.key.ESC, readchar.key.CTRL_C, "\x1b", "\x03")


class App:
    def __init__(self, data_dir: str | Path) -> None:
        self.data_dir = Path(data_dir)
        self.state: AppState = load_state(self.data_dir)
        self.selected_idx: int = 0
        self._running = True

    # ------------------------------------------------------------------
    # Main loop
    # ------------------------------------------------------------------

    def run(self) -> None:
        try:
            while self._running:
                self._clamp_selection()
                with Live(
                    ui.render_task_list(self.state.tasks, self.selected_idx),
                    console=console,
                    refresh_per_second=4,
                    screen=False,
                ) as live:
                    self._task_list_loop(live)
        except (KeyboardInterrupt, EOFError):
            pass
        finally:
            console.print("\n[dim]Goodbye![/dim]")

    def _task_list_loop(self, live: Live) -> None:
        while True:
            live.update(ui.render_task_list(self.state.tasks, self.selected_idx))
            try:
                key = readchar.readkey()
            except Exception:
                self._running = False
                return

            if key in _KEYS_QUIT:
                self._running = False
                return
            elif key in _KEYS_UP:
                if self.state.tasks:
                    self.selected_idx = (self.selected_idx - 1) % len(self.state.tasks)
            elif key in _KEYS_DOWN:
                if self.state.tasks:
                    self.selected_idx = (self.selected_idx + 1) % len(self.state.tasks)
            elif key == "a":
                live.stop()
                self._add_task()
                return  # rebuild Live on re-entry
            elif key == "d":
                live.stop()
                self._delete_task()
                return
            elif key in _KEYS_START:
                if not self.state.tasks:
                    live.stop()
                    console.print("[yellow]No tasks yet. Press [a] to add one.[/yellow]")
                    return
                task = self.state.tasks[self.selected_idx]
                live.stop()
                self._start_work_session(task)
                return

    # ------------------------------------------------------------------
    # Task management (US2)
    # ------------------------------------------------------------------

    def _add_task(self) -> None:
        while True:
            try:
                console.print("[bold]Task name:[/bold] ", end="")
                name = input()
            except (EOFError, KeyboardInterrupt):
                return
            name = name.strip()
            if not name:
                console.print("[red]Name cannot be empty.[/red]")
                continue
            task = Task(name=name)
            self.state.tasks.append(task)
            save_state(self.state, self.data_dir)
            self.selected_idx = len(self.state.tasks) - 1
            return

    def _delete_task(self) -> None:
        if not self.state.tasks:
            return
        task = self.state.tasks[self.selected_idx]
        console.print(f'Delete "[bold]{task.name}[/bold]"? [y/N]: ', end="")
        try:
            key = readchar.readkey()
        except Exception:
            return
        console.print(key)
        if key.lower() == "y":
            self.state.tasks.pop(self.selected_idx)
            self._clamp_selection()
            save_state(self.state, self.data_dir)

    # ------------------------------------------------------------------
    # Work session (US1)
    # ------------------------------------------------------------------

    def _start_work_session(self, task: Task) -> None:
        done_event = threading.Event()
        remaining_box = [config.WORK_DURATION]

        timer = CountdownTimer(
            duration_seconds=config.WORK_DURATION,
            on_tick=lambda r: remaining_box.__setitem__(0, r),
            on_complete=done_event.set,
        )

        with Live(console=console, refresh_per_second=4, screen=False) as live:
            live.update(ui.render_timer_view("WORK SESSION", task.name, remaining_box[0]))
            timer.start()

            while not done_event.is_set() and not timer.cancel_event.is_set():
                live.update(ui.render_timer_view("WORK SESSION", task.name, remaining_box[0]))
                key = self._read_key_nonblocking(timeout=0.25)
                if key and key in _KEYS_CANCEL:
                    timer.cancel()
                    timer.join(timeout=2)
                    live.stop()
                    console.print("[yellow]Session cancelled.[/yellow]")
                    return

        timer.join(timeout=2)
        if not timer.cancel_event.is_set():
            self._complete_work_session(task)

    def _complete_work_session(self, task: Task) -> None:
        task.increment_pomodoro()
        self.state.daily_pomodoro_count += 1
        save_state(self.state, self.data_dir)
        self._notify()
        console.print(f"[bold green]Session complete! 🍅[/bold green]  {task.name} now has {task.pomodoros_completed} Pomodoro(s).")
        self._show_break_offer()

    # ------------------------------------------------------------------
    # Break sessions (US3)
    # ------------------------------------------------------------------

    def _show_break_offer(self) -> None:
        eligible = (
            self.state.daily_pomodoro_count > 0
            and self.state.daily_pomodoro_count % config.LONG_BREAK_THRESHOLD == 0
        )
        console.print(ui.render_break_offer(eligible))
        try:
            key = readchar.readkey()
        except Exception:
            return

        if key == "s":
            self._start_break_session(config.SHORT_BREAK, "Short Break")
        elif key == "l" and eligible:
            self._start_break_session(config.LONG_BREAK, "Long Break")
        elif key in _KEYS_QUIT:
            self._running = False
        # "n" or anything else → return to task list

    def _start_break_session(self, duration: int, label: str) -> None:
        done_event = threading.Event()
        remaining_box = [duration]
        timer = CountdownTimer(
            duration_seconds=duration,
            on_tick=lambda r: remaining_box.__setitem__(0, r),
            on_complete=done_event.set,
        )

        with Live(console=console, refresh_per_second=4, screen=False) as live:
            live.update(ui.render_timer_view(label, "", remaining_box[0]))
            timer.start()

            while not done_event.is_set() and not timer.cancel_event.is_set():
                live.update(ui.render_timer_view(label, "", remaining_box[0]))
                key = self._read_key_nonblocking(timeout=0.25)
                if key and key in _KEYS_CANCEL:
                    timer.cancel()
                    timer.join(timeout=2)
                    live.stop()
                    return

        timer.join(timeout=2)
        if not timer.cancel_event.is_set():
            self._notify()
            console.print("[bold green]Break over! 🔔[/bold green]")
            self._show_post_break_prompt()

    def _show_post_break_prompt(self) -> None:
        console.print(ui.render_post_break())
        try:
            key = readchar.readkey()
        except Exception:
            return
        if key in _KEYS_QUIT:
            self._running = False
        # Enter → return to task list naturally

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _clamp_selection(self) -> None:
        if not self.state.tasks:
            self.selected_idx = 0
        else:
            self.selected_idx = max(0, min(self.selected_idx, len(self.state.tasks) - 1))

    @staticmethod
    def _notify() -> None:
        try:
            print("\a", end="", flush=True)
        except Exception:
            pass

    @staticmethod
    def _read_key_nonblocking(timeout: float = 0.1) -> Optional[str]:
        import select
        import os
        if sys.platform == "win32":
            import msvcrt
            import time
            deadline = time.monotonic() + timeout
            while time.monotonic() < deadline:
                if msvcrt.kbhit():
                    ch = msvcrt.getwch()
                    if ch in ("\x00", "\xe0"):
                        ch2 = msvcrt.getwch()
                        mapping = {"H": readchar.key.UP, "P": readchar.key.DOWN}
                        return mapping.get(ch2, "")
                    return ch
                time.sleep(0.01)
            return None
        else:
            r, _, _ = select.select([sys.stdin], [], [], timeout)
            if r:
                return sys.stdin.read(1)
            return None
