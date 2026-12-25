"""Mp3TrackBuilder application composition and entry point."""

from mp3trackbuilder.config import APP_CONFIG
from mp3trackbuilder.core.application import run_application
from mp3trackbuilder.ui.main_window import MainWindow


def run() -> int:
    """Start Mp3TrackBuilder with its application-specific main window."""
    return run_application(lambda: MainWindow(APP_CONFIG))
