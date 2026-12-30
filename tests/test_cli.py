""""Tests for Qido's command-line interface."""

import io
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest.mock import patch

from qido import cli


class CliTests(unittest.TestCase):
    def test_choose_path_accepts_martial_artist(self) -> None:
        with patch("builtins.input", return_value="2"):
            self.assertEqual(cli.choose_path(), "martial artist")

    def test_status_displays_realm_and_next_threshold(self) -> None:
        output = io.StringIO()
        state = {"total_qi": 125, "cultivation_path": "cultivator"}
        with (
            patch("qido.cli.load_state", return_value=state),
            redirect_stdout(output),
        ):
            cli.show_status()

        self.assertIn("Total Qi: 125", output.getvalue())
        self.assertIn("Realm: Foundation Establishment", output.getvalue())
        self.assertIn("Qi to Next Realm: 375", output.getvalue())

    def test_status_banner_uses_single_backslashes(self) -> None:
        backslash = chr(92)
        self.assertIn(f" / _ {backslash}(_) __| | ___", cli.QIDO_BANNER)
        self.assertNotIn(backslash * 2, cli.QIDO_BANNER)
    def test_path_change_preserves_total_qi(self) -> None:
        output = io.StringIO()
        state = {"total_qi": 250, "cultivation_path": "cultivator"}
        with (
            patch("qido.cli.load_state", return_value=state),
            patch("qido.cli.save_state") as save,
            patch("builtins.input", side_effect=["1", "y"]),
            redirect_stdout(output),
        ):
            cli.change_path()

        self.assertEqual(state["total_qi"], 250)
        self.assertEqual(state["cultivation_path"], "martial artist")
        save.assert_called_once_with(state)
        self.assertIn("Total Qi is unchanged", output.getvalue())

    def test_path_change_can_be_cancelled(self) -> None:
        state = {"total_qi": 250, "cultivation_path": "cultivator"}
        with (
            patch("qido.cli.load_state", return_value=state),
            patch("qido.cli.save_state") as save,
            patch("builtins.input", return_value=""),
            redirect_stdout(io.StringIO()),
        ):
            cli.change_path()

        self.assertEqual(state["cultivation_path"], "cultivator")
        save.assert_not_called()

    def test_main_routes_status_command(self) -> None:
        with (
            patch("sys.argv", ["qido", "status"]),
            patch("qido.cli.show_status") as show_status,
        ):
            cli.main()

        show_status.assert_called_once_with()

    def test_main_reports_runtime_errors_without_traceback(self) -> None:
        error_output = io.StringIO()
        with (
            patch("sys.argv", ["qido", "status"]),
            patch("qido.cli.show_status", side_effect=RuntimeError("bad state")),
            redirect_stderr(error_output),
            self.assertRaises(SystemExit) as raised,
        ):
            cli.main()

        self.assertEqual(raised.exception.code, 1)
        self.assertEqual(error_output.getvalue(), "qido: error: bad state\\n")


if __name__ == "__main__":
    unittest.main()
