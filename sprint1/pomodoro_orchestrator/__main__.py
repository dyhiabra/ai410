from __future__ import annotations

import argparse
import sys

import platformdirs

from . import __version__


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="pomodoro-orchestrator",
        description="Terminal-based Pomodoro timer with a persistent task list.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    parser.add_argument(
        "--data-dir",
        metavar="PATH",
        default=None,
        help="Directory for the task data file (default: platform user data dir)",
    )
    args = parser.parse_args()

    data_dir = args.data_dir or platformdirs.user_data_dir("pomodoro-orchestrator")

    from .app import App
    App(data_dir).run()


if __name__ == "__main__":
    main()
