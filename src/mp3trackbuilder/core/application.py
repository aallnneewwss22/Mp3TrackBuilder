"""Generic Qt application lifecycle helpers."""

from collections.abc import Callable

from PySide6.QtWidgets import QApplication, QWidget


def run_application(window_factory: Callable[[], QWidget]) -> int:
    """Create and run a Qt application using the supplied main-window factory."""
    app = QApplication([])
    window = window_factory()
    window.show()
    return app.exec()
