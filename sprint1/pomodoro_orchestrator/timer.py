from __future__ import annotations

import threading
import time
from typing import Callable


class CountdownTimer(threading.Thread):
    def __init__(
        self,
        duration_seconds: int,
        on_tick: Callable[[int], None],
        on_complete: Callable[[], None],
    ) -> None:
        super().__init__(daemon=True)
        self.duration_seconds = duration_seconds
        self.on_tick = on_tick
        self.on_complete = on_complete
        self.cancel_event = threading.Event()

    def run(self) -> None:
        remaining = self.duration_seconds
        while remaining >= 0 and not self.cancel_event.is_set():
            self.on_tick(remaining)
            if remaining == 0:
                break
            self.cancel_event.wait(timeout=1.0)
            remaining -= 1

        if not self.cancel_event.is_set():
            self.on_complete()

    def cancel(self) -> None:
        self.cancel_event.set()
