import unittest
from pathlib import Path

from duckbox.config import DUCKDB_IMAGE
from duckbox.docker import build_docker_command, new_container_name


class DockerCommandTests(unittest.TestCase):
    def test_builds_restricted_command_with_explicit_cli(self) -> None:
        command = build_docker_command(
            "/usr/bin/docker",
            Path("/tmp/data files"),
            Path("/tmp/init.sql"),
            "duckbox-test-123",
            tty=True,
        )

        self.assertEqual(command[:5], ["/usr/bin/docker", "run", "--rm", "--interactive", "--tty"])
        self.assertIn("--network", command)
        self.assertEqual(command[command.index("--network") + 1], "none")
        self.assertIn("type=bind,source=/tmp/data files,target=/data,readonly", command)
        self.assertIn("type=bind,source=/tmp/init.sql,target=/init.sql,readonly", command)
        self.assertIn(DUCKDB_IMAGE, command)
        self.assertEqual(command[-5:], ["duckdb", "-bail", "-init", "/init.sql", ":memory:"])
        self.assertNotIn("--privileged", command)
        self.assertNotIn("--publish", command)

    def test_omits_tty_when_stdin_is_not_interactive(self) -> None:
        command = build_docker_command(
            "docker",
            Path("/data"),
            Path("/tmp/init.sql"),
            "duckbox-test",
            tty=False,
        )

        self.assertNotIn("--tty", command)
        self.assertIn("--interactive", command)

    def test_container_names_are_unique_and_scoped(self) -> None:
        first = new_container_name()
        second = new_container_name()

        self.assertNotEqual(first, second)
        self.assertRegex(first, r"^duckbox-[0-9a-f]{32}$")
        self.assertRegex(second, r"^duckbox-[0-9a-f]{32}$")


if __name__ == "__main__":
    unittest.main()