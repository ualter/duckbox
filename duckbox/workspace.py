import os
import signal
import subprocess
import sys
import tempfile
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

from .errors import DuckBoxError


@contextmanager
def temporary_initialization_file(sql: str) -> Iterator[Path]:
    with tempfile.TemporaryDirectory(prefix="duckbox-") as temporary_directory:
        init_file = Path(temporary_directory) / "init.sql"
        descriptor = os.open(
            init_file,
            os.O_WRONLY | os.O_CREAT | os.O_EXCL,
            0o600,
        )
        with os.fdopen(descriptor, "w", encoding="utf-8") as file:
            file.write(sql)
        yield init_file


def _remove_container(executable: str, container_name: str) -> str | None:
    try:
        result = subprocess.run(
            [executable, "rm", "--force", container_name],
            capture_output=True,
            text=True,
            check=False,
        )
    except OSError as exc:
        return str(exc)

    if result.returncode == 0:
        return None

    detail = (result.stderr or result.stdout).strip()
    if "no such container" in detail.casefold():
        return None
    return detail or f"docker rm exited with status {result.returncode}"


def run_container(
    command: list[str],
    docker_executable: str,
    container_name: str,
) -> int:
    process: subprocess.Popen[bytes] | None = None
    received_signal: int | None = None
    previous_handlers: dict[int, signal.Handlers] = {}
    returncode = 1
    execution_error: OSError | None = None
    cleanup_error: str | None = None

    def forward_signal(signum: int, _frame: object) -> None:
        nonlocal received_signal
        received_signal = signum
        if process is not None and process.poll() is None:
            process.send_signal(signum)

    try:
        for signum in (signal.SIGINT, signal.SIGTERM):
            previous_handlers[signum] = signal.getsignal(signum)
            signal.signal(signum, forward_signal)
        process = subprocess.Popen(command)
        if received_signal is not None and process.poll() is None:
            process.send_signal(received_signal)
        returncode = process.wait()
    except OSError as exc:
        execution_error = exc
    finally:
        for signum, previous_handler in previous_handlers.items():
            signal.signal(signum, previous_handler)
        cleanup_error = _remove_container(docker_executable, container_name)
    if execution_error is not None:
        message = f"Could not start DuckBox container: {execution_error}"
        if cleanup_error:
            message = f"{message}. Cleanup also failed: {cleanup_error}"
        raise DuckBoxError(message) from execution_error

    if cleanup_error:
        print(
            f"Warning: could not remove DuckBox container {container_name}: {cleanup_error}",
            file=sys.stderr,
        )
        if returncode == 0 and received_signal is None:
            returncode = 1

    if received_signal is not None:
        return 128 + received_signal
    if returncode < 0:
        return 128 + abs(returncode)
    return returncode