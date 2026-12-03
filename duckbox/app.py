from pathlib import Path

from .config import DUCKDB_IMAGE
from .discovery import discover_csv_files
from .docker import build_docker_command, new_container_name
from .registration import assign_relation_names, build_initialization_sql
from .validation import (
    ensure_image_available,
    resolve_dataset_directory,
    validate_docker_daemon,
)
from .workspace import run_container, temporary_initialization_file


def run_workspace(data_path: Path, materialize: bool) -> int:
    resolved_path = resolve_dataset_directory(data_path)
    datasets = discover_csv_files(resolved_path)
    docker_executable = validate_docker_daemon()
    ensure_image_available(docker_executable, DUCKDB_IMAGE)
    relations = assign_relation_names(datasets)
    mode = "Materialized tables" if materialize else "Virtual views"

    print("\nDuckBox", flush=True)
    print("Your data. Instant SQL. Zero setup.\n", flush=True)
    print("----------------------------------------", flush=True)
    print(f"Data path : {resolved_path}", flush=True)
    print("Engine    : DuckDB", flush=True)
    print(f"Mode      : {mode}", flush=True)
    print("Storage   : Ephemeral", flush=True)
    print(f"Datasets  : {len(datasets)}", flush=True)
    print("----------------------------------------\n", flush=True)
    print("[OK] Docker available", flush=True)
    print(f"[OK] DuckDB image available ({DUCKDB_IMAGE})", flush=True)
    print("[OK] CSV datasets discovered", flush=True)
    print("\nRegistered relations:\n", flush=True)
    for source_path, relation_name in relations.items():
        print(f"  {source_path.name} -> {relation_name}", flush=True)

    initialization_sql = build_initialization_sql(relations, materialize)
    initialization_sql += "SELECT '[OK] Workspace ready';\n"
    container_name = new_container_name()
    with temporary_initialization_file(initialization_sql) as init_file:
        command = build_docker_command(
            docker_executable,
            resolved_path,
            init_file,
            container_name,
        )
        returncode = run_container(command, docker_executable, container_name)

    if returncode == 0:
        print("\n[OK] Workspace closed", flush=True)
    else:
        print(f"\n[ERROR] Workspace exited with status {returncode}", flush=True)
    return returncode