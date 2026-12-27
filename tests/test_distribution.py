from pathlib import Path

import pytest

from mp3trackbuilder.distribution import (
    DistributionError,
    distribute_mp3_files,
)


def make_source(directory: Path, filenames: list[str]) -> Path:
    directory.mkdir()
    for filename in filenames:
        path = directory / filename
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(filename, encoding="utf-8")
    return directory


def test_distribution_round_robins_sources_and_numbers_each_output(tmp_path):
    source_one = make_source(tmp_path / "source_one", ["b.mp3", "a.mp3"])
    source_two = make_source(tmp_path / "source_two", ["d.mp3", "c.mp3"])
    output_one = tmp_path / "output_one"
    output_two = tmp_path / "output_two"
    output_one.mkdir()
    output_two.mkdir()

    result = distribute_mp3_files([source_one, source_two], [output_one, output_two], 2)

    assert result.copied_total == 4
    assert result.excess_total == 0
    assert result.output_directories == [output_one.resolve(), output_two.resolve()]
    assert result.output_counts == [2, 2]
    assert result.sources[0].copied == 2
    assert result.sources[1].copied == 2
    assert sorted(path.name for path in output_one.iterdir()) == [
        "001 - a.mp3",
        "002 - c.mp3",
    ]
    assert sorted(path.name for path in output_two.iterdir()) == [
        "001 - b.mp3",
        "002 - d.mp3",
    ]
    assert (source_one / "a.mp3").exists()
    assert (source_two / "c.mp3").exists()


def test_distribution_skips_exhausted_source_and_reports_it(tmp_path):
    source_one = make_source(tmp_path / "source_one", ["one.mp3"])
    source_two = make_source(
        tmp_path / "source_two", ["one.mp3", "two.mp3", "three.mp3"]
    )
    output = tmp_path / "output"
    output.mkdir()

    result = distribute_mp3_files([source_one, source_two], [output], 4)

    assert result.copied_total == 4
    assert result.excess_total == 0
    assert result.exhausted_sources == [source_one]
    assert [item.copied for item in result.sources] == [1, 3]


def test_distribution_reports_empty_source(tmp_path):
    source_one = make_source(tmp_path / "source_one", [])
    source_two = make_source(tmp_path / "source_two", ["one.mp3"])
    output = tmp_path / "output"
    output.mkdir()

    result = distribute_mp3_files([source_one, source_two], [output], 5)

    assert result.exhausted_sources == [source_one]
    assert result.copied_total == 1


def test_distribution_reports_capacity_excess_without_modifying_sources(tmp_path):
    source_one = make_source(tmp_path / "source_one", ["1.mp3", "2.mp3", "3.mp3"])
    source_two = make_source(tmp_path / "source_two", ["1.mp3", "2.mp3", "3.mp3"])
    output = tmp_path / "output"
    output.mkdir()

    result = distribute_mp3_files([source_one, source_two], [output], 2)

    assert result.copied_total == 2
    assert result.excess_total == 4
    assert [item.copied for item in result.sources] == [1, 1]
    assert len(list(source_one.glob("*.mp3"))) == 3
    assert len(list(source_two.glob("*.mp3"))) == 3


def test_distribution_refuses_non_empty_output_before_copying(tmp_path):
    source = make_source(tmp_path / "source", ["one.mp3"])
    output_one = tmp_path / "output_one"
    output_two = tmp_path / "output_two"
    output_one.mkdir()
    output_two.mkdir()
    existing = output_two / "existing.txt"
    existing.write_text("keep", encoding="utf-8")

    with pytest.raises(DistributionError, match="n'est pas vide"):
        distribute_mp3_files([source], [output_one, output_two], 5)

    assert list(output_one.iterdir()) == []
    assert existing.read_text(encoding="utf-8") == "keep"


def test_distribution_refuses_duplicate_or_nested_directories(tmp_path):
    source = make_source(tmp_path / "source", ["one.mp3"])
    nested_output = source / "output"
    nested_output.mkdir()

    with pytest.raises(DistributionError, match="imbriqués"):
        distribute_mp3_files([source], [nested_output], 5)


def test_distribution_handles_uppercase_extension_and_nested_files(tmp_path):
    source = make_source(
        tmp_path / "source", ["nested/track.MP3", "root.mp3", "ignored.txt"]
    )
    output = tmp_path / "output"
    output.mkdir()

    result = distribute_mp3_files([source], [output], 5)

    assert result.copied_total == 2
    assert sorted(path.name for path in output.iterdir()) == [
        "001 - root.mp3",
        "002 - track.MP3",
    ]


def test_distribution_requires_positive_capacity(tmp_path):
    source = make_source(tmp_path / "source", ["one.mp3"])
    output = tmp_path / "output"
    output.mkdir()

    with pytest.raises(DistributionError, match="supérieure à zéro"):
        distribute_mp3_files([source], [output], 0)


def test_distribution_reports_copy_errors_and_removes_partial_files(
    tmp_path, monkeypatch
):
    from mp3trackbuilder import distribution

    source = make_source(tmp_path / "source", ["one.mp3"])
    output = tmp_path / "output"
    output.mkdir()

    def fail_copy(*args, **kwargs):
        raise OSError("simulated copy failure")

    monkeypatch.setattr(distribution.shutil, "copyfileobj", fail_copy)

    result = distribute_mp3_files([source], [output], 5)

    assert result.copied_total == 0
    assert result.excess_total == 0
    assert result.failed_files == [source / "one.mp3"]
    assert len(result.copy_errors) == 1
    assert list(output.iterdir()) == []


def test_distribution_accumulates_durations_per_output_directory(tmp_path, monkeypatch):
    from mp3trackbuilder import distribution

    source = make_source(
        tmp_path / "source", ["a-first.mp3", "b-unreadable.mp3", "c-last.mp3"]
    )
    output_one = tmp_path / "output_one"
    output_two = tmp_path / "output_two"
    output_one.mkdir()
    output_two.mkdir()

    durations = {"a-first.mp3": 61.2, "b-unreadable.mp3": None, "c-last.mp3": 3661.0}
    monkeypatch.setattr(
        distribution,
        "read_mp3_duration",
        lambda path: durations[path.name.split(" - ", 1)[1]],
    )

    result = distribute_mp3_files([source], [output_one, output_two], 2)

    assert result.output_counts == [2, 1]
    assert result.output_duration_seconds == pytest.approx([61.2, 3661.0])
    assert result.output_unreadable_duration_counts == [1, 0]
    assert result.sources[0].duration_seconds == pytest.approx(3722.2)
    assert result.sources[0].unreadable_duration_count == 1
