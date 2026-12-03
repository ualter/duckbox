import tempfile
import unittest
from pathlib import Path

from duckbox.discovery import discover_csv_files
from duckbox.errors import DuckBoxError


class CsvDiscoveryTests(unittest.TestCase):
    def test_discovers_csv_extensions_case_insensitively(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            directory = Path(temporary_directory)
            for name in ("data.csv", "UPPER.CSV", "ignore.tsv"):
                (directory / name).touch()

            files = discover_csv_files(directory)

        self.assertEqual([path.name for path in files], ["data.csv", "UPPER.CSV"])

    def test_sorts_files_deterministically_and_does_not_recurse(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            directory = Path(temporary_directory)
            (directory / "nested").mkdir()
            for name in ("z.csv", "B.CSV", "a.csv"):
                (directory / name).touch()
            (directory / "nested" / "nested.csv").touch()

            files = discover_csv_files(directory)

        self.assertEqual([path.name for path in files], ["a.csv", "B.CSV", "z.csv"])

    def test_ignores_symlinks_to_csv_files(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            directory = Path(temporary_directory)
            target = directory / "target.csv"
            target.touch()
            (directory / "alias.csv").symlink_to(target)

            files = discover_csv_files(directory)

        self.assertEqual([path.name for path in files], ["target.csv"])

    def test_reports_empty_discovery(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            with self.assertRaisesRegex(DuckBoxError, "No CSV datasets"):
                discover_csv_files(Path(temporary_directory))


if __name__ == "__main__":
    unittest.main()