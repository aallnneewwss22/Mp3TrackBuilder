"""MP3 distribution services for Mp3TrackBuilder."""

from __future__ import annotations

import os
import shutil
from dataclasses import dataclass, field
from pathlib import Path

from mp3trackbuilder.directory_shortcuts import is_directory_shortcut
from mp3trackbuilder.mp3_analysis import collect_mp3_files, read_mp3_duration


class DistributionError(ValueError):
    """Raised when distribution preconditions are not satisfied."""


@dataclass
class SourceProgress:
    """Distribution progress for one source directory."""

    directory: Path
    available: int
    copied: int = 0
    duration_seconds: float = 0.0
    unreadable_duration_count: int = 0


@dataclass
class DistributionResult:
    """Summary of a completed MP3 distribution."""

    sources: list[SourceProgress]
    copied_total: int = 0
    excess_total: int = 0
    exhausted_sources: list[Path] = field(default_factory=list)
    copy_errors: list[str] = field(default_factory=list)
    failed_files: list[Path] = field(default_factory=list)
    output_counts: list[int] = field(default_factory=list)
    output_directories: list[Path] = field(default_factory=list)
    output_duration_seconds: list[float] = field(default_factory=list)
    output_unreadable_duration_counts: list[int] = field(default_factory=list)


def _validate_directories(
    sources: list[Path], outputs: list[Path], files_per_output: int
) -> None:
    if not sources:
        raise DistributionError("Aucun répertoire source valide n'est sélectionné.")
    if not outputs:
        raise DistributionError(
            "Aucun répertoire de destination valide n'est sélectionné."
        )
    if files_per_output <= 0:
        raise DistributionError(
            "La capacité par répertoire de destination doit être supérieure à zéro."
        )

    all_directories = sources + outputs
    normalized = [
        Path(os.path.normcase(str(path.resolve()))) for path in all_directories
    ]
    if len(set(normalized)) != len(normalized):
        raise DistributionError("Un même répertoire est utilisé plusieurs fois.")

    for index, first in enumerate(all_directories):
        for second in all_directories[index + 1 :]:
            if first in second.parents or second in first.parents:
                raise DistributionError(
                    "Les répertoires sélectionnés ne doivent pas être imbriqués."
                )

    for directory in sources:
        if not directory.is_dir():
            raise DistributionError(f"Le répertoire source n'existe pas : {directory}")
    for directory in outputs:
        if not directory.is_dir():
            raise DistributionError(
                f"Le répertoire de destination n'existe pas : {directory}"
            )
        try:
            has_content = any(
                not is_directory_shortcut(child) for child in directory.iterdir()
            )
        except OSError:
            raise
        if not has_content:
            continue
        raise DistributionError(
            "Le répertoire de destination n'est pas vide : "
            f"{directory}. Aucun fichier n'a été copié."
        )


def _copy_without_overwrite(source: Path, destination: Path) -> None:
    """Copy a file while refusing to replace an existing destination file."""
    created_destination = False
    try:
        with (
            source.open("rb") as source_stream,
            destination.open("xb") as destination_stream,
        ):
            created_destination = True
            shutil.copyfileobj(source_stream, destination_stream)
        shutil.copystat(source, destination)
    except OSError:
        if created_destination:
            destination.unlink(missing_ok=True)
        raise


def _run_distribution(
    source_directories: list[Path],
    output_directories: list[Path],
    files_per_output_directory: int,
    *,
    preview: bool,
) -> DistributionResult:
    """Calculate a distribution, optionally without writing destination files."""
    sources = [
        Path(directory).expanduser().resolve() for directory in source_directories
    ]
    outputs = [
        Path(directory).expanduser().resolve() for directory in output_directories
    ]
    _validate_directories(sources, outputs, files_per_output_directory)

    source_files = [collect_mp3_files(directory) for directory in sources]
    progress = [
        SourceProgress(directory=directory, available=len(files))
        for directory, files in zip(sources, source_files)
    ]
    positions = [0] * len(sources)
    exhausted_sources: list[Path] = [
        item.directory for item in progress if item.available == 0
    ]
    output_counts = [0] * len(outputs)
    output_duration_seconds = [0.0] * len(outputs)
    output_unreadable_duration_counts = [0] * len(outputs)
    copy_errors: list[str] = []
    failed_files: list[Path] = []
    copied_total = 0
    output_index = 0

    while output_index < len(outputs):
        if all(
            positions[index] >= len(files) for index, files in enumerate(source_files)
        ):
            break

        made_progress = False
        for source_index, files in enumerate(source_files):
            if output_index >= len(outputs):
                break

            if positions[source_index] >= len(files):
                if (
                    any(
                        positions[index] < len(source_files[index])
                        for index in range(len(source_files))
                        if index != source_index
                    )
                    and progress[source_index].directory not in exhausted_sources
                ):
                    exhausted_sources.append(progress[source_index].directory)
                continue

            source_file = files[positions[source_index]]
            output_number = output_counts[output_index] + 1
            destination_file = (
                outputs[output_index] / f"{output_number:03d} - {source_file.name}"
            )
            positions[source_index] += 1
            made_progress = True

            if not preview:
                try:
                    _copy_without_overwrite(source_file, destination_file)
                except OSError as error:
                    copy_errors.append(
                        f"{source_file} → {destination_file} : {error}"
                    )
                    failed_files.append(source_file)
                    continue

            progress[source_index].copied += 1
            copied_total += 1
            output_counts[output_index] += 1
            duration = read_mp3_duration(source_file if preview else destination_file)
            if duration is None:
                progress[source_index].unreadable_duration_count += 1
                output_unreadable_duration_counts[output_index] += 1
            else:
                progress[source_index].duration_seconds += duration
                output_duration_seconds[output_index] += duration
            if output_counts[output_index] >= files_per_output_directory:
                output_index += 1

        if not made_progress:
            break

    for index, files in enumerate(source_files):
        has_remaining_other_source = any(
            positions[other_index] < len(other_files)
            for other_index, other_files in enumerate(source_files)
            if other_index != index
        )
        if (
            positions[index] >= len(files)
            and has_remaining_other_source
            and progress[index].directory not in exhausted_sources
        ):
            exhausted_sources.append(progress[index].directory)

    excess_total = sum(
        len(files) - positions[index] for index, files in enumerate(source_files)
    )
    return DistributionResult(
        sources=progress,
        copied_total=copied_total,
        excess_total=excess_total,
        exhausted_sources=exhausted_sources,
        copy_errors=copy_errors,
        failed_files=failed_files,
        output_counts=output_counts,
        output_directories=outputs,
        output_duration_seconds=output_duration_seconds,
        output_unreadable_duration_counts=output_unreadable_duration_counts,
    )


def distribute_mp3_files(
    source_directories: list[Path],
    output_directories: list[Path],
    files_per_output_directory: int,
) -> DistributionResult:
    """Copy MP3 files round-robin from sources into numbered output folders."""
    return _run_distribution(
        source_directories,
        output_directories,
        files_per_output_directory,
        preview=False,
    )


def preview_mp3_distribution(
    source_directories: list[Path],
    output_directories: list[Path],
    files_per_output_directory: int,
) -> DistributionResult:
    """Project a distribution without creating or changing any destination file."""
    return _run_distribution(
        source_directories,
        output_directories,
        files_per_output_directory,
        preview=True,
    )
