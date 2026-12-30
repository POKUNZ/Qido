"""Integration tests for the ActivityClock Qi Deviation flow."""

import io
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from qido.deviation import QiDeviation
from qido.tracker import ActivityClock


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
    def schedule(self, *_args, **_kwargs) -> None:
        pass

    def start(self) -> None:
        pass

    def stop(self) -> None:
        pass

    def join(self) -> None:
        pass


class ActivityClockIntegrationTests(unittest.TestCase):
    def run_tracker(
        self,
        activity_ticks: set[int],
        stop_at: int,
        initial_qi: int = 10,
    ) -> tuple[dict, str]:
        clock = FakeClock()
        activity = ActivityClock(Path.cwd())
        activity.observer = FakeObserver()
        activity.stop_event = FakeStopEvent(
            clock, activity, activity_ticks, stop_at
        )
        state = {"total_qi": initial_qi, "cultivation_path": "Martial Artist"}
        output = io.StringIO()

        with (
            patch("qido.tracker.time.monotonic", clock.monotonic),
            patch("qido.tracker.load_state", return_value=state),
            patch("qido.tracker.save_state"),
            patch("qido.tracker.maybe_encounter"),
            patch("qido.tracker.QI_INTERVAL_SECONDS", 2),
            patch(
                "qido.tracker.QiDeviation",
                side_effect=lambda: QiDeviation(
                    threshold_seconds=3,
                    recovery_seconds=3,
                ),
            ),
            redirect_stdout(output),
        ):
            activity.start()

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


if __name__ == "__main__":
    unittest.main()
