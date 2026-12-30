"""Local JSON storage for Qido."""

import json
from pathlib import Path
from typing import Any

from qido.cultivation import PATHS

QIDO_DIR = Path.home() / ".qido"
STATE_FILE = QIDO_DIR / "state.json"


def validate_state(state: Any) -> dict[str, Any]:
    """Validate and normalize the persisted Qido state."""
    if not isinstance(state, dict):
        raise RuntimeError(f"Invalid Qido state format in {STATE_FILE}.")

    normalized = dict(state)
    total_qi = normalized.setdefault("total_qi", 0)
    cultivation_path = normalized.setdefault("cultivation_path", None)

    # bool is a subclass of int, but it is not a valid Qi total.
    if type(total_qi) is not int or total_qi < 0:
        raise RuntimeError(
            f"Invalid total_qi in {STATE_FILE}: expected a non-negative integer."
        )

    if cultivation_path is not None and (
        not isinstance(cultivation_path, str) or cultivation_path not in PATHS
    ):
        raise RuntimeError(
            f"Invalid cultivation_path in {STATE_FILE}: "
            "expected 'cultivator', 'martial artist', or null."
        )

    return normalized


def load_state() -> dict[str, Any]:
    """Load saved state, creating a fresh state when none exists."""
    if not STATE_FILE.exists():
        return {"total_qi": 0, "cultivation_path": None}

    try:
        with STATE_FILE.open("r", encoding="utf-8") as file:
            state = json.load(file)
    except (json.JSONDecodeError, OSError, UnicodeDecodeError) as error:
        # Keep a broken state file untouched so the user's data is not silently lost.
        raise RuntimeError(
            f"Could not read Qido state at {STATE_FILE}. "
            "Please inspect or back up the file before continuing."
        ) from error

    return validate_state(state)


def save_state(state: dict[str, Any]) -> None:
    """Validate and atomically save state to avoid partial JSON writes."""
    normalized = validate_state(state)
    QIDO_DIR.mkdir(parents=True, exist_ok=True)
    temporary_file = STATE_FILE.with_suffix(".tmp")

    try:
        with temporary_file.open("w", encoding="utf-8") as file:
            json.dump(normalized, file, indent=2)
            file.write("\\n")
            file.flush()

        temporary_file.replace(STATE_FILE)
    finally:
        if temporary_file.exists():
            temporary_file.unlink()
