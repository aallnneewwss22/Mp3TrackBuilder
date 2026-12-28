"""Structured Qt dialog presenting the result of an MP3 distribution."""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QDialog,
    QDialogButtonBox,
    QFrame,
    QGridLayout,
    QGroupBox,
    QHeaderView,
    QLabel,
    QListWidget,
    QPlainTextEdit,
    QScrollArea,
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
        self.resize(760, 620)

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

        main_layout = QVBoxLayout(self)
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setFrameShape(QFrame.Shape.NoFrame)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        main_layout.addWidget(scroll_area)

        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(8, 8, 8, 8)
        content_layout.setSpacing(14)
        scroll_area.setWidget(content)

        status_text = (
            "Distribution terminée avec points à signaler "
            f"({', '.join(warning_reasons)})"
            if has_warnings
            else "Distribution terminée avec succès"
        )
        status_label = QLabel(status_text)
        status_label.setObjectName("distributionStatusLabel")
        status_label.setProperty("status", "warning" if has_warnings else "success")
        status_label.setStyleSheet(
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
        content_layout.addWidget(status_label)

        summary_group = QGroupBox("Vue d'ensemble")
        summary_layout = QGridLayout(summary_group)
        self._add_summary_card(
            summary_layout, 0, "Fichiers copiés", result.copied_total, "copiedTotal"
        )
        self._add_summary_card(
            summary_layout,
            1,
            "Fichiers excédentaires",
            result.excess_total,
            "excessTotal",
        )
        used_output_count = sum(count > 0 for count in result.output_counts)
        self._add_summary_card(
            summary_layout,
            2,
            "Destinations utilisées",
            used_output_count,
            "usedOutputCount",
        )
        content_layout.addWidget(summary_group)

        sources_group = QGroupBox("Détail par répertoire source")
        sources_layout = QVBoxLayout(sources_group)
        self.source_table = QTableWidget(len(result.sources), 4)
        self.source_table.setObjectName("sourceProgressTable")
        self.source_table.setHorizontalHeaderLabels(
            ["Répertoire source", "Disponibles", "Copiés", "Durée totale copiée"]
        )
        self.source_table.verticalHeader().setVisible(False)
        self.source_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.source_table.setSelectionMode(QTableWidget.SelectionMode.NoSelection)
        self.source_table.setAlternatingRowColors(True)
        header = self.source_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        for row, source in enumerate(result.sources):
            directory_item = QTableWidgetItem(str(source.directory))
            directory_item.setToolTip(str(source.directory))
            self.source_table.setItem(row, 0, directory_item)
            self.source_table.setItem(row, 1, QTableWidgetItem(str(source.available)))
            self.source_table.setItem(row, 2, QTableWidgetItem(str(source.copied)))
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
            self.source_table.setItem(row, 3, duration_item)
        self._fit_table_height_to_contents(self.source_table)
        sources_layout.addWidget(self.source_table)
        content_layout.addWidget(sources_group)

        destinations_group = QGroupBox("Détail par répertoire de destination")
        destinations_layout = QVBoxLayout(destinations_group)
        self.destination_table = QTableWidget(len(result.output_directories), 3)
        self.destination_table.setObjectName("destinationProgressTable")
        self.destination_table.setHorizontalHeaderLabels(
            ["Répertoire de destination", "Fichiers copiés", "Durée totale"]
        )
        self.destination_table.verticalHeader().setVisible(False)
        self.destination_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.destination_table.setSelectionMode(QTableWidget.SelectionMode.NoSelection)
        self.destination_table.setAlternatingRowColors(True)
        destination_header = self.destination_table.horizontalHeader()
        destination_header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        destination_header.setSectionResizeMode(
            1, QHeaderView.ResizeMode.ResizeToContents
        )
        destination_header.setSectionResizeMode(
            2, QHeaderView.ResizeMode.ResizeToContents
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
            self.destination_table.setItem(row, 0, directory_item)
            self.destination_table.setItem(row, 1, QTableWidgetItem(str(copied)))
            duration_text = format_duration(duration)
            if unreadable_count:
                duration_text += f" (+{unreadable_count} ill.)"
            duration_item = QTableWidgetItem(duration_text)
            if unreadable_count:
                duration_item.setToolTip(
                    f"{unreadable_count} fichier(s) copié(s) n'ont pas de durée lisible. "
                    "La durée affichée est partielle."
                )
            self.destination_table.setItem(row, 2, duration_item)
        self._fit_table_height_to_contents(self.destination_table)
        destinations_layout.addWidget(self.destination_table)
        content_layout.addWidget(destinations_group)

        if result.exhausted_sources:
            exhausted_group = QGroupBox("Sources épuisées avant les autres")
            exhausted_layout = QVBoxLayout(exhausted_group)
            self.exhausted_list = QListWidget()
            self.exhausted_list.setObjectName("exhaustedSourcesList")
            for directory in result.exhausted_sources:
                self.exhausted_list.addItem(str(directory))
            self._fit_list_height_to_contents(self.exhausted_list)
            exhausted_layout.addWidget(self.exhausted_list)
            content_layout.addWidget(exhausted_group)
        else:
            self.exhausted_list = None

        if result.copy_errors:
            errors_group = QGroupBox(f"Erreurs de copie ({len(result.copy_errors)})")
            errors_layout = QVBoxLayout(errors_group)
            self.copy_errors_view = QPlainTextEdit()
            self.copy_errors_view.setObjectName("copyErrorsView")
            self.copy_errors_view.setReadOnly(True)
            self.copy_errors_view.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)
            self.copy_errors_view.setVerticalScrollBarPolicy(
                Qt.ScrollBarPolicy.ScrollBarAlwaysOff
            )
            self.copy_errors_view.setPlainText("\n".join(result.copy_errors))
            self._fit_text_height_to_contents(self.copy_errors_view)
            errors_layout.addWidget(self.copy_errors_view)
            content_layout.addWidget(errors_group)
        else:
            self.copy_errors_view = None

        if result.failed_files:
            failed_label = QLabel(
                "Nombre de fichiers dont la copie a échoué : "
                f"{len(result.failed_files)}"
            )
            failed_label.setObjectName("failedFilesLabel")
            content_layout.addWidget(failed_label)

        content_layout.addStretch()

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        buttons.rejected.connect(self.accept)
        buttons.accepted.connect(self.accept)
        main_layout.addWidget(buttons)

        # Measure the complete report, not the scroll area's size hint:
        # a resizable scroll area otherwise reports only its viewport size.
        content_layout.activate()
        content.adjustSize()
        main_layout.activate()
        screen = self.screen()
        if screen is not None:
            available = screen.availableGeometry()
            margin = 40
            max_width = max(1, available.width() - margin * 2)
            max_height = max(1, available.height() - margin * 2)
            margins = main_layout.contentsMargins()
            desired_width = (
                content.sizeHint().width()
                + margins.left()
                + margins.right()
            )
            desired_height = (
                content.sizeHint().height()
                + buttons.sizeHint().height()
                + main_layout.spacing()
                + margins.top()
                + margins.bottom()
            )
            self.resize(
                min(max(desired_width, 900), max_width),
                min(desired_height, max_height),
            )
        else:
            self.resize(max(900, content.sizeHint().width()), self.sizeHint().height())

    @staticmethod
    def _fit_table_height_to_contents(table: QTableWidget) -> None:
        """Fit a report table to its header and visible rows."""
        table.resizeRowsToContents()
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

    @staticmethod
    def _add_summary_card(
        layout: QGridLayout, column: int, title: str, value: int, object_name: str
    ) -> None:
        card = QFrame()
        card.setObjectName(f"{object_name}Card")
        card.setFrameShape(QFrame.Shape.StyledPanel)
        card.setStyleSheet(
            "QFrame { border: 1px solid palette(mid); border-radius: 6px; }"
        )
        card_layout = QVBoxLayout(card)
        value_label = QLabel(f"{value:,}".replace(",", " "))
        value_label.setObjectName(object_name)
        value_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        value_label.setStyleSheet("font-size: 24px; font-weight: bold;")
        title_label = QLabel(title)
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_label.setWordWrap(True)
        card_layout.addWidget(value_label)
        card_layout.addWidget(title_label)
        layout.addWidget(card, 0, column)
