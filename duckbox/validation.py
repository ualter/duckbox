import os
import shutil
import subprocess
from pathlib import Path

from .config import DUCKDB_IMAGE
from .errors import DuckBoxError


def resolve_dataset_directory(path: str | Path) -> Path:
    try:
        resolved = Path(path).expanduser().resolve(strict=True)
    except (OSError, RuntimeError) as exc:
        raise DuckBoxError(f"Dataset directory does not exist or cannot be resolved: {path}") from exc

    if not resolved.is_dir():
        raise DuckBoxError(f"Dataset path is not a directory: {resolved}")
    if not os.access(resolved, os.R_OK | os.X_OK):
        raise DuckBoxError(f"Dataset directory is not readable: {resolved}")
    return resolved


def validate_docker_daemon() -> str:
    executable = shutil.which("docker")
    if executable is None:
        raise DuckBoxError("Docker was not found. Install Docker and make it available on PATH.")

    try:
        result = subprocess.run(
            [executable, "info"],
            capture_output=True,
            text=True,
            check=False,
        )
    except OSError as exc:
        raise DuckBoxError(f"Could not run Docker: {exc}") from exc

    if result.returncode != 0:
        detail = (result.stderr or result.stdout).strip()
        message = "Docker daemon is unavailable or access was denied. Start Docker and check your user permissions."
        if detail:
            message = f"{message} Details: {detail}"
        raise DuckBoxError(message)
    return executable


def ensure_image_available(
    executable: str,
    image: str = DUCKDB_IMAGE,
) -> None:
    try:
        inspect = subprocess.run(
            [executable, "image", "inspect", image],
            capture_output=True,
            text=True,
            check=False,
        )
    except OSError as exc:
        raise DuckBoxError(f"Could not inspect Docker image {image}: {exc}") from exc

    if inspect.returncode == 0:
        return

    try:
        pull = subprocess.run(
            [executable, "pull", image],
            capture_output=True,
            text=True,
            check=False,
        )
    except OSError as exc:
        raise DuckBoxError(f"Could not pull Docker image {image}: {exc}") from exc

    if pull.returncode != 0:
        detail = (pull.stderr or pull.stdout).strip()
        message = f"Could not retrieve Docker image {image}. Check registry access and try again."
        if detail:
            message = f"{message} Details: {detail}"
        raise DuckBoxError(message)