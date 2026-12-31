from pathlib import Path

from mp3trackbuilder import distribution


def test_preview_projects_distribution_without_writing_to_output_directories(
    monkeypatch, tmp_path
):
    source_one = tmp_path / "source_one"
    source_two = tmp_path / "source_two"
    output_one = tmp_path / "output_one"
    output_two = tmp_path / "output_two"
    for directory in (source_one, source_two, output_one, output_two):
        directory.mkdir()

    (source_one / "rock.mp3").write_text("rock", encoding="utf-8")
    (source_two / "jazz.mp3").write_text("jazz", encoding="utf-8")
    existing = output_one / "keep.txt"
    existing.write_text("keep", encoding="utf-8")
    monkeypatch.setattr(distribution, "read_mp3_duration", lambda _path: 60.0)

    result = distribution.preview_mp3_distribution(
        [source_one, source_two], [output_one, output_two], 1
    )

    assert result.copied_total == 2
    assert result.output_counts == [1, 1]
    assert result.output_duration_seconds == [60.0, 60.0]
    assert [source.copied for source in result.sources] == [1, 1]
    assert existing.read_text(encoding="utf-8") == "keep"
    assert sorted(path.name for path in output_one.iterdir()) == ["keep.txt"]
    assert list(output_two.iterdir()) == []


def test_preview_accepts_non_empty_output_directories(monkeypatch, tmp_path):
    source = tmp_path / "source"
    output = tmp_path / "output"
    source.mkdir()
    output.mkdir()
    (source / "track.mp3").write_text("audio", encoding="utf-8")
    marker = output / "existing.txt"
    marker.write_text("preserve", encoding="utf-8")
    monkeypatch.setattr(distribution, "read_mp3_duration", lambda _path: 12.0)

    result = distribution.preview_mp3_distribution([source], [output], 1)

    assert result.copied_total == 1
    assert result.excess_total == 0
    assert marker.read_text(encoding="utf-8") == "preserve"
    assert list(output.iterdir()) == [marker]
