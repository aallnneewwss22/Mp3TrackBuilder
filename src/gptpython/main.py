"""GPTpython application composition and entry point."""

from gptpython.config import APP_CONFIG
from gptpython.core.application import run_application
from gptpython.ui.main_window import MainWindow


def run() -> int:
    """Start GPTpython with its application-specific main window."""
    return run_application(lambda: MainWindow(APP_CONFIG))
