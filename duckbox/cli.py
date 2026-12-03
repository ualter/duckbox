import argparse
import sys
from pathlib import Path

from . import __version__
from .app import run_workspace
from .config import DEFAULT_DATA_PATH, DEFAULT_MATERIALIZE
from .errors import DuckBoxError


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="duckbox",
        description="Your data. Instant SQL. Zero setup.",
    )
    parser.add_argument(
        "--path",
        type=Path,
        default=DEFAULT_DATA_PATH,
        metavar="DIRECTORY",
        help=f"directory containing CSV datasets (default: {DEFAULT_DATA_PATH})",
    )
    parser.add_argument(
        "--materialize",
        action="store_true",
        default=DEFAULT_MATERIALIZE,
        help="load CSV datasets into in-memory tables instead of virtual views",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"DuckBox {__version__}",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return run_workspace(args.path, args.materialize)
    except DuckBoxError as exc:
        print(f"duckbox: error: {exc}", file=sys.stderr)
        return 1