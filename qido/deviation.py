"""Qi Deviation state and timing rules."""

DEVIATION_AFTER_SECONDS = 3 * 60 * 60
RECOVERY_BREAK_SECONDS = 5 * 60


class QiDeviation:
    """Pause Qi after three active hours until a five-minute break is taken."""

    def __init__(
        self,
        threshold_seconds: int = DEVIATION_AFTER_SECONDS,
        recovery_seconds: int = RECOVERY_BREAK_SECONDS,
    ) -> None:
        self.threshold_seconds = threshold_seconds
        self.recovery_seconds = recovery_seconds
        self.continuous_active_seconds = 0.0
        self.is_active = False

    def add_active_time(self, seconds: float) -> bool:
        """Record active work time; return True only when deviation starts."""
        if self.is_active or seconds <= 0:
            return False

        self.continuous_active_seconds += seconds
        if self.continuous_active_seconds >= self.threshold_seconds:
            self.is_active = True
            return True
        return False

    def register_activity_gap(self, gap_seconds: float) -> bool:
        """Reset the streak after a qualifying break; return if Qi resumes."""
        if gap_seconds < self.recovery_seconds:
            return False

        was_active = self.is_active
        self.is_active = False
        self.continuous_active_seconds = 0.0
        return was_active
