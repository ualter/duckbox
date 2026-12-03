from pathlib import Path

DEFAULT_DATA_PATH = Path("/home/ualter/csv")
DUCKDB_VERSION = "2.0.1"
DUCKDB_IMAGE = f"duckdb/duckdb:{DUCKDB_VERSION}"
DEFAULT_REGISTRATION_MODE = "virtual"
DEFAULT_MATERIALIZE = DEFAULT_REGISTRATION_MODE == "materialized"
DATA_MOUNT_PATH = "/data"
INIT_MOUNT_PATH = "/init.sql"