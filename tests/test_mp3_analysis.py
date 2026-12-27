from types import SimpleNamespace

import pytest

from mp3trackbuilder import mp3_analysis


def make_mp3_files(directory, filenames):
    directory.mkdir()
    for filename in filenames:
        path = directory / filename
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b"test data")
    return directory


def test_analysis_counts_mp3_recursively_and_sums_readable_durations(
    tmp_path, monkeypatch
):
    source = make_mp3_files(
        tmp_path / "source",
        ["root.mp3", "nested/second.MP3", "nested/ignored.txt"],
    )
    durations = {"root.mp3": 61.4, "second.MP3": 125.2}

    def fake_mp3(path):
        return SimpleNamespace(info=SimpleNamespace(length=durations[path.name]))

    monkeypatch.setattr(mp3_analysis, "MP3", fake_mp3)

    result = mp3_analysis.analyze_mp3_directory(source)

    assert result.file_count == 2
    assert result.duration_seconds == pytest.approx(186.6)
    assert result.unreadable_count == 0


def test_analysis_counts_files_with_unreadable_durations(tmp_path, monkeypatch):
    source = make_mp3_files(
        tmp_path / "source", ["valid.mp3", "nested/corrupt.mp3", "ignored.txt"]
    )

    def fake_mp3(path):
        if path.name == "corrupt.mp3":
            raise mp3_analysis.MutagenError("invalid MP3")
        return SimpleNamespace(info=SimpleNamespace(length=90.0))

    monkeypatch.setattr(mp3_analysis, "MP3", fake_mp3)

    result = mp3_analysis.analyze_mp3_directory(source)

    assert result.file_count == 2
    assert result.duration_seconds == 90.0
    assert result.unreadable_count == 1


def test_analysis_reports_empty_directory(tmp_path):
    source = tmp_path / "empty"
    source.mkdir()

    result = mp3_analysis.analyze_mp3_directory(source)

    assert result.file_count == 0
    assert result.duration_seconds == 0
    assert result.unreadable_count == 0


def test_format_duration_keeps_hours_above_one_day():
    assert mp3_analysis.format_duration(90061.4) == "25:01:01"
