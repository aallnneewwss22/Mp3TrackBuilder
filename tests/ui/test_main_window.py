from dataclasses import replace

from PySide6.QtWidgets import QLineEdit, QPushButton, QSpinBox

from mp3trackbuilder.config import APP_CONFIG
from mp3trackbuilder.ui.main_window import MainWindow


def test_main_window_loads_designer_ui(qtbot):
    window = MainWindow()
    qtbot.addWidget(window)

    assert window.windowTitle() == APP_CONFIG.window_title
    assert window.centralWidget() is not None
    assert window.menuBar() is not None
    assert window.statusBar() is not None

    assert window.findChild(QLineEdit, "lineEditIn") is not None
    assert window.findChild(QLineEdit, "lineEditOut") is not None
    assert window.findChild(QPushButton, "pushButtonSelIn") is not None
    assert window.findChild(QPushButton, "pushButtonSelOut") is not None


def test_main_window_spin_boxes_have_expected_initial_values_and_ranges(qtbot):
    window = MainWindow()
    qtbot.addWidget(window)

    spin_box_in = window.findChild(QSpinBox, "spinBox_in")
    spin_box_out = window.findChild(QSpinBox, "spinBox_out")

    assert spin_box_in is not None
    assert spin_box_out is not None

    for spin_box in (spin_box_in, spin_box_out):
        assert spin_box.minimum() == 1
        assert spin_box.maximum() == 10
        assert spin_box.value() == 1


def test_main_window_uses_custom_application_configuration(qtbot):
    config = replace(APP_CONFIG, window_title="Configured title")
    window = MainWindow(config)
    qtbot.addWidget(window)

    assert window.windowTitle() == "Configured title"
