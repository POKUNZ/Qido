"""Local JSON storage for Qido."""

import json
from pathlib import Path
from typing import Any

QIDO_DIR = Path.home() / ".qido"
STATE_FILE = QIDO_DIR / "state.json"


def load_state() -> dict[str, Any]:
    """Load saved state, creating a fresh state when none exists."""
    if not STATE_FILE.exists():
        return {"total_qi": 0, "cultivation_path": None}

    try:
        with STATE_FILE.open("r", encoding="utf-8") as file:
            state = json.load(file)
    except (json.JSONDecodeError, OSError):
        # Keep a broken state file untouched so the user's data is not silently lost.
        raise RuntimeError(
            f"Could not read Qido state at {STATE_FILE}. "
            "Please inspect or back up the file before continuing."
        )

    if not isinstance(state, dict):
        raise RuntimeError(f"Invalid Qido state format in {STATE_FILE}.")

    state.setdefault("total_qi", 0)
    state.setdefault("cultivation_path", None)
    return state


def save_state(state: dict[str, Any]) -> None:
    """Atomically save state so interrupted writes do not corrupt the JSON file."""
    QIDO_DIR.mkdir(parents=True, exist_ok=True)
    temporary_file = STATE_FILE.with_suffix(".tmp")

    with temporary_file.open("w", encoding="utf-8") as file:
        json.dump(state, file, indent=2)
        file.write("\n")
        file.flush()

    temporary_file.replace(STATE_FILE)
