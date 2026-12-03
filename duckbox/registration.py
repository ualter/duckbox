import re
from pathlib import Path, PurePosixPath
from typing import Mapping, Sequence

from .config import DATA_MOUNT_PATH


def normalize_relation_name(filename: str) -> str:
    stem = Path(filename).stem.lower()
    normalized = re.sub(r"[^a-z0-9_]+", "_", stem)
    normalized = re.sub(r"_+", "_", normalized).strip("_") or "dataset"
    if normalized[0].isdigit():
        normalized = f"t_{normalized}"
    return normalized


def assign_relation_names(files: Sequence[Path]) -> dict[Path, str]:
    ordered_files = sorted(files, key=lambda path: (path.name.casefold(), path.name))
    relations: dict[Path, str] = {}
    used_names: set[str] = set()

    for path in ordered_files:
        base_name = normalize_relation_name(path.name)
        name = base_name
        suffix = 2
        while name in used_names:
            name = f"{base_name}_{suffix}"
            suffix += 1
        relations[path] = name
        used_names.add(name)

    return relations


def quote_identifier(identifier: str) -> str:
    return '"' + identifier.replace('"', '""') + '"'


def quote_sql_string(value: str) -> str:
    return "'" + value.replace("'", "''") + "'"


def build_initialization_sql(
    relations: Mapping[Path, str],
    materialize: bool = False,
) -> str:
    statement_type = "TABLE" if materialize else "VIEW"
    statements = []
    for source_path, relation_name in relations.items():
        container_path = PurePosixPath(DATA_MOUNT_PATH, source_path.name).as_posix()
        statements.append(
            f"CREATE {statement_type} {quote_identifier(relation_name)} AS "
            f"SELECT * FROM read_csv_auto({quote_sql_string(container_path)});"
        )
    return "\n".join(statements) + "\n"