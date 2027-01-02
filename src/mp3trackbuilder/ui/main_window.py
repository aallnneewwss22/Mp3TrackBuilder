"""Main window implementation for Mp3TrackBuilder."""

import os
import shutil
from collections.abc import Callable
from pathlib import Path

from PySide6.QtCore import QFile, QIODevice, QPoint, QTimer
from PySide6.QtGui import QMoveEvent, QResizeEvent, QShowEvent
from PySide6.QtUiTools import QUiLoader
from PySide6.QtWidgets import (
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QSpacerItem,
    QSpinBox,
    QVBoxLayout,
)

from mp3trackbuilder.config import APP_CONFIG
from mp3trackbuilder.core.configuration import ApplicationConfig
from mp3trackbuilder.core.settings import SettingsStore
from mp3trackbuilder.directory_shortcuts import (
    ensure_directory_shortcut,
    is_directory_shortcut,
)
from mp3trackbuilder.distribution import (
    DistributionError,
    distribute_mp3_files,
    preview_mp3_distribution,
)
from mp3trackbuilder.mp3_analysis import analyze_mp3_directory, format_duration
from mp3trackbuilder.settings_keys import (
    FILES_PER_OUTPUT_DIRECTORY_KEY,
    INPUT_COUNT_KEY,
    OUTPUT_COUNT_KEY,
    input_directory_key,
    output_directory_key,
)
from mp3trackbuilder.ui.compact_distribution_report_dialog import (
    CompactDistributionReportDialog,
)
from mp3trackbuilder.ui.distribution_report_dialog import DistributionReportDialog


class MainWindow(QMainWindow):
    def __init__(
        self,
        config: ApplicationConfig = APP_CONFIG,
        settings_store: SettingsStore | None = None,
    ) -> None:
        super().__init__()
        self._settings_store = settings_store or SettingsStore(config)
        self._restoring_settings = True
        self._initial_output_check_scheduled = False
        self._preview_refresh_timer = QTimer(self)
        self._preview_refresh_timer.setSingleShot(True)
        self._preview_refresh_timer.setInterval(250)
        self._preview_refresh_timer.timeout.connect(self._refresh_compact_preview)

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

        # Keep the QUiLoader-created window alive. Some nested layouts loaded
        # from the .ui file retain ownership through that window even after its
        # central widget is transferred; dropping the wrapper can delete them.
        self._loaded_window = loaded_window
        self.setWindowTitle(config.window_title)
        self.resize(loaded_window.size())
        self.setCentralWidget(loaded_window.takeCentralWidget())
        self._clean_button = self.findChild(QPushButton, "pushButton_clean")
        if self._clean_button is None:
            raise RuntimeError("The output cleanup button is missing.")
        self._clean_button.setEnabled(False)
        self.setMenuBar(loaded_window.menuBar())
        self.setStatusBar(loaded_window.statusBar())
        self.statusBar().setStyleSheet(
            "QStatusBar {"
            " background-color: #263746;"
            " color: #ffffff;"
            " border-top: 2px solid #4c9be8;"
            " padding: 3px 6px;"
            "}"
            "QStatusBar QLabel {"
            " color: #ffffff;"
            " font-weight: bold;"
            "}"
            "QStatusBar::item { border: none; }"
        )

        self._input_rows_layout = self.findChild(QVBoxLayout, "verticalLayoutIN")
        first_input_frame = self.findChild(QFrame, "frame_input_row_1")
        first_input_layout = self.findChild(QVBoxLayout, "verticalLayout_2")
        spin_box_in = self.findChild(QSpinBox, "spinBox_in")

        if (
            self._input_rows_layout is None
            or first_input_frame is None
            or first_input_layout is None
            or spin_box_in is None
        ):
            raise RuntimeError("The input rows UI is incomplete.")

        spin_box_in.setMinimum(0)
        self._restore_spin_box(spin_box_in, INPUT_COUNT_KEY)
        first_input_layout.setObjectName("verticalLayout_in_1")
        self._input_template_frame = first_input_frame
        self._input_template_layout = first_input_layout
        self._input_rows: list[QVBoxLayout] = [first_input_layout]
        self._input_row_frames: list[QFrame] = [first_input_frame]
        self._configure_input_row(first_input_layout, 1)
        spin_box_in.valueChanged.connect(self._sync_input_rows)
        self._sync_input_rows(spin_box_in.value())

        self._output_rows_layout = self.findChild(QVBoxLayout, "verticalLayoutOUT")
        first_output_frame = self.findChild(QFrame, "frame_output_row_1")
        first_output_layout = self.findChild(QHBoxLayout, "horizontalLayout_3")
        spin_box_out = self.findChild(QSpinBox, "spinBox_out")

        if (
            self._output_rows_layout is None
            or first_output_frame is None
            or first_output_layout is None
            or spin_box_out is None
        ):
            raise RuntimeError("The output rows UI is incomplete.")

        spin_box_out.setMinimum(0)
        self._restore_spin_box(spin_box_out, OUTPUT_COUNT_KEY)
        first_output_layout.setObjectName("horizontalLayout_out_1")
        self._output_template_frame = first_output_frame
        self._output_template_layout = first_output_layout
        self._output_rows: list[QHBoxLayout] = [first_output_layout]
        self._output_row_frames: list[QFrame] = [first_output_frame]
        self._configure_output_row(first_output_layout, 1)
        spin_box_out.valueChanged.connect(self._sync_output_rows)
        self._sync_output_rows(spin_box_out.value())

        self._spin_box_fpr = self.findChild(QSpinBox, "spinBox_FPR")
        if self._spin_box_fpr is None:
            raise RuntimeError("The files-per-output-directory spin box is missing.")

        self._reference_directory: Path | None = None
        self._folder_name_edit = self.findChild(QLineEdit, "lineEdit")
        self._folder_target_edit = self.findChild(
            QLineEdit, "lineEdit_foldertarget"
        )
        self._folder_count_spin_box = self.findChild(QSpinBox, "spinBox_FOLD")
        self._select_reference_button = self.findChild(
            QPushButton, "pushButtonSelRef"
        )
        self._create_folders_button = self.findChild(QPushButton, "pushButton_create")
        self._create_select_folders_button = self.findChild(
            QPushButton, "pushButton_createselect"
        )
        if (
            self._folder_name_edit is None
            or self._folder_target_edit is None
            or self._folder_count_spin_box is None
            or self._select_reference_button is None
            or self._create_folders_button is None
            or self._create_select_folders_button is None
        ):
            raise RuntimeError("The output-folder creation controls are incomplete.")

        self._folder_name_edit.clear()
        self._folder_target_edit.clear()
        self._folder_name_edit.setPlaceholderText("Nom de base des répertoires")
        self._folder_count_spin_box.setRange(1, 999)
        self._folder_count_spin_box.setValue(1)
        self._folder_name_edit.textChanged.connect(self._update_folder_name_validity)
        self._select_reference_button.clicked.connect(self._select_reference_directory)
        self._create_folders_button.clicked.connect(self._create_output_folders)
        self._create_select_folders_button.clicked.connect(
            self._create_and_select_output_folders
        )
        self._update_folder_name_validity()

        self._restore_spin_box(self._spin_box_fpr, FILES_PER_OUTPUT_DIRECTORY_KEY)
        self._restore_directory_paths(self._input_rows, input_directory_key)
        self._restore_directory_paths(self._output_rows, output_directory_key)
        self._initialize_reference_directory_from_outputs()
        self._restoring_settings = False

        for row_layout in self._input_rows:
            self._input_line_edit(row_layout).textChanged.connect(self._save_settings)
        for row_layout in self._output_rows:
            row_layout.itemAt(1).widget().textChanged.connect(self._save_settings)

        spin_box_in.valueChanged.connect(self._save_settings)
        spin_box_out.valueChanged.connect(self._save_settings)
        self._spin_box_fpr.valueChanged.connect(self._save_settings)

        spin_box_in.valueChanged.connect(self._update_forecast_status)
        spin_box_out.valueChanged.connect(self._update_forecast_status)
        self._spin_box_fpr.valueChanged.connect(self._update_forecast_status)

        self._clean_button.clicked.connect(
            lambda checked=False: self._confirm_clean_output_directories()
        )
        spin_box_out.valueChanged.connect(self._update_clean_button_state)

        self._clean_input_button = self.findChild(QPushButton, "pushButton_cleanIN")
        self._clean_output_button = self.findChild(QPushButton, "pushButton_cleanOUT")
        if self._clean_input_button is None or self._clean_output_button is None:
            raise RuntimeError("The input/output cleanup buttons are missing.")
        self._clean_input_button.clicked.connect(
            lambda checked=False: self._clean_missing_input_directories()
        )
        self._clean_output_button.clicked.connect(
            lambda checked=False: self._clean_missing_output_directories()
        )
        self._update_cleanup_button_states()
        self._update_clean_button_state()

        go_button = self.findChild(QPushButton, "pushButton_GO")
        if go_button is None:
            raise RuntimeError("The MP3 distribution button is missing.")
        go_button.clicked.connect(self._execute_distribution)

        self._update_forecast_status()

    def showEvent(self, event: QShowEvent) -> None:
        """Align the window to the left and center it vertically when shown."""
        super().showEvent(event)
        screen = self.screen()
        if screen is None:
            return

        available = screen.availableGeometry()
        frame_geometry = self.frameGeometry()
        frame_geometry.moveTopLeft(
            QPoint(
                available.left(),
                available.top() + (available.height() - frame_geometry.height()) // 2,
            )
        )
        self.move(frame_geometry.topLeft())
        if not self._initial_output_check_scheduled:
            self._initial_output_check_scheduled = True
            QTimer.singleShot(0, self._initialize_startup_views)

    def moveEvent(self, event: QMoveEvent) -> None:
        """Keep the compact forecast beside the main window when it moves."""
        super().moveEvent(event)
        self._position_compact_preview_dialog()

    def resizeEvent(self, event: QResizeEvent) -> None:
        """Keep the compact forecast beside the main window when it resizes."""
        super().resizeEvent(event)
        self._position_compact_preview_dialog()

    def _position_compact_preview_dialog(self) -> None:
        """Place the compact forecast against the main window's right edge."""
        dialog = getattr(self, "_compact_preview_dialog", None)
        if dialog is None or not dialog.isVisible():
            return

        main_geometry = self.frameGeometry()
        screen = self.screen()
        y = main_geometry.center().y() - dialog.height() // 2
        if screen is not None:
            available = screen.availableGeometry()
            y = max(
                available.top(),
                min(y, available.bottom() - dialog.height() + 1),
            )
        dialog.move(main_geometry.right() + 1, y)

    def _initialize_startup_views(self) -> None:
        """Run the existing startup check and show a non-destructive forecast."""
        self._check_output_directories()
        source_directories = [
            Path(self._input_line_edit(row_layout).text()).expanduser()
            for row_layout in self._input_rows
            if self._input_line_edit(row_layout).text().strip()
        ]
        output_directories = [
            Path(row_layout.itemAt(1).widget().text()).expanduser()
            for row_layout in self._output_rows
            if row_layout.itemAt(1).widget().text().strip()
        ]
        try:
            result = preview_mp3_distribution(
                source_directories,
                output_directories,
                self._spin_box_fpr.value(),
            )
            error_message = None
        except (DistributionError, OSError) as error:
            result = None
            error_message = str(error)

        self._compact_preview_dialog = CompactDistributionReportDialog(
            result, error_message=error_message, parent=self
        )
        self._compact_preview_dialog.adjustSize()
        self._position_compact_preview_dialog()
        self._compact_preview_dialog.show()
        self._position_compact_preview_dialog()

    def _restore_spin_box(self, spin_box: QSpinBox, key: str) -> None:
        stored_value = self._settings_store.value(key)
        if isinstance(stored_value, bool) or not isinstance(stored_value, (int, str)):
            return
        try:
            restored_value = int(stored_value)
        except ValueError:
            return
        restored_value = max(
            spin_box.minimum(), min(spin_box.maximum(), restored_value)
        )
        spin_box.setValue(restored_value)

    def _initialize_reference_directory_from_outputs(self) -> None:
        """Restore the common parent of the configured output directories."""
        for row_layout in self._output_rows:
            directory_text = row_layout.itemAt(1).widget().text().strip()
            if not directory_text:
                continue

            output_directory = Path(directory_text).expanduser()
            self._reference_directory = output_directory.parent
            self._folder_target_edit.setText(str(self._reference_directory))
            self._update_folder_name_validity()
            return

    def _restore_directory_paths(
        self,
        rows: list[QVBoxLayout] | list[QHBoxLayout],
        key_factory: Callable[[int], str],
    ) -> None:
        for position, row_layout in enumerate(rows, start=1):
            stored_path = self._settings_store.value(key_factory(position))
            if isinstance(stored_path, str):
                line_edit = (
                    self._input_line_edit(row_layout)
                    if isinstance(row_layout, QVBoxLayout)
                    else row_layout.itemAt(1).widget()
                )
                line_edit.setText(stored_path)

    @staticmethod
    def _input_line_edit(row_layout: QVBoxLayout) -> QLineEdit:
        path_layout = row_layout.itemAt(0).layout()
        if path_layout is None:
            raise RuntimeError("An input directory path layout is missing.")
        line_edit = path_layout.itemAt(1).widget()
        if line_edit is None:
            raise RuntimeError("An input directory line edit is missing.")
        return line_edit

    def _update_input_indicators(self, row_layout: QVBoxLayout) -> None:
        directory_text = self._input_line_edit(row_layout).text().strip()
        details_layout = row_layout.itemAt(1).layout()
        if details_layout is None:
            raise RuntimeError("An input row details layout is missing.")

        qty_edit = details_layout.itemAt(3).widget()
        duration_edit = details_layout.itemAt(6).widget()
        if not isinstance(qty_edit, QLineEdit) or not isinstance(
            duration_edit, QLineEdit
        ):
            raise TypeError("The input row indicators are missing.")

        directory = Path(directory_text).expanduser() if directory_text else None
        directory_is_missing = directory is not None and not directory.is_dir()
        self._set_missing_directory_state(
            self._input_line_edit(row_layout), directory_is_missing
        )
        self._set_missing_directory_state(qty_edit, directory_is_missing)
        self._set_missing_directory_state(duration_edit, directory_is_missing)
        if directory is None or directory_is_missing:
            qty_edit.setText("?")
            duration_edit.setText("?")
            duration_edit.setToolTip("")
            return

        result = analyze_mp3_directory(directory)
        qty_edit.setText(str(result.file_count))
        duration_text = format_duration(result.duration_seconds)
        if result.unreadable_count:
            duration_text += f" (+{result.unreadable_count} ill.)"
            duration_edit.setToolTip(
                f"{result.unreadable_count} fichier(s) MP3 n'ont pas de durée lisible. "
                "La durée affichée est partielle."
            )
        else:
            duration_edit.setToolTip("")
        duration_edit.setText(duration_text)

    @staticmethod
    def _set_missing_directory_state(line_edit: QLineEdit, is_missing: bool) -> None:
        line_edit.setStyleSheet(
            "QLineEdit { background-color: #ffe0e0; }" if is_missing else ""
        )
        line_edit.setToolTip(
            "Ce répertoire n'existe pas ou n'est pas accessible."
            if is_missing
            else ""
        )

    @staticmethod
    def _ensure_directory_shortcut_from_text(directory_text: str) -> None:
        """Create the platform-appropriate shortcut once a path is a directory."""
        directory_text = directory_text.strip()
        if directory_text:
            ensure_directory_shortcut(Path(directory_text).expanduser())

    def _update_output_directory_validity(self, line_edit: QLineEdit) -> None:
        directory_text = line_edit.text().strip()
        directory = Path(directory_text).expanduser() if directory_text else None
        self._set_missing_directory_state(
            line_edit,
            directory is not None and not directory.is_dir(),
        )

    def _configure_input_row(self, row_layout: QVBoxLayout, position: int) -> None:
        path_layout = row_layout.itemAt(0).layout()
        details_layout = row_layout.itemAt(1).layout()
        if path_layout is None or details_layout is None:
            raise RuntimeError("An input row must contain path and details layouts.")

        label = path_layout.itemAt(0).widget()
        line_edit = path_layout.itemAt(1).widget()
        select_button = path_layout.itemAt(2).widget()
        qty_label = details_layout.itemAt(2).widget()
        qty_edit = details_layout.itemAt(3).widget()
        duration_label = details_layout.itemAt(5).widget()
        duration_edit = details_layout.itemAt(6).widget()

        row_layout.setObjectName(f"verticalLayout_in_{position}")
        path_layout.setObjectName(f"horizontalLayout_in_{position}")
        details_layout.setObjectName(f"horizontalLayout_details_in_{position}")
        label.setObjectName(f"label_in_{position}")
        label.setText(f"Répertoire source {position}")
        line_edit.setObjectName(f"lineEdit_in_{position}")
        line_edit.setPlaceholderText(f"Chemin du répertoire source {position}")
        select_button.setObjectName(f"pushButton_select_in_{position}")
        select_button.setText(f"Choisir {position}…")
        qty_label.setObjectName(f"label_qty_in_{position}")
        qty_edit.setObjectName(f"lineEdit_qty_in_{position}")
        duration_label.setObjectName(f"label_dur_in_{position}")
        duration_edit.setObjectName(f"lineEdit_dur_in_{position}")
        select_button.clicked.connect(
            lambda checked=False, target=line_edit: self._select_directory(target)
        )
        line_edit.textChanged.connect(
            lambda _text, target=row_layout: self._update_input_indicators(target)
        )
        line_edit.textChanged.connect(self._ensure_directory_shortcut_from_text)
        line_edit.textChanged.connect(self._update_forecast_status)

    def _create_input_row(self, position: int) -> tuple[QFrame, QVBoxLayout]:
        row_frame = QFrame(self._input_rows_layout.parentWidget())
        row_frame.setObjectName(f"frame_input_row_{position}")
        row_frame.setFrameShape(QFrame.Shape.StyledPanel)
        row_frame.setFrameShadow(QFrame.Shadow.Raised)
        template_frame_layout = self._input_template_frame.layout()
        if template_frame_layout is not None:
            margins = template_frame_layout.contentsMargins()
            row_frame.setContentsMargins(
                margins.left(), margins.top(), margins.right(), margins.bottom()
            )
        row_layout = QVBoxLayout(row_frame)
        row_layout.setObjectName(f"verticalLayout_in_{position}")

        path_layout = QHBoxLayout()
        path_layout.setObjectName(f"horizontalLayout_in_{position}")
        label = QLabel()
        line_edit = QLineEdit()
        select_button = QPushButton()
        path_layout.addWidget(label)
        path_layout.addWidget(line_edit, 1)
        path_layout.addWidget(select_button)

        template_row = self._input_template_layout
        template_path_layout = template_row.itemAt(0).layout()
        template_details_layout = template_row.itemAt(1).layout()
        if template_path_layout is None or template_details_layout is None:
            raise RuntimeError("The input row template is incomplete.")

        template_select_button = template_path_layout.itemAt(2).widget()
        template_qty_label = template_details_layout.itemAt(2).widget()
        template_qty_edit = template_details_layout.itemAt(3).widget()
        template_duration_label = template_details_layout.itemAt(5).widget()
        template_duration_edit = template_details_layout.itemAt(6).widget()
        if (
            template_select_button is None
            or template_qty_label is None
            or template_qty_edit is None
            or template_duration_label is None
            or template_duration_edit is None
        ):
            raise RuntimeError("The input row template widgets are incomplete.")

        self._copy_widget_properties(template_select_button, select_button, ("font",))

        details_layout = QHBoxLayout()
        details_layout.setObjectName(f"horizontalLayout_details_in_{position}")
        details_layout.addItem(
            self._clone_spacer(template_details_layout.itemAt(0).spacerItem())
        )
        details_layout.addItem(
            self._clone_spacer(template_details_layout.itemAt(1).spacerItem())
        )
        qty_label = QLabel()
        qty_edit = QLineEdit()
        self._copy_widget_properties(template_qty_label, qty_label, ("font",))
        self._copy_widget_properties(
            template_qty_edit, qty_edit, ("maximumSize", "font")
        )
        qty_label.setText(template_qty_label.text())
        qty_edit.setText("?")
        details_layout.addWidget(qty_label)
        details_layout.addWidget(qty_edit)
        details_layout.addItem(
            self._clone_spacer(template_details_layout.itemAt(4).spacerItem())
        )
        duration_label = QLabel()
        duration_edit = QLineEdit()
        self._copy_widget_properties(template_duration_label, duration_label, ("font",))
        self._copy_widget_properties(
            template_duration_edit, duration_edit, ("maximumSize", "font")
        )
        duration_label.setText(template_duration_label.text())
        duration_edit.setText("?")
        details_layout.addWidget(duration_label)
        details_layout.addWidget(duration_edit)

        row_layout.addLayout(path_layout)
        row_layout.addLayout(details_layout)
        self._copy_layout_properties(template_row, row_layout)
        self._copy_layout_properties(template_path_layout, path_layout)
        self._copy_layout_properties(template_details_layout, details_layout)
        self._configure_input_row(row_layout, position)
        line_edit.textChanged.connect(self._save_settings)

        return row_frame, row_layout

    @staticmethod
    def _copy_widget_properties(
        source, target, property_names: tuple[str, ...]
    ) -> None:
        for property_name in property_names:
            if not target.setProperty(property_name, source.property(property_name)):
                raise RuntimeError(f"Unable to copy widget property: {property_name}")

    @staticmethod
    def _copy_layout_properties(
        source: QHBoxLayout | QVBoxLayout, target: QHBoxLayout | QVBoxLayout
    ) -> None:
        margins = source.contentsMargins()
        target.setContentsMargins(
            margins.left(), margins.top(), margins.right(), margins.bottom()
        )
        target.setSpacing(source.spacing())
        target.setSizeConstraint(source.sizeConstraint())
        for index in range(min(source.count(), target.count())):
            target.setStretch(index, source.stretch(index))

    @staticmethod
    def _clone_spacer(source: QSpacerItem | None) -> QSpacerItem:
        if source is None:
            raise RuntimeError("An input row template spacer is missing.")
        size = source.sizeHint()
        policy = source.sizePolicy()
        return QSpacerItem(
            size.width(),
            size.height(),
            policy.horizontalPolicy(),
            policy.verticalPolicy(),
        )

    def _sync_input_rows(self, requested_count: int) -> None:
        if requested_count > 0 and not self._input_rows:
            # Keep the Designer template parented so its child layouts remain valid.
            self._input_template_frame.show()
            self._input_rows.append(self._input_template_layout)
            self._input_row_frames.append(self._input_template_frame)

        while len(self._input_rows) < requested_count:
            position = len(self._input_rows) + 1
            row_frame, row_layout = self._create_input_row(position)
            last_frame_index = self._input_rows_layout.indexOf(
                self._input_row_frames[-1]
            )
            self._input_rows_layout.insertWidget(last_frame_index + 1, row_frame)
            self._input_row_frames.append(row_frame)
            self._input_rows.append(row_layout)

        while len(self._input_rows) > max(requested_count, 1):
            self._input_rows.pop()
            row_frame = self._input_row_frames.pop()
            frame_index = self._input_rows_layout.indexOf(row_frame)
            self._input_rows_layout.takeAt(frame_index)
            row_frame.setParent(None)
            row_frame.deleteLater()

        if requested_count == 0 and self._input_rows:
            self._input_rows.pop()
            self._input_row_frames.pop()
            # Hide, but retain, the Designer template for a later positive count.
            self._input_template_frame.hide()

    def _clean_missing_input_directories(self) -> None:
        """Keep only existing input directories and rebuild their displayed rows."""
        existing_paths = [
            self._input_line_edit(row_layout).text().strip()
            for row_layout in self._input_rows
            if self._input_line_edit(row_layout).text().strip()
            and Path(self._input_line_edit(row_layout).text()).expanduser().is_dir()
        ]

        self._restoring_settings = True
        try:
            spin_box_in = self.findChild(QSpinBox, "spinBox_in")
            if spin_box_in is None:
                raise RuntimeError("The input count spin box is missing.")
            spin_box_in.setValue(len(existing_paths))
            if not existing_paths:
                self._input_line_edit(self._input_template_layout).clear()
            for row_layout, directory in zip(self._input_rows, existing_paths):
                self._input_line_edit(row_layout).setText(directory)
        finally:
            self._restoring_settings = False

        self._save_settings()
        self._clean_input_button.setEnabled(False)
        self._update_forecast_status()

    def _update_cleanup_button_states(self) -> None:
        """Enable cleanup controls when restored paths contain missing directories."""
        missing_input = any(
            bool(self._input_line_edit(row_layout).text().strip())
            and not Path(self._input_line_edit(row_layout).text()).expanduser().is_dir()
            for row_layout in self._input_rows
        )
        missing_output = any(
            bool(row_layout.itemAt(1).widget().text().strip())
            and not Path(row_layout.itemAt(1).widget().text()).expanduser().is_dir()
            for row_layout in self._output_rows
        )
        self._clean_input_button.setEnabled(missing_input)
        self._clean_output_button.setEnabled(missing_output)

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
        select_button.clicked.connect(
            lambda checked=False, target=line_edit: self._select_directory(target)
        )
        line_edit.textChanged.connect(self._update_forecast_status)
        line_edit.textChanged.connect(self._ensure_directory_shortcut_from_text)
        line_edit.textChanged.connect(
            lambda _text, target=line_edit: self._update_output_directory_validity(
                target
            )
        )
        line_edit.textChanged.connect(self._update_clean_button_state)

    def _create_output_row(self, position: int) -> tuple[QFrame, QHBoxLayout]:
        row_frame = QFrame(self._output_rows_layout.parentWidget())
        row_frame.setObjectName(f"frame_output_row_{position}")
        row_frame.setFrameShape(QFrame.Shape.StyledPanel)
        row_frame.setFrameShadow(QFrame.Shadow.Raised)
        template_frame_layout = self._output_template_frame.layout()
        if template_frame_layout is not None:
            margins = template_frame_layout.contentsMargins()
            row_frame.setContentsMargins(
                margins.left(), margins.top(), margins.right(), margins.bottom()
            )
        row_layout = QHBoxLayout(row_frame)
        row_layout.setObjectName(f"horizontalLayout_out_{position}")

        label = QLabel(f"Répertoire de sortie {position}")
        line_edit = QLineEdit()
        select_button = QPushButton()

        row_layout.addWidget(label)
        row_layout.addWidget(line_edit, 1)
        row_layout.addWidget(select_button)

        template_row = self._output_template_layout
        template_label = template_row.itemAt(0).widget()
        template_button = template_row.itemAt(2).widget()
        if template_label is None or template_button is None:
            raise RuntimeError("The output row template widgets are incomplete.")
        self._copy_widget_properties(
            template_label, label, ("autoFillBackground", "frameShadow")
        )
        self._copy_widget_properties(template_button, select_button, ("font",))
        self._copy_layout_properties(template_row, row_layout)
        self._configure_output_row(row_layout, position)
        line_edit.textChanged.connect(self._save_settings)

        return row_frame, row_layout

    def _sync_output_rows(self, requested_count: int) -> None:
        if requested_count > 0 and not self._output_rows:
            # Keep the Designer template parented to its original widget. Detaching
            # it can invalidate its child layout in PySide6, preventing later reuse.
            self._output_template_frame.show()
            self._output_rows.append(self._output_template_layout)
            self._output_row_frames.append(self._output_template_frame)

        while len(self._output_rows) < requested_count:
            position = len(self._output_rows) + 1
            row_frame, row_layout = self._create_output_row(position)
            last_frame_index = self._output_rows_layout.indexOf(
                self._output_row_frames[-1]
            )
            self._output_rows_layout.insertWidget(last_frame_index + 1, row_frame)
            self._output_row_frames.append(row_frame)
            self._output_rows.append(row_layout)

        while len(self._output_rows) > max(requested_count, 1):
            self._output_rows.pop()
            row_frame = self._output_row_frames.pop()
            frame_index = self._output_rows_layout.indexOf(row_frame)
            self._output_rows_layout.takeAt(frame_index)
            row_frame.setParent(None)
            row_frame.deleteLater()

        if requested_count == 0 and self._output_rows:
            self._output_rows.pop()
            self._output_row_frames.pop()
            # Hide, but do not detach or delete, the Designer template: its
            # layout is reused if the output count becomes positive again.
            self._output_template_frame.hide()

    def _update_clean_button_state(self, *_args) -> None:
        """Enable the global cleanup button when an output directory has content."""
        for row_layout in self._output_rows:
            directory_text = row_layout.itemAt(1).widget().text().strip()
            if not directory_text:
                continue

            directory = Path(directory_text).expanduser()
            if not directory.is_dir():
                continue
            try:
                if any(
                    not is_directory_shortcut(child) for child in directory.iterdir()
                ):
                    self._clean_button.setEnabled(True)
                    return
            except OSError:
                # Keep the action available when content cannot be inspected.
                self._clean_button.setEnabled(True)
                return

        self._clean_button.setEnabled(False)

    def _clean_missing_output_directories(self) -> None:
        """Keep only existing output directories and rebuild their displayed rows."""
        existing_paths = [
            row_layout.itemAt(1).widget().text().strip()
            for row_layout in self._output_rows
            if row_layout.itemAt(1).widget().text().strip()
            and Path(row_layout.itemAt(1).widget().text()).expanduser().is_dir()
        ]

        self._restoring_settings = True
        try:
            spin_box_out = self.findChild(QSpinBox, "spinBox_out")
            if spin_box_out is None:
                raise RuntimeError("The output count spin box is missing.")
            spin_box_out.setValue(len(existing_paths))
            if not existing_paths:
                self._output_template_layout.itemAt(1).widget().clear()
            for row_layout, directory in zip(self._output_rows, existing_paths):
                row_layout.itemAt(1).widget().setText(directory)
        finally:
            self._restoring_settings = False

        self._save_settings()
        self._clean_output_button.setEnabled(False)
        self._update_forecast_status()

    @staticmethod
    def _normalized_directory_path(directory: str) -> str:
        resolved_path = Path(directory).expanduser().resolve()
        return os.path.normcase(str(resolved_path))

    def _all_directory_line_edits(self) -> list[QLineEdit]:
        line_edits = []
        for row_layout in self._input_rows:
            line_edits.append(self._input_line_edit(row_layout))
        for row_layout in self._output_rows:
            line_edits.append(row_layout.itemAt(1).widget())
        return line_edits

    @staticmethod
    def _is_valid_directory_name(name: str) -> bool:
        if not name or name in {".", ".."} or name.endswith((" ", ".")):
            return False
        if any(ord(character) < 32 or character in '<>:"/\\|?*' for character in name):
            return False

        reserved_name = name.split(".", maxsplit=1)[0].upper()
        reserved_names = {
            "CON",
            "PRN",
            "AUX",
            "NUL",
            "CONIN$",
            "CONOUT$",
            *(f"COM{number}" for number in range(1, 10)),
            *(f"LPT{number}" for number in range(1, 10)),
        }
        return reserved_name not in reserved_names

    def _update_folder_name_validity(self, *_args) -> None:
        folder_name = self._folder_name_edit.text()
        name_is_valid = self._is_valid_directory_name(folder_name)
        name_is_invalid = bool(folder_name) and not name_is_valid

        self._folder_name_edit.setProperty("valid", name_is_valid)
        self._folder_name_edit.setToolTip(
            (
                "Saisissez un nom de répertoire valide : les caractères "
                '< > : " / \\ | ? * sont interdits, de même que les noms '
                "réservés Windows et les espaces ou points en fin de nom."
            )
            if name_is_invalid
            else ""
        )
        self._folder_name_edit.setStyleSheet(
            "QLineEdit { background-color: #ffe0e0; }"
            if name_is_invalid
            else ""
        )
        can_create_folders = name_is_valid and self._reference_directory is not None
        self._create_folders_button.setEnabled(can_create_folders)
        self._create_select_folders_button.setEnabled(can_create_folders)

    def _select_reference_directory(self, *_args) -> None:
        initial_directory = (
            str(self._reference_directory)
            if self._reference_directory is not None
            else str(Path.home())
        )
        selected_directory = QFileDialog.getExistingDirectory(
            self,
            "Sélectionner le répertoire de référence",
            initial_directory,
        )
        if not selected_directory:
            return

        self._reference_directory = Path(selected_directory).expanduser().resolve()
        self._folder_target_edit.setText(str(self._reference_directory))
        self._update_folder_name_validity()

    def _create_output_folders(self, *_args) -> list[Path] | None:
        if (
            self._reference_directory is None
            or not self._reference_directory.is_dir()
        ):
            QMessageBox.warning(
                self,
                "Création impossible",
                "Veuillez d'abord sélectionner un répertoire de référence valide.",
            )
            return None

        folder_name = self._folder_name_edit.text()
        if not self._is_valid_directory_name(folder_name):
            QMessageBox.warning(
                self,
                "Nom de répertoire invalide",
                "Veuillez saisir un nom de répertoire valide.",
            )
            self._update_folder_name_validity()
            return None

        folder_count = self._folder_count_spin_box.value()
        directories = [
            self._reference_directory / f"{folder_name}{number:03d}"
            for number in range(1, folder_count + 1)
        ]
        collisions = [directory for directory in directories if directory.exists()]
        if collisions:
            collision_list = "\n".join(str(directory.name) for directory in collisions)
            QMessageBox.warning(
                self,
                "Création impossible",
                "Aucun répertoire n'a été créé, car les noms suivants existent "
                f"déjà :\n{collision_list}",
            )
            return None

        created_directories = []
        try:
            for directory in directories:
                directory.mkdir()
                created_directories.append(directory)
        except OSError as error:
            rollback_errors = []
            for directory in reversed(created_directories):
                try:
                    directory.rmdir()
                except OSError as rollback_error:
                    rollback_errors.append(f"{directory.name} : {rollback_error}")
            details = f"Erreur : {error}"
            if rollback_errors:
                details += (
                    "\nCertains répertoires créés n'ont pas pu être retirés :\n"
                    + "\n".join(rollback_errors)
                )
            QMessageBox.warning(
                self,
                "Création incomplète",
                "La création a été interrompue. " + details,
            )
            return None

        QMessageBox.information(
            self,
            "Création terminée",
            f"{len(created_directories)} répertoire(s) créé(s) dans "
            f"« {self._reference_directory} ».",
        )

        return created_directories

    def _create_and_select_output_folders(self, *_args) -> None:
        """Create numbered folders, then replace output rows with those folders."""
        created_directories = self._create_output_folders()
        if created_directories is None:
            return

        spin_box_out = self.findChild(QSpinBox, "spinBox_out")
        if spin_box_out is None:
            raise RuntimeError("The output directory count spin box is missing.")

        spin_box_out.setValue(len(created_directories))
        for row_layout, directory in zip(self._output_rows, created_directories):
            row_layout.itemAt(1).widget().setText(str(directory))

    def _select_directory(self, target_line_edit: QLineEdit) -> None:
        selected_directory = QFileDialog.getExistingDirectory(
            self,
            "Sélectionner un répertoire",
            target_line_edit.text(),
        )
        if not selected_directory:
            return

        selected_path = self._normalized_directory_path(selected_directory)
        for line_edit in self._all_directory_line_edits():
            if line_edit is target_line_edit or not line_edit.text().strip():
                continue
            if self._normalized_directory_path(line_edit.text()) == selected_path:
                QMessageBox.warning(
                    self,
                    "Répertoire déjà utilisé",
                    f"Le répertoire « {selected_directory} » est déjà utilisé.",
                )
                return

        target_line_edit.setText(str(Path(selected_directory).expanduser().resolve()))
        if any(
            row_layout.itemAt(1).widget() is target_line_edit
            for row_layout in self._output_rows
        ):
            self._check_output_directories([Path(selected_directory).expanduser().resolve()])

    def _check_output_directories(
        self, directories: list[Path] | None = None
    ) -> None:
        if directories is None:
            directories = [
                Path(row_layout.itemAt(1).widget().text()).expanduser()
                for row_layout in self._output_rows
                if row_layout.itemAt(1).widget().text().strip()
            ]
        non_empty_directories = []
        for directory in directories:
            if not directory.is_dir():
                continue
            try:
                if any(
                    not is_directory_shortcut(child) for child in directory.iterdir()
                ):
                    non_empty_directories.append(directory)
            except OSError as error:
                QMessageBox.warning(
                    self,
                    "Vérification impossible",
                    f"Impossible de vérifier le répertoire « {directory} » : {error}",
                )
        if non_empty_directories:
            self._confirm_clean_output_directories(non_empty_directories)

    def _confirm_clean_output_directories(
        self, directories: list[Path] | None = None
    ) -> None:
        output_directories = directories if directories is not None else [
            Path(row_layout.itemAt(1).widget().text()).expanduser()
            for row_layout in self._output_rows
            if row_layout.itemAt(1).widget().text().strip()
            and Path(row_layout.itemAt(1).widget().text()).expanduser().is_dir()
        ]
        if not output_directories:
            QMessageBox.information(
                self,
                "Purge des répertoires de sortie",
                "Aucun répertoire de sortie valide n'est sélectionné.",
            )
            return

        answer = QMessageBox.question(
            self,
            "Confirmer la purge",
            (
                "Cette opération va supprimer définitivement tous les fichiers "
                "et sous-répertoires contenus dans les "
                f"{len(output_directories)} répertoires de sortie sélectionnés. "
                "Les répertoires de sortie eux-mêmes seront conservés. "
                "Voulez-vous continuer ?"
            ),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if answer != QMessageBox.StandardButton.Yes:
            return

        errors = []
        for directory in output_directories:
            try:
                for child in directory.iterdir():
                    if is_directory_shortcut(child):
                        continue
                    if child.is_symlink() or not child.is_dir():
                        child.unlink()
                    else:
                        shutil.rmtree(child)
            except OSError as error:
                errors.append(f"{directory} : {error}")

        if errors:
            QMessageBox.warning(
                self,
                "Purge incomplète",
                "Certains éléments n'ont pas pu être supprimés :\n" + "\n".join(errors),
            )
            return

        QMessageBox.information(
            self,
            "Purge terminée",
            f"Le contenu des {len(output_directories)} répertoires de sortie "
            "a été supprimé.",
        )
        self._update_clean_button_state()
        self._update_forecast_status()

    def _save_settings(self, *_args) -> None:
        if self._restoring_settings:
            return

        spin_box_in = self.findChild(QSpinBox, "spinBox_in")
        spin_box_out = self.findChild(QSpinBox, "spinBox_out")
        if spin_box_in is None or spin_box_out is None:
            return

        self._settings_store.set_value(INPUT_COUNT_KEY, len(self._input_rows))
        self._settings_store.set_value(OUTPUT_COUNT_KEY, len(self._output_rows))
        self._settings_store.set_value(
            FILES_PER_OUTPUT_DIRECTORY_KEY, self._spin_box_fpr.value()
        )

        for position, row_layout in enumerate(self._input_rows, start=1):
            self._settings_store.set_value(
                input_directory_key(position), self._input_line_edit(row_layout).text()
            )
        for position, row_layout in enumerate(self._output_rows, start=1):
            self._settings_store.set_value(
                output_directory_key(position), row_layout.itemAt(1).widget().text()
            )

        for position in range(len(self._input_rows) + 1, spin_box_in.maximum() + 1):
            self._settings_store.remove(input_directory_key(position))
        for position in range(len(self._output_rows) + 1, spin_box_out.maximum() + 1):
            self._settings_store.remove(output_directory_key(position))

    def closeEvent(self, event) -> None:
        self._save_settings()
        self._settings_store.sync()
        super().closeEvent(event)

    def _execute_distribution(self) -> None:
        source_directories = [
            Path(self._input_line_edit(row_layout).text()).expanduser()
            for row_layout in self._input_rows
            if self._input_line_edit(row_layout).text().strip()
        ]
        output_directories = [
            Path(row_layout.itemAt(1).widget().text()).expanduser()
            for row_layout in self._output_rows
            if row_layout.itemAt(1).widget().text().strip()
        ]

        try:
            result = distribute_mp3_files(
                source_directories,
                output_directories,
                self._spin_box_fpr.value(),
            )
        except (DistributionError, OSError) as error:
            QMessageBox.warning(
                self,
                "Distribution impossible",
                str(error),
            )
            return

        self._update_clean_button_state()
        DistributionReportDialog(result, self).exec()

    def _refresh_compact_preview(self) -> None:
        """Recalculate the visible compact forecast after distribution inputs change."""
        dialog = getattr(self, "_compact_preview_dialog", None)
        if dialog is None or not dialog.isVisible():
            return

        source_directories = [
            Path(self._input_line_edit(row_layout).text()).expanduser()
            for row_layout in self._input_rows
            if self._input_line_edit(row_layout).text().strip()
        ]
        output_directories = [
            Path(row_layout.itemAt(1).widget().text()).expanduser()
            for row_layout in self._output_rows
            if row_layout.itemAt(1).widget().text().strip()
        ]
        try:
            result = preview_mp3_distribution(
                source_directories,
                output_directories,
                self._spin_box_fpr.value(),
            )
            error_message = None
        except (DistributionError, OSError) as error:
            result = None
            error_message = str(error)

        was_visible = dialog.isVisible()
        updated_dialog = CompactDistributionReportDialog(
            result, error_message=error_message, parent=self
        )
        dialog.close()
        dialog.deleteLater()
        self._compact_preview_dialog = updated_dialog
        if was_visible:
            updated_dialog.show()
            self._position_compact_preview_dialog()

    def _update_forecast_status(self, *_args) -> None:
        if (
            getattr(self, "_compact_preview_dialog", None) is not None
            and self._compact_preview_dialog.isVisible()
        ):
            self._preview_refresh_timer.start()

        total_mp3_files = 0
        input_directory_count = 0
        for row_layout in self._input_rows:
            directory_text = self._input_line_edit(row_layout).text().strip()
            if not directory_text:
                continue

            directory = Path(directory_text).expanduser()
            if not directory.is_dir():
                continue

            input_directory_count += 1
            for _current_directory, _subdirectories, filenames in os.walk(directory):
                total_mp3_files += sum(
                    filename.lower().endswith(".mp3") for filename in filenames
                )

        output_directory_count = 0
        for row_layout in self._output_rows:
            directory_text = row_layout.itemAt(1).widget().text().strip()
            if directory_text and Path(directory_text).expanduser().is_dir():
                output_directory_count += 1
        output_capacity = self._spin_box_fpr.value() * output_directory_count

        self.statusBar().showMessage(
            "PREVISION: "
            f"{input_directory_count} répertoires d'entrée contenant "
            f"{total_mp3_files} fichiers à répartir dans "
            f"{output_directory_count} répertoires de sortie pour une capacité de "
            f"{output_capacity} fichiers"
        )
