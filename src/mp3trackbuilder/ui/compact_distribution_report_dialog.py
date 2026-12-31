"""Compact, non-modal projection of a planned MP3 distribution."""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QAbstractItemView,
    QDialog,
    QGridLayout,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
)

from mp3trackbuilder.distribution import DistributionResult
from mp3trackbuilder.mp3_analysis import format_duration


class CompactDistributionReportDialog(QDialog):
    """Show a compact forecast without blocking the main application window."""

    def __init__(
        self,
        result: DistributionResult | None,
        *,
        error_message: str | None = None,
        parent=None,
    ) -> None:
        super().__init__(parent, Qt.WindowType.Tool)
        self.setObjectName("compactDistributionReportDialog")
        self.setWindowTitle("Bilan prévisionnel — compact")
        self.setModal(False)
        self.setSizeGripEnabled(False)
        self.setMinimumWidth(250)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(6, 6, 6, 6)
        layout.setSpacing(4)

        self.status_label = QLabel()
        self.status_label.setWordWrap(True)
        layout.addWidget(self.status_label)

        self.summary_label = QLabel()
        self.summary_label.setWordWrap(True)
        layout.addWidget(self.summary_label)

        self.source_table = self._create_table(["Source", "Dispo.", "Prévu", "Durée"])
        self.destination_table = self._create_table(["Destination", "Prévu", "Durée"])
        layout.addWidget(QLabel("Sources"))
        layout.addWidget(self.source_table)
        layout.addWidget(QLabel("Destinations"))
        layout.addWidget(self.destination_table)

        self.details_label = QLabel()
        self.details_label.setWordWrap(True)
        layout.addWidget(self.details_label)

        buttons = QHBoxLayout()
        buttons.addStretch(1)
        close_button = QPushButton("Fermer")
        close_button.clicked.connect(self.close)
        buttons.addWidget(close_button)
        layout.addLayout(buttons)

        if error_message is not None or result is None:
            self.status_label.setText("Prévision indisponible")
            self.status_label.setStyleSheet("font-weight: bold; color: #9b1c1c;")
            self.summary_label.setText(error_message or "Configuration incomplète.")
            self.source_table.hide()
            self.destination_table.hide()
            self.details_label.hide()
            self.adjustSize()
            return

        has_warnings = bool(result.excess_total or result.exhausted_sources)
        self.status_label.setText(
            "Prévision avec points à signaler"
            if has_warnings
            else "Prévision sans anomalie"
        )
        self.status_label.setStyleSheet(
            "font-weight: bold; color: #8a4b08;"
            if has_warnings
            else "font-weight: bold; color: #176b3a;"
        )
        used_outputs = sum(count > 0 for count in result.output_counts)
        self.summary_label.setText(
            f"{result.copied_total} prévus · {result.excess_total} excédentaires · "
            f"{used_outputs}/{len(result.output_directories)} destinations utilisées"
        )
        self._populate_source_table(result)
        self._populate_destination_table(result)
        details = []
        if result.exhausted_sources:
            details.append(
                "Sources épuisées : "
                + ", ".join(path.name for path in result.exhausted_sources)
            )
        if result.excess_total:
            details.append(f"Capacité insuffisante : {result.excess_total} fichier(s)")
        self.details_label.setText("\n".join(details))
        self.details_label.setVisible(bool(details))
        self.adjustSize()

    @staticmethod
    def _create_table(headers: list[str]) -> QTableWidget:
        table = QTableWidget(0, len(headers))
        table.setHorizontalHeaderLabels(headers)
        table.verticalHeader().hide()
        table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        table.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        table.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        table.setShowGrid(False)
        table.setAlternatingRowColors(True)
        table.setWordWrap(False)
        table.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        table.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        header = table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        header.setStretchLastSection(False)
        return table

    def _populate_source_table(self, result: DistributionResult) -> None:
        table = self.source_table
        table.setRowCount(len(result.sources))
        for row, source in enumerate(result.sources):
            name_item = QTableWidgetItem(source.directory.name)
            name_item.setToolTip(str(source.directory))
            table.setItem(row, 0, name_item)
            table.setItem(row, 1, QTableWidgetItem(str(source.available)))
            table.setItem(row, 2, QTableWidgetItem(str(source.copied)))
            duration = format_duration(source.duration_seconds)
            if source.unreadable_duration_count:
                duration += f" (+{source.unreadable_duration_count} ill.)"
            table.setItem(row, 3, QTableWidgetItem(duration))
        self._fit_table(table)

    def _populate_destination_table(self, result: DistributionResult) -> None:
        table = self.destination_table
        table.setRowCount(len(result.output_directories))
        for row, (directory, count, duration, unreadable) in enumerate(
            zip(
                result.output_directories,
                result.output_counts,
                result.output_duration_seconds,
                result.output_unreadable_duration_counts,
            )
        ):
            name_item = QTableWidgetItem(directory.name)
            name_item.setToolTip(str(directory))
            table.setItem(row, 0, name_item)
            table.setItem(row, 1, QTableWidgetItem(str(count)))
            duration_text = format_duration(duration)
            if unreadable:
                duration_text += f" (+{unreadable} ill.)"
            table.setItem(row, 2, QTableWidgetItem(duration_text))
        self._fit_table(table)

    @staticmethod
    def _fit_table(table: QTableWidget) -> None:
        table.resizeColumnsToContents()
        table.resizeRowsToContents()
        row_height = max(18, table.fontMetrics().lineSpacing() + 2)
        for row in range(table.rowCount()):
            table.setRowHeight(row, row_height)
        header_height = table.horizontalHeader().sizeHint().height()
        rows_height = sum(table.rowHeight(row) for row in range(table.rowCount()))
        table.setFixedHeight(header_height + rows_height + 2 * table.frameWidth() + 2)
        table.setFixedWidth(
            sum(table.columnWidth(column) for column in range(table.columnCount()))
            + 2 * table.frameWidth()
            + 2
        )
