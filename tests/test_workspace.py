import signal
import subprocess
import unittest
from contextlib import redirect_stderr
from io import StringIO
from pathlib import Path
from unittest.mock import Mock, patch

from duckbox.errors import DuckBoxError
from duckbox.workspace import run_container, temporary_initialization_file


class TemporaryInitializationTests(unittest.TestCase):
    def test_file_is_private_and_removed_after_context(self) -> None:
        with temporary_initialization_file("SELECT 1;") as init_file:
            self.assertTrue(init_file.is_file())
            self.assertEqual(init_file.read_text(encoding="utf-8"), "SELECT 1;")
            self.assertEqual(init_file.stat().st_mode & 0o777, 0o600)

        self.assertFalse(init_file.exists())


class WorkspaceLifecycleTests(unittest.TestCase):
    @patch("duckbox.workspace.subprocess.run")
    @patch("duckbox.workspace.subprocess.Popen")
    def test_preserves_container_exit_status_and_removes_only_named_container(
        self,
        popen: Mock,
        run: Mock,
    ) -> None:
        process = Mock()
        process.wait.return_value = 7
        popen.return_value = process
        run.return_value = subprocess.CompletedProcess(
            args=[], returncode=0, stdout="", stderr=""
        )

        result = run_container(["docker", "run"], "docker", "duckbox-unique")

        self.assertEqual(result, 7)
        self.assertEqual(run.call_args.args[0], ["docker", "rm", "--force", "duckbox-unique"])

    @patch("duckbox.workspace.subprocess.run")
    @patch("duckbox.workspace.subprocess.Popen", side_effect=OSError("exec denied"))
    def test_reports_startup_error_and_attempts_scoped_cleanup(
        self,
        _popen: Mock,
        run: Mock,
    ) -> None:
        run.return_value = subprocess.CompletedProcess(
            args=[], returncode=1, stdout="", stderr="No such container"
        )

        with self.assertRaisesRegex(DuckBoxError, "Could not start DuckBox container"):
            run_container(["docker", "run"], "docker", "duckbox-unique")

        self.assertEqual(run.call_args.args[0], ["docker", "rm", "--force", "duckbox-unique"])

    @patch("duckbox.workspace.subprocess.run")
    @patch("duckbox.workspace.subprocess.Popen")
    def test_reports_cleanup_failure_without_changing_exit_status(
        self,
        popen: Mock,
        run: Mock,
    ) -> None:
        process = Mock()
        process.wait.return_value = 9
        popen.return_value = process
        run.return_value = subprocess.CompletedProcess(
            args=[], returncode=1, stdout="", stderr="permission denied"
        )
        output = StringIO()

        with redirect_stderr(output):
            result = run_container(["docker", "run"], "docker", "duckbox-unique")

        self.assertEqual(result, 9)
        self.assertIn("could not remove DuckBox container", output.getvalue())

    @patch("duckbox.workspace.signal.signal")
    @patch("duckbox.workspace.signal.getsignal", return_value=signal.SIG_DFL)
    @patch("duckbox.workspace.subprocess.run")
    @patch("duckbox.workspace.subprocess.Popen")
    def test_forwards_termination_signal_and_returns_signal_status(
        self,
        popen: Mock,
        run: Mock,
        _getsignal: Mock,
        set_signal: Mock,
    ) -> None:
        handlers: dict[int, object] = {}

        def capture_handler(signum: int, handler: object) -> object:
            handlers[signum] = handler
            return signal.SIG_DFL

        set_signal.side_effect = capture_handler
        process = Mock()
        process.poll.return_value = None

        def terminate_during_wait() -> int:
            handler = handlers[signal.SIGTERM]
            handler(signal.SIGTERM, None)
            return 0

        process.wait.side_effect = terminate_during_wait
        popen.return_value = process
        run.return_value = subprocess.CompletedProcess(
            args=[], returncode=0, stdout="", stderr=""
        )

        result = run_container(["docker", "run"], "docker", "duckbox-unique")

        self.assertEqual(result, 128 + signal.SIGTERM)
        process.send_signal.assert_called_once_with(signal.SIGTERM)


if __name__ == "__main__":
    unittest.main()