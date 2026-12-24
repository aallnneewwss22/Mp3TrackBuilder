from dataclasses import replace

from PySide6.QtWidgets import QLineEdit, QPushButton

from gptpython.config import APP_CONFIG
from gptpython.ui.main_window import MainWindow


def test_main_window_loads_designer_ui(qtbot):
    window = MainWindow()
    qtbot.addWidget(window)

    assert window.windowTitle() == APP_CONFIG.window_title
    assert window.centralWidget() is not None
    assert window.menuBar() is not None
    assert window.statusBar() is not None

    assert window.findChild(QLineEdit, "lineEdit1") is not None
    assert window.findChild(QLineEdit, "lineEdit2") is not None
    assert window.findChild(QPushButton, "pushButton1") is not None
    assert window.findChild(QPushButton, "pushButton2") is not None


def test_main_window_uses_custom_application_configuration(qtbot):
    config = replace(APP_CONFIG, window_title="Configured title")
    window = MainWindow(config)
    qtbot.addWidget(window)

    assert window.windowTitle() == "Configured title"
