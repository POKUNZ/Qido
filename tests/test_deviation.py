""""Tests for the Qi Deviation timing rules."""

import unittest

from qido.deviation import (
    DEVIATION_AFTER_SECONDS,
    RECOVERY_BREAK_SECONDS,
    QiDeviation,
)


class QiDeviationTests(unittest.TestCase):
    def test_deviation_starts_after_three_active_hours(self) -> None:
        deviation = QiDeviation()

        self.assertFalse(deviation.add_active_time(DEVIATION_AFTER_SECONDS - 1))
        self.assertFalse(deviation.is_active)
        self.assertTrue(deviation.add_active_time(1))
        self.assertTrue(deviation.is_active)

    def test_short_break_does_not_reset_active_streak(self) -> None:
        deviation = QiDeviation()
        deviation.add_active_time(2 * 60 * 60)

        self.assertFalse(deviation.register_activity_gap(RECOVERY_BREAK_SECONDS - 1))
        self.assertEqual(deviation.continuous_active_seconds, 2 * 60 * 60)

    def test_five_minute_break_resets_streak(self) -> None:
        deviation = QiDeviation()
        deviation.add_active_time(2 * 60 * 60)

        self.assertFalse(deviation.register_activity_gap(RECOVERY_BREAK_SECONDS))
        self.assertEqual(deviation.continuous_active_seconds, 0)
        self.assertFalse(deviation.is_active)

    def test_deviation_pauses_qi_until_qualifying_break(self) -> None:
        deviation = QiDeviation()
        self.assertTrue(deviation.add_active_time(DEVIATION_AFTER_SECONDS))

        self.assertFalse(deviation.add_active_time(60))
        self.assertTrue(deviation.is_active)

        self.assertTrue(deviation.register_activity_gap(RECOVERY_BREAK_SECONDS))
        self.assertFalse(deviation.is_active)
        self.assertFalse(deviation.add_active_time(1))
        self.assertEqual(deviation.continuous_active_seconds, 1)

    def test_non_positive_time_is_ignored(self) -> None:
        deviation = QiDeviation()

        self.assertFalse(deviation.add_active_time(0))
        self.assertFalse(deviation.add_active_time(-10))
        self.assertEqual(deviation.continuous_active_seconds, 0)


if __name__ == "__main__":
    unittest.main()
