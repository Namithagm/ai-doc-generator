"""
watcher.py — Auto-watch mode (bonus feature).
Monitors a project folder for file changes and triggers doc regeneration.

Usage:
    python -m app.services.watcher /path/to/project
"""

import sys
import time
import requests
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler, FileModifiedEvent, FileCreatedEvent

API_BASE = "http://127.0.0.1:8000"
DEBOUNCE_SECONDS = 5  # Wait 5s after last change before regenerating
SUPPORTED_EXTS = {".py", ".js", ".ts", ".html", ".css", ".json"}


class ProjectChangeHandler(FileSystemEventHandler):
    def __init__(self, folder_path: str):
        super().__init__()
        self.folder_path = folder_path
        self._last_trigger = 0.0

    def _should_handle(self, path: str) -> bool:
        return Path(path).suffix.lower() in SUPPORTED_EXTS

    def _trigger_regen(self):
        now = time.time()
        if now - self._last_trigger < DEBOUNCE_SECONDS:
            return
        self._last_trigger = now
        print(f"\n[AutoWatch] Change detected — regenerating docs...")
        try:
            r = requests.post(
                f"{API_BASE}/generate-docs",
                json={"folder_path": self.folder_path},
                timeout=180,
            )
            if r.status_code == 200:
                print("[AutoWatch] ✓ Documentation updated successfully.")
            else:
                print(f"[AutoWatch] ✗ Error: {r.text[:200]}")
        except Exception as e:
            print(f"[AutoWatch] ✗ Could not reach API: {e}")

    def on_modified(self, event):
        if not event.is_directory and self._should_handle(event.src_path):
            self._trigger_regen()

    def on_created(self, event):
        if not event.is_directory and self._should_handle(event.src_path):
            self._trigger_regen()


def start_watcher(folder_path: str):
    path = Path(folder_path).resolve()
    if not path.exists():
        print(f"[AutoWatch] Folder not found: {path}")
        sys.exit(1)

    print(f"[AutoWatch] 👁 Watching: {path}")
    print(f"[AutoWatch] Press Ctrl+C to stop.\n")

    handler = ProjectChangeHandler(str(path))
    observer = Observer()
    observer.schedule(handler, str(path), recursive=True)
    observer.start()

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
        print("\n[AutoWatch] Stopped.")
    observer.join()


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python -m app.services.watcher /path/to/project")
        sys.exit(1)
    start_watcher(sys.argv[1])
