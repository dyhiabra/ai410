import threading
import time
import pytest
from pomodoro_orchestrator.timer import CountdownTimer


def test_countdown_decrements_and_completes():
    ticks = []
    completed = threading.Event()

    timer = CountdownTimer(
        duration_seconds=3,
        on_tick=lambda r: ticks.append(r),
        on_complete=completed.set,
    )
    timer.start()
    assert completed.wait(timeout=5), "Timer did not complete in time"
    assert ticks[0] == 3
    assert 0 in ticks


def test_on_complete_fires_on_natural_expiry():
    completed = threading.Event()
    timer = CountdownTimer(
        duration_seconds=1,
        on_tick=lambda r: None,
        on_complete=completed.set,
    )
    timer.start()
    assert completed.wait(timeout=4)


def test_on_complete_does_not_fire_when_cancelled():
    completed = threading.Event()
    timer = CountdownTimer(
        duration_seconds=10,
        on_tick=lambda r: None,
        on_complete=completed.set,
    )
    timer.start()
    time.sleep(0.1)
    timer.cancel()
    timer.join(timeout=3)
    assert not completed.is_set(), "on_complete should not fire when cancelled"


def test_cancel_event_stops_thread():
    timer = CountdownTimer(
        duration_seconds=60,
        on_tick=lambda r: None,
        on_complete=lambda: None,
    )
    timer.start()
    time.sleep(0.1)
    timer.cancel()
    timer.join(timeout=3)
    assert not timer.is_alive()
