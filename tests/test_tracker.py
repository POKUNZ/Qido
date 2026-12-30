"""Integration tests for ActivityClock and file activity detection."""

import io
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

from qido.deviation import QiDeviation
from qido.tracker import ActivityClock, ActivityHandler


class FakeClock:
    def __init__(self) -> None:
        self.now = 0.0

    def monotonic(self) -> float:
        return self.now


class FakeStopEvent:
    def __init__(
        self,
        clock: FakeClock,
        activity: ActivityClock,
        activity_ticks: set[int],
        stop_at: int,
    ) -> None:
        self.clock = clock
        self.activity = activity
        self.activity_ticks = activity_ticks
        self.stop_at = stop_at

    def wait(self, _interval: float) -> bool:
        self.clock.now += 1
        tick = int(self.clock.now)
        if tick in self.activity_ticks:
            self.activity.last_activity = self.clock.now
        return tick >= self.stop_at

    def set(self) -> None:
        pass


class FakeObserver:
    def __init__(self) -> None:
        self.started = False
        self.stopped = False
        self.joined = False

    def schedule(self, *_args, **_kwargs) -> None:
        pass

    def start(self) -> None:
        self.started = True

    def stop(self) -> None:
        self.stopped = True

    def join(self) -> None:
        self.joined = True


class ActivityHandlerTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = unittest.mock.patch("qido.tracker.Path.resolve")

    def test_opening_or_reading_a_file_does_not_count_as_activity(self) -> None:
        activity = SimpleNamespace(record_activity=Mock(), project_dir=Path.cwd())
        handler = ActivityHandler(activity)

        handler.on_any_event(
            SimpleNamespace(is_directory=False, event_type="opened")
        )
        handler.on_any_event(
            SimpleNamespace(is_directory=False, event_type="closed_no_write")
        )

        activity.record_activity.assert_not_called()

    def test_file_change_counts_as_activity(self) -> None:
        activity = SimpleNamespace(record_activity=Mock(), project_dir=Path.cwd())
        handler = ActivityHandler(activity)

        handler.on_any_event(
            SimpleNamespace(
                is_directory=False,
                event_type="modified",
                src_path=str(Path.cwd() / "main.py"),
            )
        )

        activity.record_activity.assert_called_once_with()


    def test_changes_inside_ignored_directories_do_not_count(self) -> None:
        activity = SimpleNamespace(record_activity=Mock(), project_dir=Path.cwd())
        handler = ActivityHandler(activity)

        for directory in (".git", ".qido", "node_modules", ".venv", "venv", "__pycache__"):
            with self.subTest(directory=directory):
                handler.on_any_event(
                    SimpleNamespace(
                        is_directory=False,
                        event_type="modified",
                        src_path=str(Path.cwd() / directory / "generated.py"),
                    )
                )

        activity.record_activity.assert_not_called()

    def test_move_into_project_from_ignored_directory_counts(self) -> None:
        activity = SimpleNamespace(record_activity=Mock(), project_dir=Path.cwd())
        handler = ActivityHandler(activity)

        handler.on_any_event(
            SimpleNamespace(
                is_directory=False,
                event_type="moved",
                src_path=str(Path.cwd() / "node_modules" / "package" / "file.js"),
                dest_path=str(Path.cwd() / "src" / "file.js"),
            )
        )

        activity.record_activity.assert_called_once_with()

    def test_move_into_ignored_directory_does_not_count(self) -> None:
        activity = SimpleNamespace(record_activity=Mock(), project_dir=Path.cwd())
        handler = ActivityHandler(activity)

        handler.on_any_event(
            SimpleNamespace(
                is_directory=False,
                event_type="moved",
                src_path=str(Path.cwd() / "src" / "file.js"),
                dest_path=str(Path.cwd() / "node_modules" / "file.js"),
            )
        )

        activity.record_activity.assert_not_called()

    def test_directory_events_are_ignored(self) -> None:
        activity = SimpleNamespace(record_activity=unittest.mock.Mock(), project_dir=Path.cwd())
        handler = ActivityHandler(activity)

        handler.on_any_event(
            SimpleNamespace(
                is_directory=True,
                event_type="created",
                src_path=str(Path.cwd() / "src"),
            )
        )

        activity.record_activity.assert_not_called()


class ActivityClockIntegrationTests(unittest.TestCase):
    def run_tracker(
        self,
        activity_ticks: set[int],
        stop_at: int,
        initial_qi: int = 10,
        deviation_threshold: int = 3,
        recovery_seconds: int = 3,
        idle_timeout: int = 121,
    ) -> tuple[dict, str]:
        clock = FakeClock()
        activity = ActivityClock(Path.cwd())
        observer = FakeObserver()
        activity.observer = observer
        activity.stop_event = FakeStopEvent(
            clock, activity, activity_ticks, stop_at
        )
        state = {"total_qi": initial_qi, "cultivation_path": "martial artist"}
        output = io.StringIO()

        with (
            patch("qido.tracker.time.monotonic", clock.monotonic),
            patch("qido.tracker.load_state", return_value=state),
            patch("qido.tracker.save_state"),
            patch("qido.tracker.maybe_encounter"),
            patch("qido.tracker.QI_INTERVAL_SECONDS", 2),
            patch("qido.tracker.IDLE_TIMEOUT_SECONDS", idle_timeout),
            patch(
                "qido.tracker.QiDeviation",
                side_effect=lambda: QiDeviation(
                    threshold_seconds=deviation_threshold,
                    recovery_seconds=recovery_seconds,
                ),
            ),
            redirect_stdout(output),
        ):
            activity.start()

        self.assertTrue(observer.started)
        self.assertTrue(observer.stopped)
        self.assertTrue(observer.joined)
        return state, output.getvalue()

    def test_tracker_pauses_qi_and_resumes_after_five_minute_break(self) -> None:
        # Test timing is compressed: 3 active seconds trigger deviation,
        # and a 4-second event gap represents a qualifying recovery break.
        state, output = self.run_tracker(
            activity_ticks={1, 2, 3, 7},
            stop_at=8,
        )

        self.assertEqual(state["total_qi"], 12)
        self.assertIn("[!!! QI DEVIATION !!!]", output)
        self.assertIn("[Qi Deviation Ended]", output)
        self.assertIn("Next: PAUSED", output)

    def test_short_break_does_not_resume_qi(self) -> None:
        # The event gap from tick 3 to tick 5 is shorter than recovery.
        state, output = self.run_tracker(
            activity_ticks={1, 2, 3, 5},
            stop_at=6,
        )

        self.assertEqual(state["total_qi"], 11)
        self.assertIn("[!!! QI DEVIATION !!!]", output)
        self.assertNotIn("[Qi Deviation Ended]", output)

    def test_idle_time_stops_counting_until_activity_returns(self) -> None:
        state, output = self.run_tracker(
            activity_ticks={1, 2, 7, 8},
            stop_at=9,
            deviation_threshold=100,
            idle_timeout=2,
        )

        # Six seconds are counted: four before idle and two after resuming.
        self.assertEqual(state["total_qi"], 13)
        self.assertIn("Time: 00:00:06", output)


if __name__ == "__main__":
    unittest.main()
