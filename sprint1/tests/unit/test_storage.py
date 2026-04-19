import json
import pytest
from pathlib import Path
from pomodoro_orchestrator.models import AppState, Task
from pomodoro_orchestrator.storage import load_state, save_state


def test_save_and_load_round_trip(tmp_path):
    state = AppState(tasks=[Task(name="Test task")], daily_pomodoro_count=2)
    save_state(state, tmp_path)
    loaded = load_state(tmp_path)
    assert len(loaded.tasks) == 1
    assert loaded.tasks[0].name == "Test task"
    assert loaded.daily_pomodoro_count == 2


def test_load_missing_file_returns_empty(tmp_path):
    state = load_state(tmp_path)
    assert state.tasks == []
    assert state.daily_pomodoro_count == 0


def test_corrupt_file_starts_fresh_and_creates_bak(tmp_path):
    (tmp_path / "tasks.json").write_text("not valid json", encoding="utf-8")
    state = load_state(tmp_path)
    assert state.tasks == []
    assert (tmp_path / "tasks.json.bak").exists()
    assert not (tmp_path / "tasks.json").exists()


def test_corrupt_json_structure_starts_fresh(tmp_path):
    (tmp_path / "tasks.json").write_text('{"version": 1}', encoding="utf-8")
    state = load_state(tmp_path)
    assert state.tasks == []


def test_atomic_write_uses_tmp_then_replaces(tmp_path, monkeypatch):
    seen_tmp = []
    original_replace = __import__("os").replace

    def patched_replace(src, dst):
        seen_tmp.append(Path(src).name)
        original_replace(src, dst)

    monkeypatch.setattr("pomodoro_orchestrator.storage.os.replace", patched_replace)
    save_state(AppState(), tmp_path)
    assert any("tmp" in name for name in seen_tmp)


def test_save_creates_data_dir(tmp_path):
    data_dir = tmp_path / "nested" / "dir"
    save_state(AppState(), data_dir)
    assert (data_dir / "tasks.json").exists()
