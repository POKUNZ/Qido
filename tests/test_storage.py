"""Tests for Qido's local JSON storage."""

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from qido.storage import load_state, save_state


class StorageTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        root = Path(self.temp_dir.name)
        self.state_file = root / ".qido" / "state.json"
        self.qido_dir = root / ".qido"
        self.patches = (
            patch("qido.storage.STATE_FILE", self.state_file),
            patch("qido.storage.QIDO_DIR", self.qido_dir),
        )
        for item in self.patches:
            item.start()
            self.addCleanup(item.stop)

    def test_missing_state_returns_defaults(self) -> None:
        self.assertEqual(
            load_state(),
            {"total_qi": 0, "cultivation_path": None},
        )

    def test_save_and_load_round_trip(self) -> None:
        state = {"total_qi": 125, "cultivation_path": "cultivator"}
        save_state(state)
        self.assertEqual(load_state(), state)

    def test_missing_fields_receive_defaults(self) -> None:
        self.state_file.parent.mkdir(parents=True)
        self.state_file.write_text('{"total_qi": 42}', encoding="utf-8")
        self.assertEqual(
            load_state(),
            {"total_qi": 42, "cultivation_path": None},
        )

    def test_extra_state_fields_are_preserved(self) -> None:
        state = {
            "total_qi": 42,
            "cultivation_path": "cultivator",
            "future_field": "preserved",
        }
        save_state(state)
        self.assertEqual(load_state(), state)

    def test_corrupted_json_is_not_overwritten(self) -> None:
        self.state_file.parent.mkdir(parents=True)
        self.state_file.write_text("{broken", encoding="utf-8")
        with self.assertRaisesRegex(RuntimeError, "Could not read Qido state"):
            load_state()
        self.assertEqual(self.state_file.read_text(encoding="utf-8"), "{broken")

    def test_invalid_state_shapes_are_rejected(self) -> None:
        self.state_file.parent.mkdir(parents=True)
        for content in ('[]', '"text"', 'null'):
            with self.subTest(content=content):
                self.state_file.write_text(content, encoding="utf-8")
                with self.assertRaisesRegex(RuntimeError, "Invalid Qido state"):
                    load_state()

    def test_invalid_qi_values_are_rejected(self) -> None:
        for value in (-1, True, 1.5, "12"):
            with self.subTest(value=value):
                with self.assertRaisesRegex(RuntimeError, "Invalid total_qi"):
                    save_state(
                        {"total_qi": value, "cultivation_path": "cultivator"}
                    )

    def test_invalid_cultivation_path_is_rejected(self) -> None:
        with self.assertRaisesRegex(RuntimeError, "Invalid cultivation_path"):
            save_state({"total_qi": 10, "cultivation_path": "unknown"})

    def test_saved_json_is_valid_and_newline_terminated(self) -> None:
        save_state({"total_qi": 7, "cultivation_path": None})
        raw = self.state_file.read_text(encoding="utf-8")
        self.assertTrue(raw.endswith("\\n"))
        self.assertEqual(json.loads(raw)["total_qi"], 7)
        self.assertFalse(self.state_file.with_suffix(".tmp").exists())


if __name__ == "__main__":
    unittest.main()
