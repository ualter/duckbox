import io
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from duckbox import __version__
from duckbox.cli import build_parser
from duckbox.config import DEFAULT_DATA_PATH


class CliParserTests(unittest.TestCase):
    def test_default_options(self) -> None:
        args = build_parser().parse_args([])

        self.assertEqual(args.path, DEFAULT_DATA_PATH)
        self.assertFalse(args.materialize)

    def test_custom_path_and_materialize(self) -> None:
        args = build_parser().parse_args(["--path", "./data files", "--materialize"])

        self.assertEqual(args.path, Path("./data files"))
        self.assertTrue(args.materialize)

    def test_version_option(self) -> None:
        output = io.StringIO()

        with redirect_stdout(output), self.assertRaises(SystemExit) as error:
            build_parser().parse_args(["--version"])

        self.assertEqual(error.exception.code, 0)
        self.assertIn(__version__, output.getvalue())


if __name__ == "__main__":
    unittest.main()