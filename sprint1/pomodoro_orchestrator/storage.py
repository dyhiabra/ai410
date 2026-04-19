from __future__ import annotations

import json
import os
from pathlib import Path

from .models import AppState


def _data_file(data_dir: str | Path) -> Path:
    return Path(data_dir) / "tasks.json"


def load_state(data_dir: str | Path) -> AppState:
    path = _data_file(data_dir)
    if not path.exists():
        return AppState()

    raw = path.read_text(encoding="utf-8")
    try:
        data = json.loads(raw)
        if not isinstance(data, dict) or "tasks" not in data:
            raise ValueError("Missing required 'tasks' key")
        return AppState.from_dict(data)
    except Exception:
        bak = path.with_suffix(".json.bak")
        path.rename(bak)
        print(
            f"[warn] tasks.json was corrupt — moved to {bak.name}. Starting fresh.",
            flush=True,
        )
        return AppState()


def save_state(state: AppState, data_dir: str | Path) -> None:
    dir_path = Path(data_dir)
    dir_path.mkdir(parents=True, exist_ok=True)
    path = _data_file(dir_path)
    tmp = path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(state.to_dict(), indent=2), encoding="utf-8")
    os.replace(tmp, path)
