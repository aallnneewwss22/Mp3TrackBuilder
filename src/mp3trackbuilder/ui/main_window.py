"""Main window implementation for Mp3TrackBuilder."""

from pathlib import Path

from PySide6.QtCore import QFile, QIODevice
from PySide6.QtUiTools import QUiLoader
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
)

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

        self._input_rows_layout = self.findChild(QVBoxLayout, "verticalLayoutIN")
        first_input_layout = self.findChild(QHBoxLayout, "horizontalLayout_2")
        spin_box_in = self.findChild(QSpinBox, "spinBox_in")

        if (
            self._input_rows_layout is None
            or first_input_layout is None
            or spin_box_in is None
        ):
            raise RuntimeError("The input rows UI is incomplete.")

        first_input_layout.setObjectName("horizontalLayout_in_1")
        self._input_rows: list[QHBoxLayout] = [first_input_layout]
        self._configure_input_row(first_input_layout, 1)
        spin_box_in.valueChanged.connect(self._sync_input_rows)
        self._sync_input_rows(spin_box_in.value())

        self._output_rows_layout = self.findChild(QVBoxLayout, "verticalLayoutOUT")
        first_output_layout = self.findChild(QHBoxLayout, "horizontalLayout_3")
        spin_box_out = self.findChild(QSpinBox, "spinBox_out")

        if (
            self._output_rows_layout is None
            or first_output_layout is None
            or spin_box_out is None
        ):
            raise RuntimeError("The output rows UI is incomplete.")

        first_output_layout.setObjectName("horizontalLayout_out_1")
        self._output_rows: list[QHBoxLayout] = [first_output_layout]
        self._configure_output_row(first_output_layout, 1)
        spin_box_out.valueChanged.connect(self._sync_output_rows)
        self._sync_output_rows(spin_box_out.value())

    def _configure_input_row(self, row_layout: QHBoxLayout, position: int) -> None:
        label = row_layout.itemAt(0).widget()
        line_edit = row_layout.itemAt(1).widget()
        select_button = row_layout.itemAt(2).widget()

        label.setObjectName(f"label_in_{position}")
        label.setText(f"Répertoire source {position}")
        line_edit.setObjectName(f"lineEdit_in_{position}")
        line_edit.setPlaceholderText(f"Chemin du répertoire source {position}")
        select_button.setObjectName(f"pushButton_select_in_{position}")
        select_button.setText(f"Choisir {position}…")

    def _create_input_row(self, position: int) -> QHBoxLayout:
        row_layout = QHBoxLayout()
        row_layout.setObjectName(f"horizontalLayout_in_{position}")

        label = QLabel(f"Répertoire source {position}")
        label.setObjectName(f"label_in_{position}")

        line_edit = QLineEdit()
        line_edit.setObjectName(f"lineEdit_in_{position}")
        line_edit.setPlaceholderText(f"Chemin du répertoire source {position}")

        select_button = QPushButton(f"Choisir {position}…")
        select_button.setObjectName(f"pushButton_select_in_{position}")

        row_layout.addWidget(label)
        row_layout.addWidget(line_edit, 1)
        row_layout.addWidget(select_button)
        return row_layout

    def _sync_input_rows(self, requested_count: int) -> None:
        while len(self._input_rows) < requested_count:
            position = len(self._input_rows) + 1
            row_layout = self._create_input_row(position)
            last_row_index = self._input_rows_layout.indexOf(self._input_rows[-1])
            self._input_rows_layout.insertLayout(last_row_index + 1, row_layout)
            self._input_rows.append(row_layout)

        while len(self._input_rows) > requested_count:
            row_layout = self._input_rows.pop()
            layout_index = self._input_rows_layout.indexOf(row_layout)
            self._input_rows_layout.takeAt(layout_index)
            row_layout.setParent(None)

            while row_layout.count():
                item = row_layout.takeAt(0)
                widget = item.widget()
                if widget is not None:
                    widget.setParent(None)
                    widget.deleteLater()

            row_layout.deleteLater()

    def _configure_output_row(self, row_layout: QHBoxLayout, position: int) -> None:
        label = row_layout.itemAt(0).widget()
        line_edit = row_layout.itemAt(1).widget()
        select_button = row_layout.itemAt(2).widget()

        label.setObjectName(f"label_out_{position}")
        label.setText(f"Répertoire de sortie {position}")
        line_edit.setObjectName(f"lineEdit_out_{position}")
        line_edit.setPlaceholderText(f"Chemin du répertoire de sortie {position}")
        select_button.setObjectName(f"pushButton_select_out_{position}")
        select_button.setText(f"Choisir {position}…")

    def _create_output_row(self, position: int) -> QHBoxLayout:
        row_layout = QHBoxLayout()
        row_layout.setObjectName(f"horizontalLayout_out_{position}")

        label = QLabel(f"Répertoire de sortie {position}")
        label.setObjectName(f"label_out_{position}")

        line_edit = QLineEdit()
        line_edit.setObjectName(f"lineEdit_out_{position}")
        line_edit.setPlaceholderText(f"Chemin du répertoire de sortie {position}")

        select_button = QPushButton(f"Choisir {position}…")
        select_button.setObjectName(f"pushButton_select_out_{position}")

        row_layout.addWidget(label)
        row_layout.addWidget(line_edit, 1)
        row_layout.addWidget(select_button)
        return row_layout

    def _sync_output_rows(self, requested_count: int) -> None:
        while len(self._output_rows) < requested_count:
            position = len(self._output_rows) + 1
            row_layout = self._create_output_row(position)
            last_row_index = self._output_rows_layout.indexOf(self._output_rows[-1])
            self._output_rows_layout.insertLayout(last_row_index + 1, row_layout)
            self._output_rows.append(row_layout)

        while len(self._output_rows) > requested_count:
            row_layout = self._output_rows.pop()
            layout_index = self._output_rows_layout.indexOf(row_layout)
            self._output_rows_layout.takeAt(layout_index)
            row_layout.setParent(None)

            while row_layout.count():
                item = row_layout.takeAt(0)
                widget = item.widget()
                if widget is not None:
                    widget.setParent(None)
                    widget.deleteLater()

            row_layout.deleteLater()
