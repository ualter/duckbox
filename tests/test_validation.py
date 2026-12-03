import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from duckbox.errors import DuckBoxError
from duckbox.validation import (
    ensure_image_available,
    resolve_dataset_directory,
    validate_docker_daemon,
)


class DatasetPathTests(unittest.TestCase):
    def test_expands_home_and_resolves_path(self) -> None:
        with tempfile.TemporaryDirectory() as home:
            data_path = Path(home) / "datasets"
            data_path.mkdir()
            with patch.dict(os.environ, {"HOME": home}):
                resolved = resolve_dataset_directory("~/datasets")

        self.assertEqual(resolved, data_path.resolve())

    def test_rejects_missing_path(self) -> None:
        with self.assertRaisesRegex(DuckBoxError, "does not exist"):
            resolve_dataset_directory("/path/that/does/not/exist")

    def test_rejects_file_path(self) -> None:
        with tempfile.NamedTemporaryFile() as file:
            with self.assertRaisesRegex(DuckBoxError, "not a directory"):
                resolve_dataset_directory(file.name)

    def test_rejects_unreadable_directory(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            with patch("duckbox.validation.os.access", return_value=False):
                with self.assertRaisesRegex(DuckBoxError, "not readable"):
                    resolve_dataset_directory(directory)


class DockerValidationTests(unittest.TestCase):
    @patch("duckbox.validation.shutil.which", return_value=None)
    def test_reports_missing_docker(self, _which: object) -> None:
        with self.assertRaisesRegex(DuckBoxError, "Docker was not found"):
            validate_docker_daemon()

    @patch("duckbox.validation.subprocess.run")
    @patch("duckbox.validation.shutil.which", return_value="/usr/bin/docker")
    def test_reports_daemon_permission_failure(
        self,
        _which: object,
        run: object,
    ) -> None:
        run.return_value = subprocess.CompletedProcess(
            args=["docker", "info"],
            returncode=1,
            stdout="",
            stderr="permission denied",
        )

        with self.assertRaisesRegex(DuckBoxError, "user permissions"):
            validate_docker_daemon()

    @patch("duckbox.validation.subprocess.run")
    @patch("duckbox.validation.shutil.which", return_value="/usr/bin/docker")
    def test_returns_docker_executable_when_daemon_is_available(
        self,
        _which: object,
        run: object,
    ) -> None:
        run.return_value = subprocess.CompletedProcess(
            args=["docker", "info"],
            returncode=0,
            stdout="Docker is ready",
            stderr="",
        )

        self.assertEqual(validate_docker_daemon(), "/usr/bin/docker")
        self.assertEqual(run.call_args.args[0], ["/usr/bin/docker", "info"])

    @patch("duckbox.validation.subprocess.run")
    def test_reuses_cached_image(self, run: object) -> None:
        run.return_value = subprocess.CompletedProcess(
            args=["docker", "image", "inspect"],
            returncode=0,
            stdout="[]",
            stderr="",
        )

        ensure_image_available("/usr/bin/docker")

        self.assertEqual(run.call_count, 1)
        self.assertEqual(run.call_args.args[0], ["/usr/bin/docker", "image", "inspect", "duckdb/duckdb:2.0.1"])

    @patch("duckbox.validation.subprocess.run")
    def test_pulls_missing_image(self, run: object) -> None:
        run.side_effect = [
            subprocess.CompletedProcess(args=[], returncode=1, stdout="", stderr="missing"),
            subprocess.CompletedProcess(args=[], returncode=0, stdout="pulled", stderr=""),
        ]

        ensure_image_available("/usr/bin/docker")

        self.assertEqual(run.call_count, 2)
        self.assertEqual(run.call_args.args[0], ["/usr/bin/docker", "pull", "duckdb/duckdb:2.0.1"])

    @patch("duckbox.validation.subprocess.run")
    def test_reports_image_pull_failure(self, run: object) -> None:
        run.side_effect = [
            subprocess.CompletedProcess(args=[], returncode=1, stdout="", stderr="missing"),
            subprocess.CompletedProcess(args=[], returncode=1, stdout="", stderr="registry denied"),
        ]

        with self.assertRaisesRegex(DuckBoxError, "registry access"):
            ensure_image_available("/usr/bin/docker")


if __name__ == "__main__":
    unittest.main()