# DuckBox

**Your data. Instant SQL. Zero setup.**

DuckBox is a local-first analytical SQL workspace. Point it at a directory of
CSV files and query them immediately with DuckDB's native SQL terminal. Python
handles orchestration; Docker contains the database engine. There is no
permanent database, server, or Python package dependency.

## Motivation

DuckBox removes the setup between a local data file and an SQL query. It
discovers CSV files, registers each as a relation, and runs an ephemeral
DuckDB session while keeping the original directory read-only.

## Architecture

- The Python 3 CLI validates paths and Docker, discovers CSV files, assigns SQL
	names, and generates initialization SQL.
- Docker runs the official `duckdb/duckdb:2.0.1` image and its native `duckdb`
	executable.
- The selected dataset directory and temporary SQL file are the only host
	mounts; both are read-only.
- DuckDB reads CSV data and executes SQL. Python does not parse CSV contents or
	implement a SQL engine.

The initial release targets Linux and Python 3.10 or newer. Runtime Python
dependencies are limited to the standard library.

## Install

Run the installer from the project directory:

```sh
sh install.sh
export PATH="$HOME/.local/bin:$PATH"
```

The installer copies DuckBox to `~/.local` and does not install Python packages.
The export above makes it available in the current terminal. To make it
available in new zsh terminals, add the export to `~/.zshrc` and reload it:

```sh
printf '\nexport PATH="$HOME/.local/bin:$PATH"\n' >> ~/.zshrc
source ~/.zshrc
```

Confirm the shell can find DuckBox:

```sh
command -v duckbox
duckbox --help
```

## Quick Start

With CSV files in the default directory, run:

```sh
duckbox
```

Or select another directory:

```sh
duckbox --path /path/to/csvs
```

DuckBox opens the native DuckDB SQL terminal after registration succeeds. For
example:

```sql
SHOW TABLES;
DESCRIBE customers;
SELECT * FROM customers LIMIT 10;

SELECT c.name, SUM(o.amount)
FROM customers c
JOIN orders o ON c.id = o.customer_id
GROUP BY c.name;
```

Exit using `.quit` or Ctrl+D. Ctrl+C and SIGTERM trigger cleanup.

## CLI Reference

| Command | Behavior |
|---|---|
| `duckbox` | Start an interactive workspace using `/home/ualter/csv`. |
| `duckbox --path DIRECTORY` | Use a different dataset directory. Paths are expanded and resolved. |
| `duckbox --materialize` | Load CSV data into in-memory tables instead of virtual views. |
| `duckbox --path DIRECTORY --materialize` | Combine a custom directory with materialized tables. |
| `duckbox --help` | Show available options and exit. |
| `duckbox --version` | Show the DuckBox version and exit. |

DuckBox discovers only immediate regular files ending in `.csv`, without
case-sensitive extension matching. It does not recurse into subdirectories.
An empty directory or a directory with no CSV files is an error.

## Dataset Names

Each relation starts from its filename without `.csv`: names are lowercased,
unsupported character runs become underscores, and names beginning with a
digit receive the `t_` prefix. Generated identifiers are quoted in SQL.

| Filename | Relation |
|---|---|
| `customers.csv` | `customers` |
| `Sales Report.csv` | `sales_report` |
| `2026-sales.csv` | `t_2026_sales` |

Files are ordered deterministically by case-folded filename and then original
filename. If names collide after normalization, DuckBox uses the base name and
then `_2`, `_3`, and later suffixes. Startup prints the complete mapping.

## Views and Tables

Virtual views are the default. DuckDB creates each view over
`read_csv_auto('/data/<filename>')`, inferring columns and types. This avoids
importing all rows at startup, but schema inference may read source data and
queries read the CSVs as needed.

Use `--materialize` to import each CSV into an in-memory table at startup.
Repeated queries avoid reparsing the CSV, and table changes are available for
the current session only. Materialization can take longer and use substantial
memory. In both modes the original files remain read-only and session changes
are discarded when DuckBox exits.

## Docker Lifecycle

DuckBox checks Docker daemon access, then reuses or pulls the pinned
`duckdb/duckdb:2.0.1` image. It starts an attached container with an in-memory
database, a unique container name, no published ports, and no runtime network.
The container is unprivileged and receives no Docker socket or home-directory
mount. Docker's `--rm` removes it on exit; DuckBox also attempts removal by its
own exact container name during cleanup.

The temporary initialization script is created with restrictive permissions,
mounted read-only, and deleted when the workspace closes. Cleanup is attempted
on normal exit, Ctrl+C, SIGTERM, startup errors, and Docker errors. SIGKILL,
host crashes, or an unavailable Docker daemon can prevent immediate cleanup.

## Security and Privacy

Dataset processing stays on the host. DuckBox does not upload data, require
credentials, expose ports, or use host networking. Only the chosen dataset
directory is mounted, read-only. SQL identifiers and string literals are
escaped separately, subprocess arguments are passed without a shell, and
temporary initialization files are private.

Access to Docker itself grants significant host privileges; use an account and
daemon configuration you trust. Registry access may be required for the initial
image pull. The SQL container has networking disabled, and DuckBox does not
install or fetch optional DuckDB extensions.

## Performance

Virtual views minimize startup work and avoid copying source data. CSV schema
inference can still inspect portions of each file. Materialized tables trade
startup time and memory for repeated-query speed. DuckDB performs the analytical
work, including operations on datasets larger than memory when its execution
plan permits.

## Troubleshooting

- **Docker not found:** install Docker and ensure `docker` is on `PATH`.
- **Daemon or permission error:** start the daemon and check the current user's
	Docker access.
- **No datasets found:** check that the selected directory is readable and has
	immediate `.csv` files.
- **Image pull failure:** verify registry connectivity; DuckBox needs it only
	when the pinned image is not cached.
- **CSV initialization failure:** use the filename-to-relation mapping and
	DuckDB's reported `/data/...` path to identify the failing file. The SQL
	prompt is not opened after a failed initialization.
- **Unexpected forced termination:** check `docker ps -a` for a container named
	`duckbox-<unique-id>`; normal and handled exits remove their own container.

## Testing

Run standard-library unit tests:

```sh
python3 -m unittest discover -s tests -v
```

Run Docker integration tests separately; these need a working daemon and may
pull the pinned image if it is not cached:

```sh
python3 -m unittest discover -s tests/integration -v
```

Integration tests use only small synthetic CSV fixtures. They cover virtual and
materialized registration, joins, invalid input, read-only mounts, and cleanup.

## Roadmap

The following are deferred to independent OpenSpec changes: TSV, XLSX, Parquet,
JSON and JSON Lines; persistent databases; query and SQL-script execution;
result export; recursive discovery; configurable resource limits; custom image
selection; Parquet caching; configuration files; dataset inspection; and
optional graphical SQL-client integration. A mandatory web server or remote
service is not planned for the core CLI.

## License

DuckBox is distributed under the MIT License. See [LICENSE](LICENSE).