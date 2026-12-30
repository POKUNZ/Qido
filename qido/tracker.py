"""File activity monitoring and Qi accumulation."""

import threading
import time
from pathlib import Path

from watchdog.events import FileSystemEvent, FileSystemEventHandler
from watchdog.observers import Observer

from qido.storage import load_state, save_state

IDLE_TIMEOUT_SECONDS = 5 * 60
SAVE_INTERVAL_SECONDS = 60


class ActivityHandler(FileSystemEventHandler):
    """Record file-system events as coding activity."""

    def __init__(self, activity: "ActivityClock") -> None:
        self.activity = activity

    def on_any_event(self, event: FileSystemEvent) -> None:
        if event.is_directory:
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

    def record_activity(self) -> None:
        self.last_activity = time.monotonic()

    def start(self) -> None:
        state = load_state()
        self.observer.start()

        print(f"Monitoring: {self.project_dir}")
        print("Save or edit a file to begin accumulating Qi.")
        print("Press Ctrl+C to stop. Your progress is saved every minute.\n")

        try:
            while not self.stop_event.wait(SAVE_INTERVAL_SECONDS):
                now = time.monotonic()
                if (
                    self.last_activity is not None
                    and now - self.last_activity <= IDLE_TIMEOUT_SECONDS
                ):
                    state["total_qi"] = int(state.get("total_qi", 0)) + 1
                    save_state(state)
                    print(f"+1 Qi  |  Total Qi: {state['total_qi']}")
        except KeyboardInterrupt:
            print("\nStopping Qido...")
        finally:
            self.stop_event.set()
            self.observer.stop()
            self.observer.join()
            save_state(state)
            print(f"Progress saved. Total Qi: {state['total_qi']}")
