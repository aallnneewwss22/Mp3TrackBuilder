from dataclasses import replace

from PySide6.QtCore import QSettings, Qt, QTimer
from PySide6.QtWidgets import (
    QDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QScrollArea,
    QSpinBox,
    QVBoxLayout,
)

from mp3trackbuilder.config import APP_CONFIG
from mp3trackbuilder.core.settings import SettingsStore
from mp3trackbuilder.settings_keys import (
    FILES_PER_OUTPUT_DIRECTORY_KEY,
    INPUT_COUNT_KEY,
    OUTPUT_COUNT_KEY,
    input_directory_key,
    output_directory_key,
)
from mp3trackbuilder.ui.main_window import MainWindow


def test_main_window_loads_designer_ui(qtbot):
    window = MainWindow()
    qtbot.addWidget(window)

    assert window.windowTitle() == APP_CONFIG.window_title
    assert window.centralWidget() is not None
    assert window.menuBar() is not None
    assert window.statusBar() is not None


def test_main_window_is_left_aligned_and_vertically_centered(qtbot, monkeypatch):
    from mp3trackbuilder.ui import main_window

    monkeypatch.setattr(
        main_window.MainWindow, "_initialize_startup_views", lambda self: None
    )
    window = MainWindow()
    qtbot.addWidget(window)
    window.show()
    qtbot.waitExposed(window)

    screen = window.screen()
    assert screen is not None

    available = screen.availableGeometry()
    frame = window.frameGeometry()

    assert frame.left() == available.left()
    assert abs(frame.center().y() - available.center().y()) <= 1


def test_main_window_spin_boxes_have_expected_initial_values_and_ranges(qtbot):
    window = MainWindow()
    qtbot.addWidget(window)

    spin_box_in = window.findChild(QSpinBox, "spinBox_in")
    spin_box_out = window.findChild(QSpinBox, "spinBox_out")

    assert spin_box_in is not None
    assert spin_box_out is not None

    assert spin_box_in.minimum() == 0
    assert spin_box_in.maximum() == 10
    assert spin_box_in.value() == 1
    assert spin_box_out.minimum() == 0
    assert spin_box_out.maximum() == 10
    assert spin_box_out.value() == 1


def test_input_row_count_tracks_input_spin_box(qtbot):
    window = MainWindow()
    qtbot.addWidget(window)

    spin_box_in = window.findChild(QSpinBox, "spinBox_in")
    assert spin_box_in is not None

    spin_box_in.setValue(3)

    for position in range(1, 4):
        row_layout = window.findChild(QVBoxLayout, f"verticalLayout_in_{position}")
        path_layout = window.findChild(QHBoxLayout, f"horizontalLayout_in_{position}")
        details_layout = window.findChild(
            QHBoxLayout, f"horizontalLayout_details_in_{position}"
        )
        assert row_layout is not None
        assert row_layout.count() == 2
        assert path_layout is not None
        assert details_layout is not None

        label = window.findChild(QLabel, f"label_in_{position}")
        line_edit = window.findChild(QLineEdit, f"lineEdit_in_{position}")
        select_button = window.findChild(
            QPushButton, f"pushButton_select_in_{position}"
        )
        qty_label = window.findChild(QLabel, f"label_qty_in_{position}")
        qty_edit = window.findChild(QLineEdit, f"lineEdit_qty_in_{position}")
        duration_label = window.findChild(QLabel, f"label_dur_in_{position}")
        duration_edit = window.findChild(QLineEdit, f"lineEdit_dur_in_{position}")

        assert label is not None
        assert label.text() == f"Répertoire source {position}"
        assert line_edit is not None
        assert line_edit.placeholderText() == f"Chemin du répertoire source {position}"
        assert select_button is not None
        assert select_button.text() == f"Choisir {position}…"
        assert qty_label is not None
        assert qty_label.text() == "Qty:"
        assert qty_edit is not None
        assert duration_label is not None
        assert duration_label.text() == "Dur:"
        assert duration_edit is not None

    spin_box_in.setValue(2)
    assert window.findChild(QVBoxLayout, "verticalLayout_in_3") is None
    assert window.findChild(QVBoxLayout, "verticalLayout_in_2") is not None

    spin_box_in.setValue(1)
    assert window.findChild(QVBoxLayout, "verticalLayout_in_2") is None
    assert window.findChild(QVBoxLayout, "verticalLayout_in_1") is not None


def test_dynamic_input_rows_preserve_designer_properties(qtbot):
    window = MainWindow()
    qtbot.addWidget(window)

    spin_box_in = window.findChild(QSpinBox, "spinBox_in")
    assert spin_box_in is not None
    spin_box_in.setValue(2)

    template_button = window.findChild(QPushButton, "pushButton_select_in_1")
    dynamic_button = window.findChild(QPushButton, "pushButton_select_in_2")
    template_qty = window.findChild(QLineEdit, "lineEdit_qty_in_1")
    dynamic_qty = window.findChild(QLineEdit, "lineEdit_qty_in_2")
    template_duration = window.findChild(QLineEdit, "lineEdit_dur_in_1")
    dynamic_duration = window.findChild(QLineEdit, "lineEdit_dur_in_2")
    template_row = window.findChild(QVBoxLayout, "verticalLayout_in_1")
    dynamic_row = window.findChild(QVBoxLayout, "verticalLayout_in_2")

    assert template_button is not None
    assert dynamic_button is not None
    assert dynamic_button.font() == template_button.font()
    assert dynamic_button.font().bold()
    assert template_qty is not None
    assert dynamic_qty is not None
    assert dynamic_qty.maximumSize() == template_qty.maximumSize()
    assert template_duration is not None
    assert dynamic_duration is not None
    assert dynamic_duration.maximumSize() == template_duration.maximumSize()

    assert dynamic_qty.text() == template_qty.text() == "?"
    assert dynamic_duration.text() == template_duration.text() == "?"
    template_qty.setText("123")
    template_duration.setText("01:23:45")
    spin_box_in.setValue(3)
    third_qty = window.findChild(QLineEdit, "lineEdit_qty_in_3")
    third_duration = window.findChild(QLineEdit, "lineEdit_dur_in_3")
    assert third_qty is not None
    assert third_duration is not None
    assert third_qty.text() == "?"
    assert third_duration.text() == "?"
    spin_box_in.setValue(2)

    template_qty_label = window.findChild(QLabel, "label_qty_in_1")
    dynamic_qty_label = window.findChild(QLabel, "label_qty_in_2")
    template_duration_label = window.findChild(QLabel, "label_dur_in_1")
    dynamic_duration_label = window.findChild(QLabel, "label_dur_in_2")
    assert template_qty_label is not None
    assert dynamic_qty_label is not None
    assert template_duration_label is not None
    assert dynamic_duration_label is not None

    for template_widget, dynamic_widget in (
        (template_qty_label, dynamic_qty_label),
        (template_qty, dynamic_qty),
        (template_duration_label, dynamic_duration_label),
        (template_duration, dynamic_duration),
    ):
        assert dynamic_widget.font() == template_widget.font()
        assert dynamic_widget.font().italic()

    assert template_row is not None
    assert dynamic_row is not None
    assert dynamic_row.contentsMargins() == template_row.contentsMargins()
    assert dynamic_row.spacing() == template_row.spacing()
    assert dynamic_row.sizeConstraint() == template_row.sizeConstraint()
    template_path = template_row.itemAt(0).layout()
    dynamic_path = dynamic_row.itemAt(0).layout()
    template_details = template_row.itemAt(1).layout()
    dynamic_details = dynamic_row.itemAt(1).layout()
    assert template_path is not None
    assert dynamic_path is not None
    assert template_details is not None
    assert dynamic_details is not None
    assert dynamic_path.contentsMargins() == template_path.contentsMargins()
    assert dynamic_path.spacing() == template_path.spacing()
    assert dynamic_path.sizeConstraint() == template_path.sizeConstraint()
    assert dynamic_details.contentsMargins() == template_details.contentsMargins()
    assert dynamic_details.spacing() == template_details.spacing()
    assert dynamic_details.sizeConstraint() == template_details.sizeConstraint()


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
            line_edit.placeholderText() == f"Chemin du répertoire de sortie {position}"
        )
        assert select_button is not None
        assert select_button.text() == f"Choisir {position}…"

    spin_box_out.setValue(2)
    assert window.findChild(QHBoxLayout, "horizontalLayout_out_3") is None
    assert window.findChild(QHBoxLayout, "horizontalLayout_out_2") is not None

    spin_box_out.setValue(1)
    assert window.findChild(QHBoxLayout, "horizontalLayout_out_2") is None
    assert window.findChild(QHBoxLayout, "horizontalLayout_out_1") is not None


def test_dynamic_output_rows_preserve_designer_properties(qtbot):
    window = MainWindow()
    qtbot.addWidget(window)

    spin_box_out = window.findChild(QSpinBox, "spinBox_out")
    assert spin_box_out is not None
    spin_box_out.setValue(2)

    template_label = window.findChild(QLabel, "label_out_1")
    dynamic_label = window.findChild(QLabel, "label_out_2")
    template_button = window.findChild(QPushButton, "pushButton_select_out_1")
    dynamic_button = window.findChild(QPushButton, "pushButton_select_out_2")
    template_layout = window.findChild(QHBoxLayout, "horizontalLayout_out_1")
    dynamic_layout = window.findChild(QHBoxLayout, "horizontalLayout_out_2")

    assert template_label is not None
    assert dynamic_label is not None
    assert dynamic_label.autoFillBackground() == template_label.autoFillBackground()
    assert dynamic_label.autoFillBackground()
    assert dynamic_label.frameShadow() == template_label.frameShadow()
    assert template_button is not None
    assert dynamic_button is not None
    assert dynamic_button.font() == template_button.font()
    assert dynamic_button.font().bold()
    assert template_layout is not None
    assert dynamic_layout is not None
    assert dynamic_layout.contentsMargins() == template_layout.contentsMargins()
    assert dynamic_layout.spacing() == template_layout.spacing()
    assert dynamic_layout.sizeConstraint() == template_layout.sizeConstraint()


def test_select_button_sets_selected_directory(qtbot, monkeypatch, tmp_path):
    from mp3trackbuilder.ui import main_window

    window = MainWindow()
    qtbot.addWidget(window)
    line_edit = window.findChild(QLineEdit, "lineEdit_in_1")
    button = window.findChild(QPushButton, "pushButton_select_in_1")
    assert line_edit is not None
    assert button is not None

    selected_directory = str(tmp_path)
    monkeypatch.setattr(
        main_window.QFileDialog,
        "getExistingDirectory",
        lambda *args: selected_directory,
    )

    button.click()

    assert line_edit.text() == str(tmp_path.resolve())


def test_select_button_cancel_keeps_existing_directory(qtbot, monkeypatch):
    from mp3trackbuilder.ui import main_window

    window = MainWindow()
    qtbot.addWidget(window)
    line_edit = window.findChild(QLineEdit, "lineEdit_out_1")
    button = window.findChild(QPushButton, "pushButton_select_out_1")
    assert line_edit is not None
    assert button is not None
    line_edit.setText("/existing/directory")

    monkeypatch.setattr(
        main_window.QFileDialog,
        "getExistingDirectory",
        lambda *args: "",
    )

    button.click()

    assert line_edit.text() == "/existing/directory"


def test_duplicate_directory_is_rejected_across_input_and_output_rows(
    qtbot, monkeypatch, tmp_path
):
    from mp3trackbuilder.ui import main_window

    window = MainWindow()
    qtbot.addWidget(window)
    spin_box_in = window.findChild(QSpinBox, "spinBox_in")
    source_line_edit = window.findChild(QLineEdit, "lineEdit_in_1")
    output_line_edit = window.findChild(QLineEdit, "lineEdit_out_1")
    output_button = window.findChild(QPushButton, "pushButton_select_out_1")
    assert spin_box_in is not None
    assert source_line_edit is not None
    assert output_line_edit is not None
    assert output_button is not None

    spin_box_in.setValue(2)
    source_line_edit.setText(str(tmp_path))
    output_line_edit.setText("/previous/output")

    warnings = []
    monkeypatch.setattr(
        main_window.QFileDialog,
        "getExistingDirectory",
        lambda *args: str(tmp_path / "."),
    )
    monkeypatch.setattr(
        main_window.QMessageBox,
        "warning",
        lambda *args: warnings.append(args[2]),
    )

    output_button.click()

    assert output_line_edit.text() == "/previous/output"
    assert len(warnings) == 1
    assert "déjà utilisé" in warnings[0]


def test_duplicate_directory_is_rejected_between_output_and_input_rows(
    qtbot, monkeypatch, tmp_path
):
    from mp3trackbuilder.ui import main_window

    window = MainWindow()
    qtbot.addWidget(window)
    source_line_edit = window.findChild(QLineEdit, "lineEdit_in_1")
    source_button = window.findChild(QPushButton, "pushButton_select_in_1")
    output_line_edit = window.findChild(QLineEdit, "lineEdit_out_1")
    assert source_line_edit is not None
    assert source_button is not None
    assert output_line_edit is not None

    output_line_edit.setText(str(tmp_path))
    source_line_edit.setText("/previous/source")

    warnings = []
    monkeypatch.setattr(
        main_window.QFileDialog,
        "getExistingDirectory",
        lambda *args: str(tmp_path),
    )
    monkeypatch.setattr(
        main_window.QMessageBox,
        "warning",
        lambda *args: warnings.append(args[2]),
    )

    source_button.click()

    assert source_line_edit.text() == "/previous/source"
    assert len(warnings) == 1


def test_dynamic_row_select_button_is_connected(qtbot, monkeypatch, tmp_path):
    from mp3trackbuilder.ui import main_window

    window = MainWindow()
    qtbot.addWidget(window)
    spin_box_out = window.findChild(QSpinBox, "spinBox_out")
    assert spin_box_out is not None
    spin_box_out.setValue(2)

    line_edit = window.findChild(QLineEdit, "lineEdit_out_2")
    button = window.findChild(QPushButton, "pushButton_select_out_2")
    assert line_edit is not None
    assert button is not None

    monkeypatch.setattr(
        main_window.QFileDialog,
        "getExistingDirectory",
        lambda *args: str(tmp_path),
    )

    button.click()

    assert line_edit.text() == str(tmp_path.resolve())


def test_dynamic_input_row_select_button_is_connected(qtbot, monkeypatch, tmp_path):
    from mp3trackbuilder.ui import main_window

    window = MainWindow()
    qtbot.addWidget(window)
    spin_box_in = window.findChild(QSpinBox, "spinBox_in")
    assert spin_box_in is not None
    spin_box_in.setValue(2)

    line_edit = window.findChild(QLineEdit, "lineEdit_in_2")
    button = window.findChild(QPushButton, "pushButton_select_in_2")
    assert line_edit is not None
    assert button is not None

    monkeypatch.setattr(
        main_window.QFileDialog,
        "getExistingDirectory",
        lambda *args: str(tmp_path),
    )

    button.click()

    assert line_edit.text() == str(tmp_path.resolve())


def test_main_window_uses_custom_application_configuration(qtbot):
    config = replace(APP_CONFIG, window_title="Configured title")
    window = MainWindow(config)
    qtbot.addWidget(window)

    assert window.windowTitle() == "Configured title"


def test_forecast_status_counts_recursive_mp3_files_and_updates_live(qtbot, tmp_path):
    window = MainWindow()
    qtbot.addWidget(window)

    spin_box_in = window.findChild(QSpinBox, "spinBox_in")
    spin_box_out = window.findChild(QSpinBox, "spinBox_out")
    spin_box_fpr = window.findChild(QSpinBox, "spinBox_FPR")
    assert spin_box_in is not None
    assert spin_box_out is not None
    assert spin_box_fpr is not None

    source_one = tmp_path / "source_one"
    nested = source_one / "nested"
    nested.mkdir(parents=True)
    (source_one / "one.mp3").write_text("audio")
    (nested / "two.MP3").write_text("audio")
    (nested / "ignored.txt").write_text("not audio")

    source_two = tmp_path / "source_two"
    source_two.mkdir()
    (source_two / "three.mp3").write_text("audio")

    output_directories = [tmp_path / f"output_{index}" for index in range(1, 4)]
    for directory in output_directories:
        directory.mkdir()

    spin_box_in.setValue(2)
    first_input = window.findChild(QLineEdit, "lineEdit_in_1")
    second_input = window.findChild(QLineEdit, "lineEdit_in_2")
    assert first_input is not None
    assert second_input is not None

    first_input.setText(str(source_one))
    second_input.setText(str(source_two))
    spin_box_out.setValue(3)
    for index, directory in enumerate(output_directories, start=1):
        line_edit = window.findChild(QLineEdit, f"lineEdit_out_{index}")
        assert line_edit is not None
        line_edit.setText(str(directory))
    spin_box_fpr.setValue(5)

    assert window.statusBar().currentMessage() == (
        "PREVISION: 2 répertoires d'entrée contenant 3 fichiers à répartir dans "
        "3 répertoires de sortie pour une capacité de 15 fichiers"
    )

    (source_two / "four.mp3").write_text("audio")
    second_input.setText("")
    second_input.setText(str(source_two))
    assert "contenant 4 fichiers" in window.statusBar().currentMessage()

    spin_box_fpr.setValue(7)
    assert window.statusBar().currentMessage().endswith("capacité de 21 fichiers")

    spin_box_out.setValue(2)
    assert "dans 2 répertoires de sortie" in window.statusBar().currentMessage()
    assert window.statusBar().currentMessage().endswith("capacité de 14 fichiers")


def test_forecast_status_counts_only_selected_existing_directories(qtbot, tmp_path):
    window = MainWindow()
    qtbot.addWidget(window)

    spin_box_in = window.findChild(QSpinBox, "spinBox_in")
    spin_box_out = window.findChild(QSpinBox, "spinBox_out")
    spin_box_fpr = window.findChild(QSpinBox, "spinBox_FPR")
    assert spin_box_in is not None
    assert spin_box_out is not None
    assert spin_box_fpr is not None

    valid_source = tmp_path / "valid_source"
    valid_source.mkdir()
    (valid_source / "track.mp3").write_text("audio")

    valid_output = tmp_path / "valid_output"
    valid_output.mkdir()

    spin_box_in.setValue(3)
    spin_box_out.setValue(3)
    source_one = window.findChild(QLineEdit, "lineEdit_in_1")
    source_three = window.findChild(QLineEdit, "lineEdit_in_3")
    output_one = window.findChild(QLineEdit, "lineEdit_out_1")
    output_three = window.findChild(QLineEdit, "lineEdit_out_3")
    assert source_one is not None
    assert source_three is not None
    assert output_one is not None
    assert output_three is not None

    source_one.setText(str(valid_source))
    source_three.setText(str(tmp_path / "missing_source"))
    output_one.setText(str(valid_output))
    output_three.setText(str(tmp_path / "missing_output"))
    spin_box_fpr.setValue(5)

    assert window.statusBar().currentMessage() == (
        "PREVISION: 1 répertoires d'entrée contenant 1 fichiers à répartir dans "
        "1 répertoires de sortie pour une capacité de 5 fichiers"
    )

    source_three.setText(str(valid_source))
    output_three.setText(str(valid_output))
    assert "PREVISION: 2 répertoires d'entrée" in window.statusBar().currentMessage()
    assert "dans 2 répertoires de sortie" in window.statusBar().currentMessage()
    assert window.statusBar().currentMessage().endswith("capacité de 10 fichiers")


def test_forecast_status_bar_has_contrasting_colors(qtbot):
    window = MainWindow()
    qtbot.addWidget(window)

    style_sheet = window.statusBar().styleSheet().lower()

    assert "#263746" in style_sheet
    assert "#ffffff" in style_sheet
    assert "#4c9be8" in style_sheet



def test_non_empty_saved_output_directories_are_checked_when_window_is_shown(
    qtbot, monkeypatch, tmp_path
):
    from mp3trackbuilder.ui import main_window

    output_one = tmp_path / "output_one"
    output_two = tmp_path / "output_two"
    output_one.mkdir()
    output_two.mkdir()
    existing_one = output_one / "keep-one.txt"
    existing_two = output_two / "keep-two.txt"
    existing_one.write_text("one", encoding="utf-8")
    existing_two.write_text("two", encoding="utf-8")

    backend = QSettings(str(tmp_path / "settings.ini"), QSettings.Format.IniFormat)
    settings_store = SettingsStore(APP_CONFIG, backend)
    settings_store.set_value(OUTPUT_COUNT_KEY, 2)
    settings_store.set_value(output_directory_key(1), str(output_one))
    settings_store.set_value(output_directory_key(2), str(output_two))

    confirmations = []

    def reject_confirmation(*args):
        confirmations.append(args)
        return main_window.QMessageBox.StandardButton.No
    monkeypatch.setattr(
        main_window.QMessageBox,
        "question",
        reject_confirmation,

    )

    window = MainWindow(settings_store=settings_store)
    qtbot.addWidget(window)
    window.show()
    qtbot.waitExposed(window)
    qtbot.waitUntil(lambda: len(confirmations) == 1)

    assert "2 répertoires de sortie" in confirmations[0][2]
    assert existing_one.read_text(encoding="utf-8") == "one"
    assert existing_two.read_text(encoding="utf-8") == "two"


def test_new_non_empty_output_directory_is_checked_after_selection(
    qtbot, monkeypatch, tmp_path
):
    from mp3trackbuilder.ui import main_window

    output_directory = tmp_path / "new_output"
    output_directory.mkdir()
    existing_file = output_directory / "keep.txt"
    existing_file.write_text("keep", encoding="utf-8")

    window = MainWindow()
    qtbot.addWidget(window)
    line_edit = window.findChild(QLineEdit, "lineEdit_out_1")
    button = window.findChild(QPushButton, "pushButton_select_out_1")
    assert line_edit is not None
    assert button is not None

    confirmations = []

    def reject_confirmation(*args):
        confirmations.append(args)
        return main_window.QMessageBox.StandardButton.No
    monkeypatch.setattr(
        main_window.QFileDialog,
        "getExistingDirectory",
        lambda *args: str(output_directory),
    )
    monkeypatch.setattr(
        main_window.QMessageBox,
        "question",
        reject_confirmation,

    )

    button.click()

    assert line_edit.text() == str(output_directory.resolve())
    assert len(confirmations) == 1
    assert "1 répertoires de sortie" in confirmations[0][2]
    assert existing_file.read_text(encoding="utf-8") == "keep"


def test_clean_button_cancels_without_deleting_output_contents(
    qtbot, monkeypatch, tmp_path
):
    from mp3trackbuilder.ui import main_window

    window = MainWindow()
    qtbot.addWidget(window)
    output_directory = tmp_path / "output"
    nested_directory = output_directory / "nested"
    nested_directory.mkdir(parents=True)
    output_file = output_directory / "track.mp3"
    nested_file = nested_directory / "nested.mp3"
    output_file.write_text("audio")
    nested_file.write_text("audio")
    line_edit = window.findChild(QLineEdit, "lineEdit_out_1")
    button = window.findChild(QPushButton, "pushButton_clean")
    assert line_edit is not None
    assert button is not None
    line_edit.setText(str(output_directory))

    confirmations = []

    def reject_confirmation(*args):
        confirmations.append(args)
        return main_window.QMessageBox.StandardButton.No

    monkeypatch.setattr(main_window.QMessageBox, "question", reject_confirmation)

    button.click()

    assert len(confirmations) == 1
    assert output_file.exists()
    assert nested_file.exists()


def test_clean_button_removes_output_contents_after_confirmation(
    qtbot, monkeypatch, tmp_path
):
    from mp3trackbuilder.ui import main_window

    window = MainWindow()
    qtbot.addWidget(window)
    output_directory = tmp_path / "output"
    nested_directory = output_directory / "nested"
    nested_directory.mkdir(parents=True)
    (output_directory / "track.mp3").write_text("audio")
    (nested_directory / "nested.mp3").write_text("audio")
    (output_directory / ".hidden").write_text("hidden")
    line_edit = window.findChild(QLineEdit, "lineEdit_out_1")
    button = window.findChild(QPushButton, "pushButton_clean")
    assert line_edit is not None
    assert button is not None
    line_edit.setText(str(output_directory))

    monkeypatch.setattr(
        main_window.QMessageBox,
        "question",
        lambda *args: main_window.QMessageBox.StandardButton.Yes,
    )
    monkeypatch.setattr(main_window.QMessageBox, "information", lambda *args: None)

    button.click()

    assert output_directory.is_dir()
    assert [path.name for path in output_directory.iterdir()] == ["output.lnk"]


def test_global_clean_button_is_disabled_when_output_directories_are_empty_or_absent(
    qtbot, tmp_path
):
    empty_directory = tmp_path / "empty_output"
    empty_directory.mkdir()
    missing_directory = tmp_path / "missing_output"

    backend = QSettings(str(tmp_path / "settings.ini"), QSettings.Format.IniFormat)
    settings_store = SettingsStore(APP_CONFIG, backend)
    settings_store.set_value(OUTPUT_COUNT_KEY, 2)
    settings_store.set_value(output_directory_key(1), str(empty_directory))
    settings_store.set_value(output_directory_key(2), str(missing_directory))

    window = MainWindow(settings_store=settings_store)
    qtbot.addWidget(window)

    clean_button = window.findChild(QPushButton, "pushButton_clean")
    spin_box_out = window.findChild(QSpinBox, "spinBox_out")
    assert clean_button is not None
    assert spin_box_out is not None
    assert not clean_button.isEnabled()

    spin_box_out.setValue(0)
    assert not clean_button.isEnabled()


def test_global_clean_button_is_enabled_for_nonempty_restored_directory(
    qtbot, tmp_path
):
    output_directory = tmp_path / "output"
    output_directory.mkdir()
    (output_directory / "track.mp3").write_text("audio", encoding="utf-8")

    backend = QSettings(str(tmp_path / "settings.ini"), QSettings.Format.IniFormat)
    settings_store = SettingsStore(APP_CONFIG, backend)
    settings_store.set_value(OUTPUT_COUNT_KEY, 1)
    settings_store.set_value(output_directory_key(1), str(output_directory))

    window = MainWindow(settings_store=settings_store)
    qtbot.addWidget(window)

    clean_button = window.findChild(QPushButton, "pushButton_clean")
    assert clean_button is not None
    assert clean_button.isEnabled()


def test_global_clean_button_tracks_added_output_directories(qtbot, tmp_path):
    empty_directory = tmp_path / "empty_output"
    empty_directory.mkdir()
    nonempty_directory = tmp_path / "nonempty_output"
    nonempty_directory.mkdir()
    (nonempty_directory / "track.mp3").write_text("audio", encoding="utf-8")

    window = MainWindow()
    qtbot.addWidget(window)

    clean_button = window.findChild(QPushButton, "pushButton_clean")
    spin_box_out = window.findChild(QSpinBox, "spinBox_out")
    first_output = window.findChild(QLineEdit, "lineEdit_out_1")
    assert clean_button is not None
    assert spin_box_out is not None
    assert first_output is not None
    assert not clean_button.isEnabled()

    first_output.setText(str(empty_directory))
    assert not clean_button.isEnabled()

    first_output.setText(str(nonempty_directory))
    assert clean_button.isEnabled()

    first_output.clear()
    assert not clean_button.isEnabled()

    spin_box_out.setValue(2)
    second_output = window.findChild(QLineEdit, "lineEdit_out_2")
    assert second_output is not None
    second_output.setText(str(nonempty_directory))
    assert clean_button.isEnabled()


def test_main_window_restores_saved_settings_and_directory_rows(qtbot, tmp_path):
    backend = QSettings(str(tmp_path / "settings.ini"), QSettings.Format.IniFormat)
    settings_store = SettingsStore(APP_CONFIG, backend)
    settings_store.set_value(INPUT_COUNT_KEY, 2)
    settings_store.set_value(OUTPUT_COUNT_KEY, 2)
    settings_store.set_value(FILES_PER_OUTPUT_DIRECTORY_KEY, 12)
    settings_store.set_value(input_directory_key(1), "/sources/first")
    settings_store.set_value(input_directory_key(2), "/sources/second")
    settings_store.set_value(output_directory_key(1), "/outputs/first")
    settings_store.set_value(output_directory_key(2), "/outputs/second")

    window = MainWindow(settings_store=settings_store)
    qtbot.addWidget(window)

    assert window.findChild(QSpinBox, "spinBox_in").value() == 2
    assert window.findChild(QSpinBox, "spinBox_out").value() == 2
    assert window.findChild(QSpinBox, "spinBox_FPR").value() == 12
    assert window.findChild(QLineEdit, "lineEdit_in_1").text() == "/sources/first"
    assert window.findChild(QLineEdit, "lineEdit_in_2").text() == "/sources/second"
    assert window.findChild(QLineEdit, "lineEdit_out_1").text() == "/outputs/first"
    assert window.findChild(QLineEdit, "lineEdit_out_2").text() == "/outputs/second"


def test_main_window_ignores_invalid_saved_spin_box_values(qtbot, tmp_path):
    backend = QSettings(str(tmp_path / "settings.ini"), QSettings.Format.IniFormat)
    settings_store = SettingsStore(APP_CONFIG, backend)
    settings_store.set_value(INPUT_COUNT_KEY, "not-a-number")
    settings_store.set_value(OUTPUT_COUNT_KEY, 20)
    settings_store.set_value(FILES_PER_OUTPUT_DIRECTORY_KEY, "invalid")

    window = MainWindow(settings_store=settings_store)
    qtbot.addWidget(window)

    assert window.findChild(QSpinBox, "spinBox_in").value() == 1
    assert window.findChild(QSpinBox, "spinBox_out").value() == 10
    assert window.findChild(QSpinBox, "spinBox_FPR").value() == 0


def test_main_window_saves_changed_settings_and_syncs_on_close(
    qtbot, monkeypatch, tmp_path
):
    backend = QSettings(str(tmp_path / "settings.ini"), QSettings.Format.IniFormat)
    settings_store = SettingsStore(APP_CONFIG, backend)
    sync_calls = []
    monkeypatch.setattr(settings_store, "sync", lambda: sync_calls.append(True))

    window = MainWindow(settings_store=settings_store)
    qtbot.addWidget(window)

    spin_box_in = window.findChild(QSpinBox, "spinBox_in")
    spin_box_out = window.findChild(QSpinBox, "spinBox_out")
    spin_box_fpr = window.findChild(QSpinBox, "spinBox_FPR")
    first_input = window.findChild(QLineEdit, "lineEdit_in_1")
    first_output = window.findChild(QLineEdit, "lineEdit_out_1")
    assert spin_box_in is not None
    assert spin_box_out is not None
    assert spin_box_fpr is not None
    assert first_input is not None
    assert first_output is not None

    spin_box_in.setValue(2)
    second_input = window.findChild(QLineEdit, "lineEdit_in_2")
    assert second_input is not None
    second_input.setText("/sources/second")
    first_input.setText("/sources/first")
    spin_box_out.setValue(2)
    second_output = window.findChild(QLineEdit, "lineEdit_out_2")
    assert second_output is not None
    second_output.setText("/outputs/second")
    first_output.setText("/outputs/first")
    spin_box_fpr.setValue(15)

    assert backend.value(INPUT_COUNT_KEY) == 2
    assert backend.value(OUTPUT_COUNT_KEY) == 2
    assert backend.value(FILES_PER_OUTPUT_DIRECTORY_KEY) == 15
    assert backend.value(input_directory_key(1)) == "/sources/first"
    assert backend.value(input_directory_key(2)) == "/sources/second"
    assert backend.value(output_directory_key(1)) == "/outputs/first"
    assert backend.value(output_directory_key(2)) == "/outputs/second"

    spin_box_out.setValue(1)
    assert not backend.contains(output_directory_key(2))

    window.close()

    assert sync_calls == [True]


def test_go_button_copies_mp3_files_and_displays_distribution_report(
    qtbot, monkeypatch, tmp_path
):
    from mp3trackbuilder import distribution
    from mp3trackbuilder.ui import main_window

    monkeypatch.setattr(
        distribution,
        "read_mp3_duration",
        lambda path: {"rock.mp3": 60.0, "jazz.mp3": 120.0}[
            path.name.split(" - ", 1)[1]
        ],
    )

    window = MainWindow()
    qtbot.addWidget(window)

    source_one = tmp_path / "source_one"
    source_two = tmp_path / "source_two"
    output = tmp_path / "output"
    source_one.mkdir()
    source_two.mkdir()
    output.mkdir()
    (source_one / "rock.mp3").write_text("rock", encoding="utf-8")
    (source_two / "jazz.mp3").write_text("jazz", encoding="utf-8")

    window.findChild(QLineEdit, "lineEdit_in_1").setText(str(source_one))
    window.findChild(QSpinBox, "spinBox_in").setValue(2)
    window.findChild(QLineEdit, "lineEdit_in_2").setText(str(source_two))
    window.findChild(QLineEdit, "lineEdit_out_1").setText(str(output))
    window.findChild(QSpinBox, "spinBox_FPR").setValue(2)

    reports = []

    def execute_report(dialog):
        def close_visible_report():
            screen = dialog.screen()
            reports.append(
                (
                    dialog,
                    dialog.isVisible(),
                    dialog.width(),
                    dialog.height(),
                    screen.availableGeometry(),
                )
            )
            dialog.accept()

        QTimer.singleShot(0, close_visible_report)
        return QDialog.exec(dialog)

    monkeypatch.setattr(
        main_window.DistributionReportDialog,
        "exec",
        execute_report,
    )

    window.findChild(QPushButton, "pushButton_GO").click()

    assert (output / "001 - rock.mp3").read_text(encoding="utf-8") == "rock"
    assert (output / "002 - jazz.mp3").read_text(encoding="utf-8") == "jazz"
    assert len(reports) == 1
    report, was_visible, report_width, report_height, available = reports[0]
    assert was_visible
    assert report._initial_size_adjusted
    assert report_width <= available.width() - 80
    assert report_height <= available.height() - 80
    scroll_area = report.findChild(QScrollArea, "reportScrollArea")
    assert scroll_area is not None
    assert (
        scroll_area.horizontalScrollBarPolicy()
        == Qt.ScrollBarPolicy.ScrollBarAsNeeded
    )
    assert report.findChild(QLabel, "copiedTotal").text() == "2"
    assert report.source_table.rowCount() == 2
    assert (
        report.source_table.height()
        == report.source_table.horizontalHeader().sizeHint().height()
        + sum(
            report.source_table.rowHeight(row)
            for row in range(report.source_table.rowCount())
        )
        + 2 * report.source_table.frameWidth()
        + 2
    )
    assert report.source_table.minimumHeight() == report.source_table.maximumHeight()
    assert report.source_table.item(0, 1).text() == "1"
    assert report.source_table.item(0, 2).text() == "1"
    assert report.source_table.item(0, 3).text() == "00:01:00"
    assert report.source_table.item(1, 3).text() == "00:02:00"
    assert report.destination_table.rowCount() == 1
    assert (
        report.destination_table.height()
        == report.destination_table.horizontalHeader().sizeHint().height()
        + sum(
            report.destination_table.rowHeight(row)
            for row in range(report.destination_table.rowCount())
        )
        + 2 * report.destination_table.frameWidth()
        + 2
    )
    assert (
        report.destination_table.minimumHeight()
        == report.destination_table.maximumHeight()
    )
    assert report.destination_table.item(0, 0).text() == str(output.resolve())
    assert report.destination_table.item(0, 1).text() == "2"
    assert report.destination_table.item(0, 2).text() == "00:03:00"
    assert report.findChild(QLabel, "distributionStatusLabel").property("status") == (
        "success"
    )


def test_go_button_refuses_all_distribution_when_any_output_is_not_empty(
    qtbot, monkeypatch, tmp_path
):
    from mp3trackbuilder.ui import main_window

    window = MainWindow()
    qtbot.addWidget(window)

    source = tmp_path / "source"
    output_one = tmp_path / "output_one"
    output_two = tmp_path / "output_two"
    source.mkdir()
    output_one.mkdir()
    output_two.mkdir()
    source_file = source / "track.mp3"
    source_file.write_text("audio", encoding="utf-8")
    existing = output_two / "keep.txt"
    existing.write_text("keep", encoding="utf-8")

    window.findChild(QLineEdit, "lineEdit_in_1").setText(str(source))
    window.findChild(QSpinBox, "spinBox_out").setValue(2)
    window.findChild(QLineEdit, "lineEdit_out_1").setText(str(output_one))
    window.findChild(QLineEdit, "lineEdit_out_2").setText(str(output_two))
    window.findChild(QSpinBox, "spinBox_FPR").setValue(1)

    warnings = []
    monkeypatch.setattr(
        main_window.QMessageBox,
        "warning",
        lambda *args: warnings.append(args[2]),
    )

    window.findChild(QPushButton, "pushButton_GO").click()

    assert source_file.exists()
    assert [path.name for path in output_one.iterdir()] == ["output_one.lnk"]
    assert existing.read_text(encoding="utf-8") == "keep"
    assert len(warnings) == 1
    assert "n'est pas vide" in warnings[0]


def test_go_button_reports_capacity_excess_and_exhausted_sources(
    qtbot, monkeypatch, tmp_path
):
    from mp3trackbuilder.ui import main_window

    window = MainWindow()
    qtbot.addWidget(window)

    source_one = tmp_path / "source_one"
    source_two = tmp_path / "source_two"
    output = tmp_path / "output"
    source_one.mkdir()
    source_two.mkdir()
    output.mkdir()
    (source_one / "one.mp3").write_text("one", encoding="utf-8")
    (source_two / "one.mp3").write_text("one", encoding="utf-8")
    (source_two / "two.mp3").write_text("two", encoding="utf-8")

    window.findChild(QLineEdit, "lineEdit_in_1").setText(str(source_one))
    window.findChild(QSpinBox, "spinBox_in").setValue(2)
    window.findChild(QLineEdit, "lineEdit_in_2").setText(str(source_two))
    window.findChild(QLineEdit, "lineEdit_out_1").setText(str(output))
    window.findChild(QSpinBox, "spinBox_FPR").setValue(1)

    reports = []
    monkeypatch.setattr(
        main_window.DistributionReportDialog,
        "exec",
        lambda dialog: reports.append(dialog),
    )

    window.findChild(QPushButton, "pushButton_GO").click()

    assert len(reports) == 1
    report = reports[0]
    assert report.findChild(QLabel, "copiedTotal").text() == "1"
    assert report.findChild(QLabel, "excessTotal").text() == "2"
    assert report.findChild(QLabel, "distributionStatusLabel").property("status") == (
        "warning"
    )
    assert report.exhausted_list is not None
    assert report.exhausted_list.minimumHeight() == (
        report.exhausted_list.maximumHeight()
    )
    assert report.exhausted_list.height() == (
        sum(
            max(
                report.exhausted_list.sizeHintForRow(row),
                report.exhausted_list.fontMetrics().height() + 4,
            )
            for row in range(report.exhausted_list.count())
        )
        + 2 * report.exhausted_list.frameWidth()
        + 2
    )


def test_go_button_compacts_copy_error_details(qtbot, monkeypatch, tmp_path):
    from mp3trackbuilder import distribution
    from mp3trackbuilder.ui import main_window

    window = MainWindow()
    qtbot.addWidget(window)

    source = tmp_path / "source"
    output = tmp_path / "output"
    source.mkdir()
    output.mkdir()
    (source / "track.mp3").write_text("audio", encoding="utf-8")

    window.findChild(QLineEdit, "lineEdit_in_1").setText(str(source))
    window.findChild(QLineEdit, "lineEdit_out_1").setText(str(output))
    window.findChild(QSpinBox, "spinBox_FPR").setValue(1)

    def fail_copy(*args):
        raise PermissionError("permission denied")

    monkeypatch.setattr(distribution, "_copy_without_overwrite", fail_copy)

    reports = []
    monkeypatch.setattr(
        main_window.DistributionReportDialog,
        "exec",
        lambda dialog: reports.append(dialog),
    )

    window.findChild(QPushButton, "pushButton_GO").click()

    assert len(reports) == 1
    report = reports[0]
    assert report.copy_errors_view is not None
    assert report.copy_errors_view.toPlainText()
    assert report.copy_errors_view.minimumHeight() == (
        report.copy_errors_view.maximumHeight()
    )
    assert report.copy_errors_view.height() == (
        report.copy_errors_view.document().blockCount()
        * report.copy_errors_view.fontMetrics().lineSpacing()
        + int(2 * report.copy_errors_view.document().documentMargin())
        + 2 * report.copy_errors_view.frameWidth()
        + 4
    )
    assert report.findChild(QLabel, "failedFilesLabel") is not None


def test_input_indicators_update_when_source_path_changes(qtbot, monkeypatch, tmp_path):
    from mp3trackbuilder import mp3_analysis
    from mp3trackbuilder.ui import main_window

    source = tmp_path / "source"
    source.mkdir()
    analysis_calls = []

    def fake_analysis(directory):
        analysis_calls.append(directory)
        return mp3_analysis.Mp3AnalysisResult(
            file_count=4,
            duration_seconds=3661.4,
            unreadable_count=2,
        )

    monkeypatch.setattr(main_window, "analyze_mp3_directory", fake_analysis)

    window = MainWindow()
    qtbot.addWidget(window)
    source_line_edit = window.findChild(QLineEdit, "lineEdit_in_1")
    qty_edit = window.findChild(QLineEdit, "lineEdit_qty_in_1")
    duration_edit = window.findChild(QLineEdit, "lineEdit_dur_in_1")
    assert source_line_edit is not None
    assert qty_edit is not None
    assert duration_edit is not None

    source_line_edit.setText(str(source))

    assert analysis_calls == [source]
    assert qty_edit.text() == "4"
    assert duration_edit.text() == "01:01:01 (+2 ill.)"
    assert "2 fichier(s)" in duration_edit.toolTip()
    assert "partielle" in duration_edit.toolTip()


def test_input_indicators_are_recalculated_after_settings_restoration(
    qtbot, monkeypatch, tmp_path
):
    from mp3trackbuilder import mp3_analysis
    from mp3trackbuilder.ui import main_window

    source = tmp_path / "restored_source"
    source.mkdir()
    backend = QSettings(str(tmp_path / "settings.ini"), QSettings.Format.IniFormat)
    settings_store = SettingsStore(APP_CONFIG, backend)
    settings_store.set_value(INPUT_COUNT_KEY, 1)
    settings_store.set_value(input_directory_key(1), str(source))

    analysis_calls = []

    def fake_analysis(directory):
        analysis_calls.append(directory)
        return mp3_analysis.Mp3AnalysisResult(
            file_count=3,
            duration_seconds=120,
            unreadable_count=0,
        )

    monkeypatch.setattr(main_window, "analyze_mp3_directory", fake_analysis)

    window = MainWindow(settings_store=settings_store)
    qtbot.addWidget(window)

    qty_edit = window.findChild(QLineEdit, "lineEdit_qty_in_1")
    duration_edit = window.findChild(QLineEdit, "lineEdit_dur_in_1")
    assert qty_edit is not None
    assert duration_edit is not None
    assert analysis_calls == [source]
    assert qty_edit.text() == "3"
    assert duration_edit.text() == "00:02:00"


def test_missing_directories_restored_from_settings_are_highlighted(
    qtbot, tmp_path
):
    missing_source = tmp_path / "missing_source"
    missing_output = tmp_path / "missing_output"
    backend = QSettings(str(tmp_path / "settings.ini"), QSettings.Format.IniFormat)
    settings_store = SettingsStore(APP_CONFIG, backend)
    settings_store.set_value(INPUT_COUNT_KEY, 1)
    settings_store.set_value(OUTPUT_COUNT_KEY, 1)
    settings_store.set_value(input_directory_key(1), str(missing_source))
    settings_store.set_value(output_directory_key(1), str(missing_output))

    window = MainWindow(settings_store=settings_store)
    qtbot.addWidget(window)

    source_edit = window.findChild(QLineEdit, "lineEdit_in_1")
    qty_edit = window.findChild(QLineEdit, "lineEdit_qty_in_1")
    duration_edit = window.findChild(QLineEdit, "lineEdit_dur_in_1")
    output_edit = window.findChild(QLineEdit, "lineEdit_out_1")
    assert source_edit is not None
    assert qty_edit is not None
    assert duration_edit is not None
    assert output_edit is not None

    assert source_edit.text() == str(missing_source)
    assert source_edit.styleSheet()
    assert qty_edit.text() == "?"
    assert qty_edit.styleSheet()
    assert duration_edit.text() == "?"
    assert duration_edit.styleSheet()
    assert output_edit.text() == str(missing_output)
    assert output_edit.styleSheet()

    clean_input_button = window.findChild(QPushButton, "pushButton_cleanIN")
    clean_output_button = window.findChild(QPushButton, "pushButton_cleanOUT")
    assert clean_input_button is not None
    assert clean_output_button is not None
    assert clean_input_button.isEnabled()
    assert clean_output_button.isEnabled()


def test_clean_input_button_keeps_only_existing_directories_and_rebuilds_rows(
    qtbot, tmp_path
):
    valid_one = tmp_path / "valid_one"
    valid_two = tmp_path / "valid_two"
    valid_one.mkdir()
    valid_two.mkdir()
    missing_one = tmp_path / "missing_one"
    missing_two = tmp_path / "missing_two"

    backend = QSettings(str(tmp_path / "settings.ini"), QSettings.Format.IniFormat)
    settings_store = SettingsStore(APP_CONFIG, backend)
    settings_store.set_value(INPUT_COUNT_KEY, 4)
    for position, directory in enumerate(
        (valid_one, missing_one, valid_two, missing_two), start=1
    ):
        settings_store.set_value(input_directory_key(position), str(directory))

    window = MainWindow(settings_store=settings_store)
    qtbot.addWidget(window)

    spin_box_in = window.findChild(QSpinBox, "spinBox_in")
    clean_button = window.findChild(QPushButton, "pushButton_cleanIN")
    assert spin_box_in is not None
    assert clean_button is not None
    assert spin_box_in.value() == 4
    assert clean_button.isEnabled()

    clean_button.click()

    assert spin_box_in.value() == 2
    assert window.findChild(QLineEdit, "lineEdit_in_1").text() == str(valid_one)
    assert window.findChild(QLineEdit, "lineEdit_in_2").text() == str(valid_two)
    assert not clean_button.isEnabled()
    assert settings_store.value(INPUT_COUNT_KEY) == 2
    assert settings_store.value(input_directory_key(1)) == str(valid_one)
    assert settings_store.value(input_directory_key(2)) == str(valid_two)
    qtbot.waitUntil(
        lambda: window.findChild(QVBoxLayout, "verticalLayout_in_3") is None
    )


def test_clean_input_button_supports_zero_valid_directories(qtbot, tmp_path):
    missing_one = tmp_path / "missing_one"
    missing_two = tmp_path / "missing_two"
    backend = QSettings(str(tmp_path / "settings.ini"), QSettings.Format.IniFormat)
    settings_store = SettingsStore(APP_CONFIG, backend)
    settings_store.set_value(INPUT_COUNT_KEY, 2)
    settings_store.set_value(input_directory_key(1), str(missing_one))
    settings_store.set_value(input_directory_key(2), str(missing_two))

    window = MainWindow(settings_store=settings_store)
    qtbot.addWidget(window)

    spin_box_in = window.findChild(QSpinBox, "spinBox_in")
    clean_button = window.findChild(QPushButton, "pushButton_cleanIN")
    assert spin_box_in is not None
    assert clean_button is not None
    assert clean_button.isEnabled()

    clean_button.click()

    assert spin_box_in.value() == 0
    assert window._input_rows == []
    assert settings_store.value(INPUT_COUNT_KEY) == 0
    assert not clean_button.isEnabled()

    spin_box_in.setValue(1)
    restored_line_edit = window.findChild(QLineEdit, "lineEdit_in_1")
    assert restored_line_edit is not None
    assert restored_line_edit.text() == ""


def test_clean_output_button_keeps_only_existing_directories_and_rebuilds_rows(
    qtbot, tmp_path
):
    valid_one = tmp_path / "valid_one"
    valid_two = tmp_path / "valid_two"
    valid_one.mkdir()
    valid_two.mkdir()
    missing_one = tmp_path / "missing_one"
    missing_two = tmp_path / "missing_two"

    backend = QSettings(str(tmp_path / "settings.ini"), QSettings.Format.IniFormat)
    settings_store = SettingsStore(APP_CONFIG, backend)
    settings_store.set_value(OUTPUT_COUNT_KEY, 4)
    for position, directory in enumerate(
        (valid_one, missing_one, valid_two, missing_two), start=1
    ):
        settings_store.set_value(output_directory_key(position), str(directory))

    window = MainWindow(settings_store=settings_store)
    qtbot.addWidget(window)

    spin_box_out = window.findChild(QSpinBox, "spinBox_out")
    clean_button = window.findChild(QPushButton, "pushButton_cleanOUT")
    assert spin_box_out is not None
    assert clean_button is not None
    assert spin_box_out.value() == 4
    assert clean_button.isEnabled()

    clean_button.click()

    assert spin_box_out.value() == 2
    assert window.findChild(QLineEdit, "lineEdit_out_1").text() == str(valid_one)
    assert window.findChild(QLineEdit, "lineEdit_out_2").text() == str(valid_two)
    assert not clean_button.isEnabled()
    assert settings_store.value(OUTPUT_COUNT_KEY) == 2
    assert settings_store.value(output_directory_key(1)) == str(valid_one)
    assert settings_store.value(output_directory_key(2)) == str(valid_two)
    qtbot.waitUntil(
        lambda: window.findChild(QHBoxLayout, "horizontalLayout_out_3") is None
    )


def test_clean_output_button_supports_zero_valid_directories(qtbot, tmp_path):
    missing_one = tmp_path / "missing_one"
    missing_two = tmp_path / "missing_two"
    backend = QSettings(str(tmp_path / "settings.ini"), QSettings.Format.IniFormat)
    settings_store = SettingsStore(APP_CONFIG, backend)
    settings_store.set_value(OUTPUT_COUNT_KEY, 2)
    settings_store.set_value(output_directory_key(1), str(missing_one))
    settings_store.set_value(output_directory_key(2), str(missing_two))

    window = MainWindow(settings_store=settings_store)
    qtbot.addWidget(window)

    spin_box_out = window.findChild(QSpinBox, "spinBox_out")
    clean_button = window.findChild(QPushButton, "pushButton_cleanOUT")
    assert spin_box_out is not None
    assert clean_button is not None
    assert clean_button.isEnabled()

    clean_button.click()

    assert spin_box_out.value() == 0
    assert window._output_rows == []
    assert settings_store.value(OUTPUT_COUNT_KEY) == 0
    assert not clean_button.isEnabled()

    spin_box_out.setValue(1)
    restored_line_edit = window.findChild(QLineEdit, "lineEdit_out_1")
    assert restored_line_edit is not None
    assert restored_line_edit.text() == ""


def test_distribution_report_lists_all_warning_reasons(qtbot, tmp_path):
    from mp3trackbuilder.distribution import DistributionResult, SourceProgress
    from mp3trackbuilder.ui.distribution_report_dialog import DistributionReportDialog

    source = tmp_path / "source"
    result = DistributionResult(
        sources=[
            SourceProgress(
                directory=source,
                available=3,
                unreadable_duration_count=1,
            )
        ],
        excess_total=2,
        exhausted_sources=[source],
        copy_errors=["copy failed"],
        output_unreadable_duration_counts=[1],
    )

    dialog = DistributionReportDialog(result)
    qtbot.addWidget(dialog)

    status_label = dialog.findChild(QLabel, "distributionStatusLabel")
    assert status_label is not None
    assert status_label.text() == (
        "Distribution terminée avec points à signaler "
        "(fichiers excédentaires, sources épuisées prématurément, "
        "erreurs de copie, durées illisibles dans les sources, "
        "durées illisibles dans les destinations)"
    )
    assert status_label.property("status") == "warning"


def test_distribution_report_lists_only_the_present_warning_reasons(qtbot, tmp_path):
    from mp3trackbuilder.distribution import DistributionResult, SourceProgress
    from mp3trackbuilder.ui.distribution_report_dialog import DistributionReportDialog

    result = DistributionResult(
        sources=[SourceProgress(directory=tmp_path / "source", available=1)],
        copy_errors=["copy failed"],
    )

    dialog = DistributionReportDialog(result)
    qtbot.addWidget(dialog)

    status_label = dialog.findChild(QLabel, "distributionStatusLabel")
    assert status_label is not None
    assert status_label.text() == (
        "Distribution terminée avec points à signaler (erreurs de copie)"
    )


def test_reference_directory_button_selects_directory_and_enables_creation(
    qtbot, monkeypatch, tmp_path
):
    from mp3trackbuilder.ui import main_window

    reference_directory = tmp_path / "reference"
    reference_directory.mkdir()
    window = MainWindow()
    qtbot.addWidget(window)

    name_edit = window.findChild(QLineEdit, "lineEdit")
    select_button = window.findChild(QPushButton, "pushButtonSelRef")
    create_button = window.findChild(QPushButton, "pushButton_create")
    create_select_button = window.findChild(QPushButton, "pushButton_createselect")
    target_edit = window.findChild(QLineEdit, "lineEdit_foldertarget")
    assert name_edit is not None
    assert select_button is not None
    assert create_button is not None
    assert create_select_button is not None
    assert target_edit is not None

    assert name_edit.text() == ""
    assert name_edit.styleSheet() == ""
    assert not create_button.isEnabled()
    assert not create_select_button.isEnabled()

    name_edit.setText("Album")
    assert not create_button.isEnabled()
    assert not create_select_button.isEnabled()

    window.statusBar().showMessage("Message à conserver")
    monkeypatch.setattr(
        main_window.QFileDialog,
        "getExistingDirectory",
        lambda *args: str(reference_directory),
    )

    select_button.click()

    assert window._reference_directory == reference_directory.resolve()
    assert target_edit.text() == str(reference_directory.resolve())
    assert window.statusBar().currentMessage() == "Message à conserver"
    assert create_button.isEnabled()
    assert create_select_button.isEnabled()


def test_folder_name_validation_rejects_invalid_windows_names(qtbot):
    window = MainWindow()
    qtbot.addWidget(window)

    name_edit = window.findChild(QLineEdit, "lineEdit")
    create_button = window.findChild(QPushButton, "pushButton_create")
    create_select_button = window.findChild(QPushButton, "pushButton_createselect")
    assert name_edit is not None
    assert create_button is not None
    assert create_select_button is not None

    # Both actions share the same initial state and every subsequent transition.
    assert create_button.isEnabled() == create_select_button.isEnabled()

    invalid_names = ("", ".", "..", "bad/name", "bad\\\\name", "bad?", "CON", "name.")
    for invalid_name in invalid_names:
        name_edit.setText(invalid_name)
        assert not name_edit.property("valid")
        assert not create_button.isEnabled()
        assert not create_select_button.isEnabled()

    name_edit.setText("Album_")
    assert name_edit.property("valid")
    assert not create_button.isEnabled()
    assert not create_select_button.isEnabled()


def test_create_button_creates_numbered_output_folders(
    qtbot, monkeypatch, tmp_path
):
    from mp3trackbuilder.ui import main_window

    reference_directory = tmp_path / "reference"
    reference_directory.mkdir()
    window = MainWindow()
    qtbot.addWidget(window)

    window._reference_directory = reference_directory
    name_edit = window.findChild(QLineEdit, "lineEdit")
    count_spin_box = window.findChild(QSpinBox, "spinBox_FOLD")
    create_button = window.findChild(QPushButton, "pushButton_create")
    assert name_edit is not None
    assert count_spin_box is not None
    assert create_button is not None

    name_edit.setText("Album")
    count_spin_box.setValue(3)
    window._update_folder_name_validity()
    information_messages = []
    monkeypatch.setattr(
        main_window.QMessageBox,
        "information",
        lambda *args: information_messages.append(args[2]),
    )

    create_button.click()

    assert sorted(path.name for path in reference_directory.iterdir()) == [
        "Album001",
        "Album002",
        "Album003",
    ]
    assert len(information_messages) == 1
    assert "3 répertoire(s) créé(s)" in information_messages[0]


def test_create_button_does_not_create_any_folder_when_a_name_collides(
    qtbot, monkeypatch, tmp_path
):
    from mp3trackbuilder.ui import main_window

    reference_directory = tmp_path / "reference"
    reference_directory.mkdir()
    existing_directory = reference_directory / "Album002"
    existing_directory.mkdir()
    window = MainWindow()
    qtbot.addWidget(window)

    window._reference_directory = reference_directory
    name_edit = window.findChild(QLineEdit, "lineEdit")
    count_spin_box = window.findChild(QSpinBox, "spinBox_FOLD")
    create_button = window.findChild(QPushButton, "pushButton_create")
    assert name_edit is not None
    assert count_spin_box is not None
    assert create_button is not None

    name_edit.setText("Album")
    count_spin_box.setValue(3)
    window._update_folder_name_validity()
    warnings = []
    monkeypatch.setattr(
        main_window.QMessageBox,
        "warning",
        lambda *args: warnings.append(args[2]),
    )

    create_button.click()

    assert list(reference_directory.iterdir()) == [existing_directory]
    assert len(warnings) == 1
    assert "Album002" in warnings[0]
    assert "Aucun répertoire n'a été créé" in warnings[0]


def test_reference_directory_selection_can_be_cancelled(qtbot, monkeypatch, tmp_path):
    from mp3trackbuilder.ui import main_window

    window = MainWindow()
    qtbot.addWidget(window)
    select_button = window.findChild(QPushButton, "pushButtonSelRef")
    assert select_button is not None

    monkeypatch.setattr(
        main_window.QFileDialog, "getExistingDirectory", lambda *args: ""
    )

    previous_directory = tmp_path / "previous"
    previous_directory.mkdir()
    window._reference_directory = previous_directory.resolve()
    target_edit = window.findChild(QLineEdit, "lineEdit_foldertarget")
    assert target_edit is not None
    target_edit.setText(str(previous_directory.resolve()))

    select_button.click()

    assert window._reference_directory == previous_directory.resolve()
    assert target_edit.text() == str(previous_directory.resolve())


def test_startup_shows_compact_non_destructive_distribution_preview(
    qtbot, monkeypatch, tmp_path
):
    from mp3trackbuilder import distribution

    source = tmp_path / "source"
    output = tmp_path / "output"
    source.mkdir()
    output.mkdir()
    (source / "track.mp3").write_text("audio", encoding="utf-8")
    monkeypatch.setattr(distribution, "read_mp3_duration", lambda _path: 45.0)

    settings_backend = QSettings(
        str(tmp_path / "settings.ini"), QSettings.Format.IniFormat
    )
    settings_store = SettingsStore(APP_CONFIG, settings_backend)
    window = MainWindow(settings_store=settings_store)
    qtbot.addWidget(window)
    source_edit = window.findChild(QLineEdit, "lineEdit_in_1")
    output_edit = window.findChild(QLineEdit, "lineEdit_out_1")
    assert source_edit is not None
    assert output_edit is not None
    capacity_spin_box = window.findChild(QSpinBox, "spinBox_FPR")
    assert capacity_spin_box is not None
    capacity_spin_box.setValue(1)
    source_edit.setText(str(source))
    output_edit.setText(str(output))

    window.show()
    qtbot.waitUntil(
        lambda: hasattr(window, "_compact_preview_dialog")
        and window._compact_preview_dialog.isVisible()
    )

    report = window._compact_preview_dialog
    assert report.source_table.item(0, 0) is not None, report.summary_label.text()
    assert report.source_table.item(0, 0).text() == "source"
    assert report.destination_table.item(0, 0).text() == "output"
    assert report.summary_label.text().startswith("1 prévus")
    assert [path.name for path in output.iterdir()] == ["output.lnk"]
    assert report.isModal() is False
    assert abs(
        report.frameGeometry().left() - window.frameGeometry().right() - 1
    ) <= 2

    report.close()
    window.close()


def test_global_clean_button_is_enabled_after_distribution(qtbot, monkeypatch, tmp_path):
    from mp3trackbuilder import distribution
    from mp3trackbuilder.ui import main_window

    source = tmp_path / "source"
    output = tmp_path / "output"
    source.mkdir()
    output.mkdir()
    (source / "track.mp3").write_bytes(b"fake mp3")

    window = MainWindow()
    qtbot.addWidget(window)

    source_edit = window.findChild(QLineEdit, "lineEdit_in_1")
    output_edit = window.findChild(QLineEdit, "lineEdit_out_1")
    go_button = window.findChild(QPushButton, "pushButton_GO")
    clean_button = window.findChild(QPushButton, "pushButton_clean")
    assert source_edit is not None
    assert output_edit is not None
    assert go_button is not None
    assert clean_button is not None

    source_edit.setText(str(source))
    output_edit.setText(str(output))
    window.findChild(QSpinBox, "spinBox_FPR").setValue(1)
    assert not clean_button.isEnabled()

    monkeypatch.setattr(distribution, "read_mp3_duration", lambda _path: 10.0)
    monkeypatch.setattr(
        main_window.DistributionReportDialog, "exec", lambda _dialog: 0
    )

    go_button.click()

    assert (output / "001 - track.mp3").is_file()
    assert clean_button.isEnabled()

def test_create_and_select_button_rebuilds_output_rows_with_created_folders(
    qtbot, monkeypatch, tmp_path
):
    from mp3trackbuilder.ui import main_window

    reference_directory = tmp_path / "reference"
    reference_directory.mkdir()
    previous_outputs = [tmp_path / "old-one", tmp_path / "old-two"]
    for directory in previous_outputs:
        directory.mkdir()

    window = MainWindow()
    qtbot.addWidget(window)
    window._reference_directory = reference_directory

    name_edit = window.findChild(QLineEdit, "lineEdit")
    folder_count = window.findChild(QSpinBox, "spinBox_FOLD")
    output_count = window.findChild(QSpinBox, "spinBox_out")
    create_select_button = window.findChild(QPushButton, "pushButton_createselect")
    assert name_edit is not None
    assert folder_count is not None
    assert output_count is not None
    assert create_select_button is not None

    output_count.setValue(len(previous_outputs))
    for position, directory in enumerate(previous_outputs, start=1):
        output_edit = window.findChild(QLineEdit, f"lineEdit_out_{position}")
        assert output_edit is not None
        output_edit.setText(str(directory))

    name_edit.setText("Album")
    folder_count.setValue(3)
    window._update_folder_name_validity()
    monkeypatch.setattr(main_window.QMessageBox, "information", lambda *args: None)

    create_select_button.click()

    created_directories = [
        reference_directory / f"Album{number:03d}" for number in range(1, 4)
    ]
    assert all(directory.is_dir() for directory in created_directories)
    assert output_count.value() == 3
    assert len(window._output_rows) == 3
    assert [
        window.findChild(QLineEdit, f"lineEdit_out_{position}").text()
        for position in range(1, 4)
    ] == [str(directory) for directory in created_directories]


def test_create_and_select_button_keeps_output_rows_when_creation_fails(
    qtbot, monkeypatch, tmp_path
):
    from mp3trackbuilder.ui import main_window

    reference_directory = tmp_path / "reference"
    reference_directory.mkdir()
    (reference_directory / "Album002").mkdir()
    previous_output = tmp_path / "previous-output"
    previous_output.mkdir()

    window = MainWindow()
    qtbot.addWidget(window)
    window._reference_directory = reference_directory

    name_edit = window.findChild(QLineEdit, "lineEdit")
    folder_count = window.findChild(QSpinBox, "spinBox_FOLD")
    output_count = window.findChild(QSpinBox, "spinBox_out")
    create_select_button = window.findChild(QPushButton, "pushButton_createselect")
    assert name_edit is not None
    assert folder_count is not None
    assert output_count is not None
    assert create_select_button is not None

    output_count.setValue(1)
    output_edit = window.findChild(QLineEdit, "lineEdit_out_1")
    assert output_edit is not None
    output_edit.setText(str(previous_output))
    name_edit.setText("Album")
    folder_count.setValue(3)
    warnings = []
    monkeypatch.setattr(
        main_window.QMessageBox, "warning", lambda *args: warnings.append(args[2])
    )

    create_select_button.click()

    assert len(warnings) == 1
    assert output_count.value() == 1
    assert len(window._output_rows) == 1
    assert output_edit.text() == str(previous_output)
    assert not (reference_directory / "Album001").exists()


def test_startup_restores_reference_directory_from_first_output_directory(
    qtbot, tmp_path
):
    reference_directory = tmp_path / "restored_reference"
    output_directory = reference_directory / "Album001"
    output_directory.mkdir(parents=True)
    another_output = tmp_path / "other_parent" / "Album002"
    another_output.mkdir(parents=True)

    backend = QSettings(str(tmp_path / "settings.ini"), QSettings.Format.IniFormat)
    settings_store = SettingsStore(APP_CONFIG, backend)
    settings_store.set_value(OUTPUT_COUNT_KEY, 3)
    settings_store.set_value(output_directory_key(1), "")
    settings_store.set_value(output_directory_key(2), str(output_directory))
    settings_store.set_value(output_directory_key(3), str(another_output))

    window = MainWindow(settings_store=settings_store)
    qtbot.addWidget(window)

    target_edit = window.findChild(QLineEdit, "lineEdit_foldertarget")
    name_edit = window.findChild(QLineEdit, "lineEdit")
    create_button = window.findChild(QPushButton, "pushButton_create")
    assert target_edit is not None
    assert name_edit is not None
    assert create_button is not None

    assert window._reference_directory == reference_directory
    assert target_edit.text() == str(reference_directory)
    name_edit.setText("Album")
    assert create_button.isEnabled()


def test_startup_keeps_reference_directory_empty_without_output_paths(qtbot):
    window = MainWindow()
    qtbot.addWidget(window)

    target_edit = window.findChild(QLineEdit, "lineEdit_foldertarget")
    assert target_edit is not None
    assert window._reference_directory is None
    assert target_edit.text() == ""

