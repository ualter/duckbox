import sys
import uuid
from pathlib import Path

from .config import DATA_MOUNT_PATH, DUCKDB_IMAGE, INIT_MOUNT_PATH


def new_container_name() -> str:
    return f"duckbox-{uuid.uuid4().hex}"


def build_docker_command(
    executable: str,
    data_directory: Path,
    init_file: Path,
    container_name: str,
    tty: bool | None = None,
) -> list[str]:
    if tty is None:
        tty = sys.stdin.isatty()

    command = [executable, "run", "--rm", "--interactive"]
    if tty:
        command.append("--tty")
    command.extend(
        [
            "--name",
            container_name,
            "--network",
            "none",
            "--mount",
            f"type=bind,source={data_directory},target={DATA_MOUNT_PATH},readonly",
            "--mount",
            f"type=bind,source={init_file},target={INIT_MOUNT_PATH},readonly",
            DUCKDB_IMAGE,
            "duckdb",
            "-bail",
            "-init",
            INIT_MOUNT_PATH,
            ":memory:",
        ]
    )
    return command