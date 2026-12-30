"""File activity monitoring and Qi accumulation."""

import math
import threading
import time
from pathlib import Path

from watchdog.events import FileSystemEvent, FileSystemEventHandler
from watchdog.observers import Observer

from qido.deviation import QiDeviation
from qido.encounters import maybe_encounter
from qido.storage import load_state, save_state

IDLE_TIMEOUT_SECONDS = 2 * 60 + 1
CHECK_INTERVAL_SECONDS = 1
QI_INTERVAL_SECONDS = 60
IGNORED_DIRS = {".git", ".qido", "node_modules", ".venv", "venv", "__pycache__"}
ACTIVITY_EVENT_TYPES = {"created", "modified", "deleted", "moved", "closed"}


class ActivityHandler(FileSystemEventHandler):
    """Record file changes that reasonably indicate coding activity."""

    def __init__(self, activity: "ActivityClock") -> None:
        self.activity = activity

    def _is_ignored_path(self, path: str) -> bool:
        try:
            relative_parts = Path(path).resolve(strict=False).relative_to(
                self.activity.project_dir
            ).parts
        except (OSError, ValueError):
            return False
        return bool(IGNORED_DIRS.intersection(relative_parts))

    def on_any_event(self, event: FileSystemEvent) -> None:
        if event.is_directory or event.event_type not in ACTIVITY_EVENT_TYPES:
            return

        # For moved files, use the destination: moving a file out of an
        # ignored directory and into the project should count as activity.
        event_path = (
            getattr(event, "dest_path", None)
            if event.event_type == "moved"
            else getattr(event, "src_path", None)
        )
        if event_path and self._is_ignored_path(event_path):
            return

        self.activity.record_activity()


class ActivityClock:
    """Track recent file activity and award one Qi per active minute."""

    def __init__(self, project_dir: Path) -> None:
        self.project_dir = project_dir.resolve()
        self.last_activity: float | None = None
        self.stop_event = threading.Event()
        self.observer = Observer()
        self.observer.schedule(
            ActivityHandler(self),
            str(self.project_dir),
            recursive=True,
        )

    @staticmethod
    def format_time(seconds: float) -> str:
        total_seconds = max(0, int(seconds))
        hours, remainder = divmod(total_seconds, 3600)
        minutes, seconds = divmod(remainder, 60)
        return f"{hours:02d}:{minutes:02d}:{seconds:02d}"

    def record_activity(self) -> None:
        self.last_activity = time.monotonic()

    def start(self) -> None:
        state = load_state()
        starting_qi = state["total_qi"]
        active_seconds = 0.0
        session_active_seconds = 0.0
        last_check = time.monotonic()
        last_activity_seen: float | None = None
        qi_deviation = QiDeviation()
        observer_started = False

        try:
            self.observer.start()
            observer_started = True

            print(f"\n[{self.project_dir.name} Sect]")
            print(f"Monitoring: {self.project_dir}")
            print("Save or edit a file to begin accumulating Qi.")
            print(
                "Press Ctrl+C to stop. "
                "Progress is saved after each Qi is earned.\n"
            )

            while not self.stop_event.wait(CHECK_INTERVAL_SECONDS):
                now = time.monotonic()
                elapsed = now - last_check
                last_check = now

                current_last_activity = self.last_activity
                if (
                    current_last_activity is not None
                    and current_last_activity != last_activity_seen
                ):
                    if last_activity_seen is not None:
                        break_duration = current_last_activity - last_activity_seen
                        if qi_deviation.register_activity_gap(break_duration):
                            print(
                                "\n[Qi Deviation Ended] Your Qi has stabilized. "
                                "Cultivation may continue."
                            )
                    last_activity_seen = current_last_activity

                deviation_started = False
                if (
                    current_last_activity is not None
                    and now - current_last_activity <= IDLE_TIMEOUT_SECONDS
                ):
                    session_active_seconds += elapsed
                    if not qi_deviation.is_active:
                        active_seconds += elapsed
                        deviation_started = qi_deviation.add_active_time(elapsed)

                qi_earned = 0
                while active_seconds >= QI_INTERVAL_SECONDS:
                    active_seconds -= QI_INTERVAL_SECONDS
                    state["total_qi"] += 1
                    qi_earned += 1

                if qi_earned:
                    save_state(state)
                    first_qi = state["total_qi"] - qi_earned + 1
                    for earned_index in range(qi_earned):
                        print(f"\n+1 Qi  |  Total Qi: {first_qi + earned_index}")
                        maybe_encounter()

                if deviation_started:
                    print(
                        "\n\n[!!! QI DEVIATION !!!]\n"
                        "Three hours of continuous cultivation have destabilized your Qi.\n"
                        "Qi accumulation is paused. Take a break of at least 5 minutes."
                    )

                current_session_qi = state["total_qi"] - starting_qi
                remaining = QI_INTERVAL_SECONDS - active_seconds
                session_timer = self.format_time(session_active_seconds)
                countdown = (
                    "PAUSED"
                    if qi_deviation.is_active
                    else self.format_time(math.ceil(remaining))
                )
                print(
                    f"Time: {session_timer} | Qi: {current_session_qi} "
                    f"| Next: {countdown}",
                    end="\r",
                    flush=True,
                )
        except KeyboardInterrupt:
            print("\n\nStopping Qido...")
        finally:
            self.stop_event.set()
            if observer_started:
                self.observer.stop()
                self.observer.join()
            save_state(state)
            print(f"Progress saved. Total Qi: {state['total_qi']}")
