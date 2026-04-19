from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any


@dataclass
class Task:
    name: str
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    pomodoros_completed: int = 0
    created_at: str = field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )

    def __post_init__(self) -> None:
        self.name = self.name.strip()
        if not self.name:
            raise ValueError("Task name must not be empty or whitespace-only")
        if self.pomodoros_completed < 0:
            raise ValueError("pomodoros_completed must be >= 0")

    def increment_pomodoro(self) -> None:
        self.pomodoros_completed += 1

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "pomodoros_completed": self.pomodoros_completed,
            "created_at": self.created_at,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Task:
        task = cls.__new__(cls)
        task.id = data["id"]
        task.name = data["name"]
        task.pomodoros_completed = int(data.get("pomodoros_completed", 0))
        task.created_at = data["created_at"]
        return task


@dataclass
class AppState:
    tasks: list[Task] = field(default_factory=list)
    daily_pomodoro_count: int = 0
    version: int = 1

    def to_dict(self) -> dict[str, Any]:
        return {
            "version": self.version,
            "daily_pomodoro_count": self.daily_pomodoro_count,
            "tasks": [t.to_dict() for t in self.tasks],
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> AppState:
        return cls(
            version=int(data.get("version", 1)),
            daily_pomodoro_count=int(data.get("daily_pomodoro_count", 0)),
            tasks=[Task.from_dict(t) for t in data.get("tasks", [])],
        )
