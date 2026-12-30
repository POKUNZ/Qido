"""Tests for cultivation realm progression."""

import unittest

from qido.cultivation import (
    CULTIVATOR_REALMS,
    MARTIAL_ARTIST_REALMS,
    get_realm,
)


class CultivationTests(unittest.TestCase):
    def test_each_cultivator_threshold_unlocks_expected_realm(self) -> None:
        for threshold, expected_realm in CULTIVATOR_REALMS:
            with self.subTest(threshold=threshold):
                self.assertEqual(get_realm(threshold, "cultivator"), expected_realm)

    def test_each_martial_artist_threshold_unlocks_expected_realm(self) -> None:
        for threshold, expected_realm in MARTIAL_ARTIST_REALMS:
            with self.subTest(threshold=threshold):
                self.assertEqual(
                    get_realm(threshold, "martial artist"),
                    expected_realm,
                )

    def test_qi_below_next_threshold_keeps_current_realm(self) -> None:
        self.assertEqual(get_realm(99, "cultivator"), "Qi Refining")
        self.assertEqual(
            get_realm(499, "cultivator"),
            "Foundation Establishment",
        )

    def test_high_qi_keeps_highest_realm(self) -> None:
        self.assertEqual(
            get_realm(100_000, "cultivator"),
            "Tribulation Transcendence",
        )

    def test_invalid_qi_is_rejected(self) -> None:
        for value in (-1, True, 1.5):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    get_realm(value, "cultivator")

    def test_invalid_path_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            get_realm(100, "unknown")


if __name__ == "__main__":
    unittest.main()
