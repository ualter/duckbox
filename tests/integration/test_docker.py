import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from duckbox.config import DUCKDB_IMAGE
from duckbox.docker import build_docker_command, new_container_name
from duckbox.errors import DuckBoxError
from duckbox.validation import ensure_image_available, validate_docker_daemon
from duckbox.workspace import temporary_initialization_file


PROJECT_ROOT = Path(__file__).resolve().parents[2]


class DuckDBDockerIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        if shutil.which("docker") is None:
            raise unittest.SkipTest("Docker is required for integration tests")
        try:
            cls.docker_executable = validate_docker_daemon()
            ensure_image_available(cls.docker_executable, DUCKDB_IMAGE)
        except DuckBoxError as exc:
            raise unittest.SkipTest(str(exc)) from exc

    def setUp(self) -> None:
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary_directory.name)
        self.data_directory = self.root / "local data"
        self.data_directory.mkdir()
        (self.data_directory / "customers.csv").write_text(
            "id,name\n1,Ada\n2,Lin\n",
            encoding="utf-8",
        )
        (self.data_directory / "orders.csv").write_text(
            "customer_id,amount\n1,10\n1,15\n2,7\n",
            encoding="utf-8",
        )
        (self.data_directory / "Owner's Data.csv").write_text(
            "code,value\nx,42\n",
            encoding="utf-8",
        )

    def tearDown(self) -> None:
        self.temporary_directory.cleanup()

    def run_duckbox(self, *arguments: str, sql: str = "") -> subprocess.CompletedProcess[str]:
        command = [
            sys.executable,
            "-m",
            "duckbox",
            "--path",
            str(self.data_directory),
            *arguments,
        ]
        return subprocess.run(
            command,
            cwd=PROJECT_ROOT,
            input=sql,
            capture_output=True,
            text=True,
            timeout=90,
            check=False,
        )

    def dockerbox_container_names(self) -> set[str]:
        result = subprocess.run(
            [
                self.docker_executable,
                "container",
                "ls",
                "--all",
                "--filter",
                "name=duckbox-",
                "--format",
                "{{.Names}}",
            ],
            capture_output=True,
            text=True,
            check=True,
        )
        return set(result.stdout.splitlines())

    def duckbox_temp_directories(self) -> set[str]:
        return {path.name for path in Path(tempfile.gettempdir()).glob("duckbox-*")}

    def test_virtual_views_execute_queries_and_join_datasets(self) -> None:
        containers_before = self.dockerbox_container_names()
        temp_directories_before = self.duckbox_temp_directories()

        result = self.run_duckbox(
            sql=(
                "SHOW TABLES;\n"
                "SELECT c.name, SUM(o.amount) AS total "
                "FROM customers c JOIN orders o ON c.id = o.customer_id "
                "GROUP BY c.name ORDER BY c.name;\n"
                "SELECT table_type FROM information_schema.tables "
                "WHERE table_name = 'customers';\n"
                "SELECT value FROM owner_s_data;\n"
            )
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("[OK] Workspace ready", result.stdout)
        self.assertIn("customers", result.stdout)
        self.assertIn("Ada", result.stdout)
        self.assertIn("25", result.stdout)
        self.assertIn("VIEW", result.stdout)
        self.assertIn("42", result.stdout)
        self.assertIn("[OK] Workspace closed", result.stdout)
        self.assertEqual(self.dockerbox_container_names(), containers_before)
        self.assertEqual(self.duckbox_temp_directories(), temp_directories_before)

    def test_materialized_tables_allow_session_changes_only(self) -> None:
        source = self.data_directory / "customers.csv"
        original = source.read_text(encoding="utf-8")

        result = self.run_duckbox(
            "--materialize",
            sql=(
                "UPDATE customers SET name = 'Changed' WHERE id = 1;\n"
                "SELECT name FROM customers WHERE id = 1;\n"
                "SELECT table_type FROM information_schema.tables "
                "WHERE table_name = 'customers';\n"
            ),
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Changed", result.stdout)
        self.assertIn("BASE TABLE", result.stdout)
        self.assertEqual(source.read_text(encoding="utf-8"), original)

        next_session = self.run_duckbox(
            "--materialize",
            sql="SELECT name FROM customers WHERE id = 1;\n",
        )
        self.assertEqual(next_session.returncode, 0, next_session.stderr)
        self.assertIn("Ada", next_session.stdout)

    def test_invalid_csv_fails_before_ready_and_cleans_up(self) -> None:
        (self.data_directory / "broken.csv").write_bytes(b"id,value\n1,\xff\n")
        containers_before = self.dockerbox_container_names()
        temp_directories_before = self.duckbox_temp_directories()

        result = self.run_duckbox("--materialize")

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("broken.csv", result.stderr)
        self.assertNotIn("[OK] Workspace ready", result.stdout)
        self.assertEqual(self.dockerbox_container_names(), containers_before)
        self.assertEqual(self.duckbox_temp_directories(), temp_directories_before)

    def test_initialization_sql_failure_stops_before_ready(self) -> None:
        containers_before = self.dockerbox_container_names()
        init_sql = (
            "SELECT * FROM __duckbox_missing_relation__;\n"
            "SELECT '[OK] Workspace ready';\n"
        )
        container_name = new_container_name()

        with temporary_initialization_file(init_sql) as init_file:
            command = build_docker_command(
                self.docker_executable,
                self.data_directory,
                init_file,
                container_name,
                tty=False,
            )
            result = subprocess.run(
                command,
                input="",
                capture_output=True,
                text=True,
                timeout=90,
                check=False,
            )

        self.assertNotEqual(result.returncode, 0)
        self.assertNotIn("[OK] Workspace ready", result.stdout)
        self.assertIn("does not exist", result.stderr)
        self.assertFalse(init_file.exists())
        self.assertEqual(self.dockerbox_container_names(), containers_before)

    def test_read_only_mount_blocks_writes_to_source_directory(self) -> None:
        result = self.run_duckbox(
            "--materialize",
            sql="COPY customers TO '/data/export.csv';\n",
        )

        self.assertNotEqual(result.returncode, 0)
        self.assertFalse((self.data_directory / "export.csv").exists())
        self.assertIn("read-only", result.stderr.casefold())
        self.assertTrue((self.data_directory / "customers.csv").is_file())


if __name__ == "__main__":
    unittest.main()