from __future__ import annotations

from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from .models import Task


def format_time(seconds: int) -> str:
    m, s = divmod(max(0, seconds), 60)
    return f"{m:02d}:{s:02d}"


def render_task_list(tasks: list[Task], selected_idx: int, full_controls: bool = True) -> Panel:
    table = Table(show_header=True, header_style="bold cyan", expand=True, box=None)
    table.add_column("#", style="dim", width=3)
    table.add_column("Task", ratio=1)
    table.add_column("🍅", justify="right", width=4)

    for i, task in enumerate(tasks):
        marker = "▶" if i == selected_idx else " "
        style = "bold white on blue" if i == selected_idx else ""
        table.add_row(
            f"{marker}{i + 1}",
            task.name,
            str(task.pomodoros_completed),
            style=style,
        )

    if not tasks:
        table.add_row("", "[dim]No tasks yet. Press [a] to add one.[/dim]", "")

    if full_controls:
        footer = "[bold][a][/bold] Add  [bold][d][/bold] Delete  [bold][Enter][/bold] Start  [bold][q][/bold] Quit"
    else:
        footer = "[bold][Enter][/bold] Start  [bold][q][/bold] Quit"

    return Panel(table, title="[bold cyan]Pomodoro Orchestrator[/bold cyan]", subtitle=footer)


def render_timer_view(session_type: str, task_name: str, remaining_seconds: int) -> Panel:
    time_str = format_time(remaining_seconds)
    content = Text(justify="center")
    content.append(f"\n{time_str}\n", style="bold green" if remaining_seconds > 60 else "bold red")
    if task_name:
        content.append(f"\n{task_name}\n", style="dim")

    return Panel(
        content,
        title=f"[bold yellow]{session_type}[/bold yellow]",
        subtitle="[bold][q][/bold] Cancel",
    )


def render_break_offer(long_break_eligible: bool) -> Panel:
    lines = ["[bold green]Session complete! 🎉[/bold green]\n"]
    lines.append("[bold][s][/bold] Short break (5 min)")
    if long_break_eligible:
        lines.append("[bold][l][/bold] Long break  (15 min)")
    lines.append("[bold][n][/bold] Skip break & start next Pomodoro")
    lines.append("[bold][q][/bold] Quit")

    content = Text.from_markup("\n".join(lines))
    return Panel(content, title="[bold cyan]Break?[/bold cyan]")


def render_post_break() -> Panel:
    content = Text.from_markup(
        "[bold green]Break over! 🔔[/bold green]\n\n"
        "[bold][Enter][/bold] Start next Pomodoro   [bold][q][/bold] Quit"
    )
    return Panel(content, title="[bold cyan]Ready?[/bold cyan]")
