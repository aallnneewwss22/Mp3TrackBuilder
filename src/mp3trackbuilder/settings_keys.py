"""Mp3TrackBuilder-specific QSettings keys."""

INPUT_COUNT_KEY = "directories/input_count"
OUTPUT_COUNT_KEY = "directories/output_count"
FILES_PER_OUTPUT_DIRECTORY_KEY = "distribution/files_per_output_directory"


def input_directory_key(position: int) -> str:
    """Return the QSettings key for an input directory path."""
    return f"directories/input/{position}"


def output_directory_key(position: int) -> str:
    """Return the QSettings key for an output directory path."""
    return f"directories/output/{position}"
