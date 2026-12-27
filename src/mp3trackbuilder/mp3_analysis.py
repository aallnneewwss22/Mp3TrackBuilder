"""Recursive MP3 inventory and duration analysis."""

from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path

from mutagen import MutagenError
from mutagen.mp3 import MP3


@dataclass(frozen=True)
class Mp3AnalysisResult:
    """File count and readable duration totals for one source directory."""

    file_count: int
    duration_seconds: float
    unreadable_count: int


def collect_mp3_files(directory: Path) -> list[Path]:
    """Collect MP3 files recursively, sorted alphabetically by relative path."""
    files = [
        path
        for path in directory.rglob("*")
        if path.is_file() and path.suffix.lower() == ".mp3"
    ]
    return sorted(
        files,
        key=lambda path: (
            path.name.casefold(),
            path.relative_to(directory).as_posix().casefold(),
        ),
    )


def read_mp3_duration(path: Path) -> float | None:
    """Return an MP3 duration in seconds, or None when it cannot be read."""
    try:
        audio = MP3(path)
        duration = audio.info.length
        if not math.isfinite(duration) or duration < 0:
            raise ValueError("Invalid MP3 duration")
    except (MutagenError, OSError, EOFError, ValueError, TypeError, AttributeError):
        return None
    return duration


def analyze_mp3_directory(directory: Path) -> Mp3AnalysisResult:
    """Count MP3 files and sum the duration of files with readable metadata."""
    files = collect_mp3_files(Path(directory))
    duration_seconds = 0.0
    unreadable_count = 0

    for path in files:
        duration = read_mp3_duration(path)
        if duration is None:
            unreadable_count += 1
        else:
            duration_seconds += duration

    return Mp3AnalysisResult(
        file_count=len(files),
        duration_seconds=duration_seconds,
        unreadable_count=unreadable_count,
    )


def format_duration(duration_seconds: float) -> str:
    """Format a duration as HH:MM:SS, allowing hours greater than 23."""
    total_seconds = round(duration_seconds)
    hours, remainder = divmod(total_seconds, 3600)
    minutes, seconds = divmod(remainder, 60)
    return f"{hours:02d}:{minutes:02d}:{seconds:02d}"
