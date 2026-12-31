from pathlib import Path

from mp3trackbuilder.distribution import DistributionResult, SourceProgress
from mp3trackbuilder.ui.compact_distribution_report_dialog import (
    CompactDistributionReportDialog,
)


def test_compact_report_uses_directory_names_and_content_sized_columns(
    qtbot, tmp_path
):
    source = tmp_path / "long" / "source"
    output = tmp_path / "another" / "destination"
    result = DistributionResult(
        sources=[
            SourceProgress(
                directory=source,
                available=3,
                copied=2,
                duration_seconds=125,
            )
        ],
        copied_total=2,
        excess_total=1,
        output_counts=[2],
        output_directories=[output],
        output_duration_seconds=[125],
        output_unreadable_duration_counts=[0],
    )

    dialog = CompactDistributionReportDialog(result)
    qtbot.addWidget(dialog)

    assert not dialog.isModal()
    assert dialog.source_table.item(0, 0).text() == "source"
    assert dialog.source_table.item(0, 0).toolTip() == str(source)
    assert dialog.destination_table.item(0, 0).text() == "destination"
    assert dialog.destination_table.item(0, 0).toolTip() == str(output)
    assert dialog.source_table.item(0, 3).text() == "00:02:05"
    assert dialog.summary_label.text() == (
        "2 prévus · 1 excédentaires · 1/1 destinations utilisées"
    )
    assert dialog.status_label.text() == "Prévision avec points à signaler"
    assert dialog.source_table.width() == (
        sum(
            dialog.source_table.columnWidth(column)
            for column in range(dialog.source_table.columnCount())
        )
        + 2 * dialog.source_table.frameWidth()
        + 2
    )


def test_compact_report_displays_reason_when_preview_is_unavailable(qtbot):
    dialog = CompactDistributionReportDialog(None, error_message="Aucun répertoire source")
    qtbot.addWidget(dialog)

    assert dialog.status_label.text() == "Prévision indisponible"
    assert dialog.summary_label.text() == "Aucun répertoire source"
    assert not dialog.source_table.isVisible()
    assert not dialog.destination_table.isVisible()
