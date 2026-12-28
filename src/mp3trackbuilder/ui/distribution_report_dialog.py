"""Structured Qt dialog presenting the result of an MP3 distribution."""

from pathlib import Path

from PySide6.QtCore import QFile, QIODevice, Qt
from PySide6.QtGui import QShowEvent
from PySide6.QtUiTools import QUiLoader
from PySide6.QtWidgets import (
    QDialog,
    QGroupBox,
    QHeaderView,
    QLabel,
    QListWidget,
    QPlainTextEdit,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from mp3trackbuilder.distribution import DistributionResult
from mp3trackbuilder.mp3_analysis import format_duration


class DistributionReportDialog(QDialog):
    """Display distribution totals, source progress, and exceptional situations."""

    def __init__(self, result: DistributionResult, parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("distributionReportDialog")
        self.setWindowTitle("Bilan de la distribution")
        self.setModal(True)
        self._initial_size_adjusted = False

        ui_path = Path(__file__).with_name("distribution_report_dialog.ui")
        ui_file = QFile(str(ui_path))
        if not ui_file.open(QIODevice.OpenModeFlag.ReadOnly):
            raise RuntimeError(f"Unable to open UI file: {ui_path}")

        loader = QUiLoader()
        try:
            self._ui = loader.load(ui_file, self)
        finally:
            ui_file.close()

        if self._ui is None:
            raise RuntimeError(f"Unable to load UI file: {loader.errorString()}")

        dialog_layout = QVBoxLayout(self)
        dialog_layout.setContentsMargins(0, 0, 0, 0)
        dialog_layout.addWidget(self._ui)

        self._status_label = self._required_child(QLabel, "distributionStatusLabel")
        self._source_table = self._required_child(
            QTableWidget, "sourceProgressTable"
        )
        self._destination_table = self._required_child(
            QTableWidget, "destinationProgressTable"
        )
        self._exhausted_group = self._required_child(
            QGroupBox, "exhaustedSourcesGroup"
        )
        self._exhausted_list = self._required_child(
            QListWidget, "exhaustedSourcesList"
        )
        self._errors_group = self._required_child(QGroupBox, "copyErrorsGroup")
        self._errors_view = self._required_child(QPlainTextEdit, "copyErrorsView")
        self._failed_files_label = self._required_child(
            QLabel, "failedFilesLabel"
        )

        # Preserve the public widget attributes exposed by the previous
        # implementation while the widgets themselves are defined in Qt Designer.
        self.source_table = self._source_table
        self.destination_table = self._destination_table
        self.exhausted_list = (
            self._exhausted_list if result.exhausted_sources else None
        )
        self.copy_errors_view = self._errors_view if result.copy_errors else None

        warning_reasons = []
        if result.excess_total:
            warning_reasons.append("fichiers excédentaires")
        if result.exhausted_sources:
            warning_reasons.append("sources épuisées prématurément")
        if result.copy_errors:
            warning_reasons.append("erreurs de copie")
        if any(source.unreadable_duration_count for source in result.sources):
            warning_reasons.append("durées illisibles dans les sources")
        if any(result.output_unreadable_duration_counts):
            warning_reasons.append("durées illisibles dans les destinations")

        has_warnings = bool(warning_reasons)
        status_text = (
            "Distribution terminée avec points à signaler "
            f"({', '.join(warning_reasons)})"
            if has_warnings
            else "Distribution terminée avec succès"
        )
        self._status_label.setText(status_text)
        self._status_label.setProperty(
            "status", "warning" if has_warnings else "success"
        )
        self._status_label.setStyleSheet(
            "QLabel {"
            " padding: 12px;"
            " border-radius: 6px;"
            " font-size: 15px;"
            " font-weight: bold;"
            " background-color: #fff3cd;"
            " color: #664d03;"
            "}"
            if has_warnings
            else (
                "QLabel {"
                " padding: 12px;"
                " border-radius: 6px;"
                " font-size: 15px;"
                " font-weight: bold;"
                " background-color: #d1e7dd;"
                " color: #0f5132;"
                "}"
            )
        )

        self._set_summary_value("copiedTotal", result.copied_total)
        self._set_summary_value("excessTotal", result.excess_total)
        used_output_count = sum(count > 0 for count in result.output_counts)
        self._set_summary_value("usedOutputCount", used_output_count)

        self._populate_source_table(result)
        self._populate_destination_table(result)

        self._exhausted_group.setVisible(bool(result.exhausted_sources))
        for directory in result.exhausted_sources:
            self._exhausted_list.addItem(str(directory))
        self._fit_list_height_to_contents(self._exhausted_list)

        self._errors_group.setTitle(f"Erreurs de copie ({len(result.copy_errors)})")
        self._errors_group.setVisible(bool(result.copy_errors))
        self._errors_view.setPlainText("\n".join(result.copy_errors))
        self._fit_text_height_to_contents(self._errors_view)

        if result.failed_files:
            self._failed_files_label.setText(
                "Nombre de fichiers dont la copie a échoué : "
                f"{len(result.failed_files)}"
            )
        else:
            self._failed_files_label.hide()

        button_box = self._required_child(QWidget, "buttonBox")
        button_box.rejected.connect(self.accept)
        button_box.accepted.connect(self.accept)

    def showEvent(self, event: QShowEvent) -> None:
        """Calculate the initial size once Qt has assigned the dialog to a screen."""
        super().showEvent(event)
        if not self._initial_size_adjusted and self.screen() is not None:
            self._adjust_initial_size()
            self._initial_size_adjusted = True

    def _required_child(self, widget_type, object_name):
        widget = self.findChild(widget_type, object_name)
        if widget is None:
            raise RuntimeError(f"The distribution report UI is missing {object_name}.")
        return widget

    def _set_summary_value(self, object_name: str, value: int) -> None:
        label = self._required_child(QLabel, object_name)
        label.setText(f"{value:,}".replace(",", " "))

    def _populate_source_table(self, result: DistributionResult) -> None:
        table = self._source_table
        table.setColumnCount(4)
        table.setHorizontalHeaderLabels(
            ["Répertoire source", "Disponibles", "Copiés", "Durée totale copiée"]
        )
        table.setRowCount(len(result.sources))
        table.verticalHeader().setVisible(False)
        header = table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        for column in range(1, 4):
            header.setSectionResizeMode(
                column, QHeaderView.ResizeMode.ResizeToContents
            )

        for row, source in enumerate(result.sources):
            directory_item = QTableWidgetItem(str(source.directory))
            directory_item.setToolTip(str(source.directory))
            table.setItem(row, 0, directory_item)
            table.setItem(row, 1, QTableWidgetItem(str(source.available)))
            table.setItem(row, 2, QTableWidgetItem(str(source.copied)))
            duration_text = format_duration(source.duration_seconds)
            if source.unreadable_duration_count:
                duration_text += f" (+{source.unreadable_duration_count} ill.)"
            duration_item = QTableWidgetItem(duration_text)
            if source.unreadable_duration_count:
                duration_item.setToolTip(
                    f"{source.unreadable_duration_count} fichier(s) copié(s) "
                    "depuis cette source n'ont pas de durée lisible. "
                    "La durée affichée est partielle."
                )
            table.setItem(row, 3, duration_item)

        self._fit_table_height_to_contents(table)

    def _populate_destination_table(self, result: DistributionResult) -> None:
        table = self._destination_table
        table.setColumnCount(3)
        table.setHorizontalHeaderLabels(
            ["Répertoire de destination", "Fichiers copiés", "Durée totale"]
        )
        table.setRowCount(len(result.output_directories))
        table.verticalHeader().setVisible(False)
        header = table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        for column in range(1, 3):
            header.setSectionResizeMode(
                column, QHeaderView.ResizeMode.ResizeToContents
            )

        for row, (directory, copied, duration, unreadable_count) in enumerate(
            zip(
                result.output_directories,
                result.output_counts,
                result.output_duration_seconds,
                result.output_unreadable_duration_counts,
            )
        ):
            directory_item = QTableWidgetItem(str(directory))
            directory_item.setToolTip(str(directory))
            table.setItem(row, 0, directory_item)
            table.setItem(row, 1, QTableWidgetItem(str(copied)))
            duration_text = format_duration(duration)
            if unreadable_count:
                duration_text += f" (+{unreadable_count} ill.)"
            duration_item = QTableWidgetItem(duration_text)
            if unreadable_count:
                duration_item.setToolTip(
                    f"{unreadable_count} fichier(s) copié(s) n'ont pas de durée lisible. "
                    "La durée affichée est partielle."
                )
            table.setItem(row, 2, duration_item)

        self._fit_table_height_to_contents(table)

    @staticmethod
    def _fit_table_height_to_contents(table: QTableWidget) -> None:
        """Fit a report table to its header and visible rows."""
        table.resizeRowsToContents()
        # Keep report rows compact and consistent across platforms/styles.
        # Designer-created tables can otherwise inherit taller style defaults.
        row_height = max(24, table.fontMetrics().lineSpacing() + 6)
        for row in range(table.rowCount()):
            table.setRowHeight(row, row_height)
        table.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        header_height = table.horizontalHeader().sizeHint().height()
        rows_height = sum(table.rowHeight(row) for row in range(table.rowCount()))
        table.setFixedHeight(header_height + rows_height + 2 * table.frameWidth() + 2)

    @staticmethod
    def _fit_list_height_to_contents(widget: QListWidget) -> None:
        """Fit an anomaly list to the height of its actual rows."""
        widget.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        rows_height = sum(
            max(widget.sizeHintForRow(row), widget.fontMetrics().height() + 4)
            for row in range(widget.count())
        )
        widget.setFixedHeight(rows_height + 2 * widget.frameWidth() + 2)

    @staticmethod
    def _fit_text_height_to_contents(widget: QPlainTextEdit) -> None:
        """Fit a non-wrapping anomaly text area to its actual lines."""
        line_height = widget.fontMetrics().lineSpacing()
        document_margin = widget.document().documentMargin()
        text_height = widget.document().blockCount() * line_height + 2 * document_margin
        widget.setFixedHeight(int(text_height) + 2 * widget.frameWidth() + 4)

    def _adjust_initial_size(self) -> None:
        """Size the report to its contents, capped by the available screen area."""
        content = self._required_child(QWidget, "reportScrollContent")
        button_box = self._required_child(QWidget, "buttonBox")
        content.layout().activate()
        content.adjustSize()
        self._ui.layout().activate()
        self.layout().activate()

        screen = self.screen()
        if screen is None:
            return

        available = screen.availableGeometry()
        margin = 40
        max_width = max(1, available.width() - margin * 2)
        max_height = max(1, available.height() - margin * 2)
        margins = self._ui.layout().contentsMargins()
        desired_width = content.sizeHint().width() + margins.left() + margins.right()
        desired_height = (
            content.sizeHint().height()
            + button_box.sizeHint().height()
            + self._ui.layout().spacing()
            + margins.top()
            + margins.bottom()
        )
        self.resize(
            min(max(desired_width, 900), max_width),
            min(desired_height, max_height),
        )
