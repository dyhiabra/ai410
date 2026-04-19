import json
import pytest
from pomodoro_orchestrator.models import AppState, Task


def test_task_creation_has_id_and_timestamp():
    t = Task(name="Write spec")
    assert t.id
    assert t.created_at
    assert t.pomodoros_completed == 0


def test_task_name_stripped():
    t = Task(name="  hello  ")
    assert t.name == "hello"


def test_task_name_empty_raises():
    with pytest.raises(ValueError):
        Task(name="")


def test_task_name_whitespace_only_raises():
    with pytest.raises(ValueError):
        Task(name="   ")


def test_task_increment_pomodoro():
    t = Task(name="Work")
    t.increment_pomodoro()
    assert t.pomodoros_completed == 1
    t.increment_pomodoro()
    assert t.pomodoros_completed == 2


def test_task_json_round_trip():
    t = Task(name="Round trip")
    t.increment_pomodoro()
    restored = Task.from_dict(t.to_dict())
    assert restored.id == t.id
    assert restored.name == t.name
    assert restored.pomodoros_completed == t.pomodoros_completed
    assert restored.created_at == t.created_at


def test_appstate_json_round_trip():
    state = AppState(tasks=[Task(name="A"), Task(name="B")], daily_pomodoro_count=3)
    restored = AppState.from_dict(state.to_dict())
    assert len(restored.tasks) == 2
    assert restored.tasks[0].name == "A"
    assert restored.daily_pomodoro_count == 3
    assert restored.version == 1


def test_appstate_empty_default():
    state = AppState()
    assert state.tasks == []
    assert state.daily_pomodoro_count == 0
