from dataclasses import replace

from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QSpinBox,
)

from mp3trackbuilder.config import APP_CONFIG
from mp3trackbuilder.ui.main_window import MainWindow


def test_main_window_loads_designer_ui(qtbot):
    window = MainWindow()
    qtbot.addWidget(window)

    assert window.windowTitle() == APP_CONFIG.window_title
    assert window.centralWidget() is not None
    assert window.menuBar() is not None
    assert window.statusBar() is not None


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


def test_input_row_count_tracks_input_spin_box(qtbot):
    window = MainWindow()
    qtbot.addWidget(window)

    spin_box_in = window.findChild(QSpinBox, "spinBox_in")
    assert spin_box_in is not None

    spin_box_in.setValue(3)

    for position in range(1, 4):
        row_layout = window.findChild(QHBoxLayout, f"horizontalLayout_in_{position}")
        assert row_layout is not None
        assert row_layout.count() == 3

        label = window.findChild(QLabel, f"label_in_{position}")
        line_edit = window.findChild(QLineEdit, f"lineEdit_in_{position}")
        select_button = window.findChild(
            QPushButton, f"pushButton_select_in_{position}"
        )

        assert label is not None
        assert label.text() == f"Répertoire source {position}"
        assert line_edit is not None
        assert (
            line_edit.placeholderText()
            == f"Chemin du répertoire source {position}"
        )
        assert select_button is not None
        assert select_button.text() == f"Choisir {position}…"

    spin_box_in.setValue(2)
    assert window.findChild(QHBoxLayout, "horizontalLayout_in_3") is None
    assert window.findChild(QHBoxLayout, "horizontalLayout_in_2") is not None

    spin_box_in.setValue(1)
    assert window.findChild(QHBoxLayout, "horizontalLayout_in_2") is None
    assert window.findChild(QHBoxLayout, "horizontalLayout_in_1") is not None


def test_output_row_count_tracks_output_spin_box(qtbot):
    window = MainWindow()
    qtbot.addWidget(window)

    spin_box_out = window.findChild(QSpinBox, "spinBox_out")
    assert spin_box_out is not None

    spin_box_out.setValue(3)

    for position in range(1, 4):
        row_layout = window.findChild(QHBoxLayout, f"horizontalLayout_out_{position}")
        assert row_layout is not None
        assert row_layout.count() == 3

        label = window.findChild(QLabel, f"label_out_{position}")
        line_edit = window.findChild(QLineEdit, f"lineEdit_out_{position}")
        select_button = window.findChild(
            QPushButton, f"pushButton_select_out_{position}"
        )

        assert label is not None
        assert label.text() == f"Répertoire de sortie {position}"
        assert line_edit is not None
        assert (
            line_edit.placeholderText()
            == f"Chemin du répertoire de sortie {position}"
        )
        assert select_button is not None
        assert select_button.text() == f"Choisir {position}…"

    spin_box_out.setValue(2)
    assert window.findChild(QHBoxLayout, "horizontalLayout_out_3") is None
    assert window.findChild(QHBoxLayout, "horizontalLayout_out_2") is not None

    spin_box_out.setValue(1)
    assert window.findChild(QHBoxLayout, "horizontalLayout_out_2") is None
    assert window.findChild(QHBoxLayout, "horizontalLayout_out_1") is not None


def test_main_window_uses_custom_application_configuration(qtbot):
    config = replace(APP_CONFIG, window_title="Configured title")
    window = MainWindow(config)
    qtbot.addWidget(window)

    assert window.windowTitle() == "Configured title"
