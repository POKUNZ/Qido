""""Command-line interface for Qido."""

import argparse
from pathlib import Path

from qido.cultivation import PATHS
from qido.storage import load_state, save_state
from qido.tracker import ActivityClock


QIDO_BANNER = r"""
  ___  _     _
 / _ \\(_) __| | ___
| | | | |/ _` |/ _ \\
| |_| | | (_| | (_) |
 \\__\\_\\_ \\__,_|\\___/
"""


def choose_path() -> str:
    """Ask the user to choose a cultivation path."""
    print("Choose your path:\\n")
    print("1. Cultivator")
    print("2. Martial Artist")

    while True:
        choice = input("\\nEnter 1 or 2: ").strip()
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
        print(f"\\nYour path is set: {PATHS[state['cultivation_path']][0]}\\n")

    project_dir = Path.cwd()
    ActivityClock(project_dir).start()


def show_status() -> None:
    state = load_state()
    total_qi = state["total_qi"]
    path = state["cultivation_path"]

    print(QIDO_BANNER)
    print("  Your coding journey, measured in Qi.\\n")
    print(f"  Total Qi: {total_qi}")

    if path:
        path_name, realms = PATHS[path]
        current_index = max(
            index
            for index, (threshold, _) in enumerate(realms)
            if total_qi >= threshold
        )
        print(f"  Path: {path_name}")
        print(f"  Realm: {realms[current_index][1]}")

        if current_index + 1 < len(realms):
            next_threshold, next_realm = realms[current_index + 1]
            qi_needed = next_threshold - total_qi
            print(f"  Next Realm: {next_realm}")
            print(f"  Qi to Next Realm: {qi_needed} (at {next_threshold} total Qi)")
        else:
            print("  Next Realm: Highest Realm Reached")
            print("  Qi to Next Realm: —")

        print(f"  Cultivation Progress: {current_index + 1} / {len(realms)}\\n")
        for index, (_, realm) in enumerate(realms):
            marker = "  <-- You are here" if index == current_index else ""
            print(f"  [{index + 1}] {realm}{marker}")
    else:
        print("  Path: Not chosen yet")
        print("  Run 'qido start' to choose your path.")

    print()


def change_path() -> None:
    state = load_state()
    current_path = state["cultivation_path"]

    if not current_path:
        print("No path chosen yet. Run 'qido start' first.")
        return

    current_name = PATHS[current_path][0]
    other_paths = [key for key in PATHS if key != current_path]
    print(f"Current path: {current_name}")
    print("\\nAvailable paths:")
    for index, path_key in enumerate(other_paths, start=1):
        print(f"{index}. {PATHS[path_key][0]}")

    choice = input(
        "\\nSwitch path? Enter the number, or press Enter to cancel: "
    ).strip()
    if not choice:
        print("Path unchanged.")
        return
    if choice != "1":
        print("Invalid choice. Path unchanged.")
        return

    new_path = other_paths[0]
    confirmation = input(
        f"Switch from {current_name} to {PATHS[new_path][0]}? "
        "Your total Qi will remain unchanged. (y/N): "
    ).strip().lower()

    if confirmation == "y":
        state["cultivation_path"] = new_path
        save_state(state)
        print(f"Path changed to {PATHS[new_path][0]}. Total Qi is unchanged.")
    else:
        print("Path unchanged.")


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="qido",
        description="Your coding journey, measured in Qi.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)
    subparsers.add_parser("start", help="Start tracking the current directory")
    subparsers.add_parser("status", help="Show your total Qi and cultivation progress")
    subparsers.add_parser("path", help="View or change your cultivation path")

    args = parser.parse_args()

    try:
        if args.command == "start":
            start_tracking()
        elif args.command == "status":
            show_status()
        elif args.command == "path":
            change_path()
    except RuntimeError as error:
        parser.exit(1, f"qido: error: {error}\\n")


if __name__ == "__main__":
    main()
