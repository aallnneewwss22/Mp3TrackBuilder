from pathlib import Path

from PySide6.QtWidgets import QGroupBox, QLabel, QTableWidget

from mp3trackbuilder.distribution import DistributionResult, SourceProgress
from mp3trackbuilder.ui.distribution_report_dialog import DistributionReportDialog


def test_distribution_report_loads_designer_ui_and_populates_report(qtbot):
    result = DistributionResult(
        sources=[
            SourceProgress(
                directory=Path("source-a"),
                available=8,
                copied=5,
                duration_seconds=3720,
                unreadable_duration_count=1,
            ),
            SourceProgress(
                directory=Path("source-b"),
                available=3,
                copied=2,
                duration_seconds=900,
            ),
        ],
        copied_total=7,
        excess_total=4,
        exhausted_sources=[Path("source-b")],
        copy_errors=["source-a/song.mp3 → output/001 - song.mp3 : access denied"],
        failed_files=[Path("source-a/song.mp3")],
        output_counts=[7, 0],
        output_directories=[Path("output-a"), Path("output-b")],
        output_duration_seconds=[4620, 0],
        output_unreadable_duration_counts=[1, 0],
    )

    dialog = DistributionReportDialog(result)
    qtbot.addWidget(dialog)

    status = dialog.findChild(QLabel, "distributionStatusLabel")
    source_table = dialog.findChild(QTableWidget, "sourceProgressTable")
    destination_table = dialog.findChild(QTableWidget, "destinationProgressTable")
    exhausted_group = dialog.findChild(QGroupBox, "exhaustedSourcesGroup")
    errors_group = dialog.findChild(QGroupBox, "copyErrorsGroup")
    failed_label = dialog.findChild(QLabel, "failedFilesLabel")

    assert status is not None
    assert status.text() == (
        "Distribution terminée avec points à signaler "
        "(fichiers excédentaires, sources épuisées prématurément, erreurs de copie, "
        "durées illisibles dans les sources, durées illisibles dans les destinations)"
    )
    assert source_table is not None
    assert source_table.rowCount() == 2
    assert source_table.item(0, 0).text() == "source-a"
    assert source_table.item(0, 1).text() == "8"
    assert source_table.item(0, 2).text() == "5"
    assert "+1 ill." in source_table.item(0, 3).text()
    assert destination_table is not None
    assert destination_table.rowCount() == 2
    assert destination_table.item(0, 0).text() == "output-a"
    assert destination_table.item(0, 1).text() == "7"
    assert "+1 ill." in destination_table.item(0, 2).text()
    assert exhausted_group is not None and exhausted_group.isVisible()
    assert errors_group is not None and errors_group.isVisible()
    assert failed_label is not None
    assert "1" in failed_label.text()


def test_distribution_report_hides_empty_optional_sections(qtbot):
    result = DistributionResult(
        sources=[SourceProgress(directory=Path("source-a"), available=2, copied=2)],
        copied_total=2,
        output_counts=[2],
        output_directories=[Path("output-a")],
        output_duration_seconds=[120],
        output_unreadable_duration_counts=[0],
    )

    dialog = DistributionReportDialog(result)
    qtbot.addWidget(dialog)

    status = dialog.findChild(QLabel, "distributionStatusLabel")
    exhausted_group = dialog.findChild(QGroupBox, "exhaustedSourcesGroup")
    errors_group = dialog.findChild(QGroupBox, "copyErrorsGroup")

    assert status is not None
    assert status.text() == "Distribution terminée avec succès"
    assert exhausted_group is not None and not exhausted_group.isVisible()
    assert errors_group is not None and not errors_group.isVisible()
