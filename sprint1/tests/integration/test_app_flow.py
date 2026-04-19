from pomodoro_orchestrator.models import AppState, Task
from pomodoro_orchestrator.storage import load_state, save_state


def test_task_persistence_across_restart(tmp_path):
    task_a = Task(name="Write spec")
    task_b = Task(name="Review PR")
    task_a.increment_pomodoro()
    task_a.increment_pomodoro()
    task_b.increment_pomodoro()

    state = AppState(tasks=[task_a, task_b], daily_pomodoro_count=3)
    save_state(state, tmp_path)

    # Simulate app restart by loading fresh
    loaded = load_state(tmp_path)
    assert len(loaded.tasks) == 2
    assert loaded.tasks[0].name == "Write spec"
    assert loaded.tasks[0].pomodoros_completed == 2
    assert loaded.tasks[1].name == "Review PR"
    assert loaded.tasks[1].pomodoros_completed == 1
    assert loaded.daily_pomodoro_count == 3


def test_add_and_delete_task_persists(tmp_path):
    state = AppState()
    t = Task(name="Temp task")
    state.tasks.append(t)
    save_state(state, tmp_path)

    loaded = load_state(tmp_path)
    assert len(loaded.tasks) == 1

    # Delete
    loaded.tasks.pop(0)
    save_state(loaded, tmp_path)

    reloaded = load_state(tmp_path)
    assert reloaded.tasks == []


def test_pomodoro_count_survives_restart(tmp_path):
    state = AppState(tasks=[Task(name="Focus work")])
    state.tasks[0].increment_pomodoro()
    state.daily_pomodoro_count = 1
    save_state(state, tmp_path)

    loaded = load_state(tmp_path)
    loaded.tasks[0].increment_pomodoro()
    loaded.daily_pomodoro_count += 1
    save_state(loaded, tmp_path)

    final = load_state(tmp_path)
    assert final.tasks[0].pomodoros_completed == 2
    assert final.daily_pomodoro_count == 2
