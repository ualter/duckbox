import os
from pathlib import Path

from .errors import DuckBoxError


def discover_csv_files(directory: Path) -> list[Path]:
    try:
        with os.scandir(directory) as entries:
            files = [
                directory / entry.name
                for entry in entries
                if entry.is_file(follow_symlinks=False)
                and Path(entry.name).suffix.casefold() == ".csv"
            ]
    except OSError as exc:
        raise DuckBoxError(f"Could not read dataset directory {directory}: {exc}") from exc

    files.sort(key=lambda path: (path.name.casefold(), path.name))
    if not files:
        raise DuckBoxError(f"No CSV datasets found in {directory}.")
    return files