"""Main window implementation for Mp3TrackBuilder."""

from pathlib import Path

from PySide6.QtCore import QFile, QIODevice
from PySide6.QtUiTools import QUiLoader
from PySide6.QtWidgets import QMainWindow

from mp3trackbuilder.config import APP_CONFIG
from mp3trackbuilder.core.configuration import ApplicationConfig


class MainWindow(QMainWindow):
    def __init__(self, config: ApplicationConfig = APP_CONFIG) -> None:
        super().__init__()

        ui_path = Path(__file__).with_name("main_window.ui")
        ui_file = QFile(str(ui_path))
        if not ui_file.open(QIODevice.OpenModeFlag.ReadOnly):
            raise RuntimeError(f"Unable to open UI file: {ui_path}")

        loader = QUiLoader()
        try:
            loaded_window = loader.load(ui_file)
        finally:
            ui_file.close()

        if loaded_window is None:
            raise RuntimeError(f"Unable to load UI file: {loader.errorString()}")

        self.setWindowTitle(config.window_title)
        self.resize(loaded_window.size())
        self.setCentralWidget(loaded_window.takeCentralWidget())
        self.setMenuBar(loaded_window.menuBar())
        self.setStatusBar(loaded_window.statusBar())
