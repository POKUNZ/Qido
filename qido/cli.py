"""Command-line interface for Qido."""

import argparse
from pathlib import Path

from qido.cultivation import PATHS, get_realm
from qido.storage import load_state, save_state
from qido.tracker import ActivityClock


QIDO_BANNER = r"""
  QQQQ   IIIII  DDDD   OOOO
 Q    Q    I    D   D O    O
 Q    Q    I    D   D O    O
 Q   QQ    I    D   D O    O
  QQQ Q  IIIII  DDDD   OOOO
"""


def choose_path() -> str:
    """Ask the user to choose a cultivation path on first launch."""
    print("Choose your path:\n")
    print("1. Cultivator")
    print("2. Martial Artist")

    while True:
        choice = input("\nEnter 1 or 2: ").strip()
        if choice == "1":
            return "cultivator"
        if choice == "2":
            return "martial artist"
        print("Please choose 1 or 2.")


def start_tracking() -> None:
    state = load_state()

    if not state.get("cultivation_path"):
        state["cultivation_path"] = choose_path()
        save_state(state)
        print(f"\nYour path is set: {PATHS[state['cultivation_path']][0]}\n")

    project_dir = Path.cwd()
    if not project_dir.is_dir():
        raise RuntimeError(f"Not a directory: {project_dir}")

    ActivityClock(project_dir).start()


def show_status() -> None:
    state = load_state()
    total_qi = int(state.get("total_qi", 0))
    path = state.get("cultivation_path")

    print(QIDO_BANNER)
    print("  Your coding journey, measured in Qi.\n")
    print(f"  Total Qi: {total_qi}")

    if path:
        path_name = PATHS[path][0]
        print(f"  Path: {path_name}")
        print(f"  Realm: {get_realm(total_qi, path)}")
    else:
        print("  Path: Not chosen yet")
        print("  Run 'qido start' to choose your path.")

    print()


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="qido",
        description="Your coding journey, measured in Qi.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)
    subparsers.add_parser("start", help="Start tracking the current directory")
    subparsers.add_parser("status", help="Show your total Qi and current realm")

    args = parser.parse_args()

    if args.command == "start":
        start_tracking()
    elif args.command == "status":
        show_status()


if __name__ == "__main__":
    main()
