# DuckBox Design

## Context

DuckBox is a local orchestration CLI, not a database implementation. Python validates inputs, discovers file names, renders initialization SQL, and invokes Docker. DuckDB performs CSV inference, query planning, and SQL execution. The initial target is Linux and the supported input format is CSV.

The design favors a small package with clear ownership boundaries: CLI/configuration, validation, discovery and relation naming, SQL generation, Docker command construction, workspace lifecycle, and terminal output. These boundaries should be modules or focused functions, not a framework or service architecture. The core must use only the Python standard library.

## Decisions

### Dockerized native DuckDB CLI

Run the official `duckdb/duckdb` image and hand the terminal to its native CLI. Pin a published, verified image version in one central default and never use the floating `latest` tag. During implementation, verify the selected image's entrypoint, CLI arguments, initialization behavior, and error/exit behavior with the Docker integration tests; document the tested reference.

Python uses `subprocess` argument arrays and never invokes a shell. Pull the pinned image when unavailable locally, reusing the cached image otherwise. Run without published ports, host networking, privileged mode, Docker socket mounts, or unrelated host mounts. Disable container networking for the SQL session; the host-side image pull may need registry access. No credentials are required by the application.

### Dataset access and scope

Resolve the requested path to an absolute path and mount only that directory at `/data:ro`. Discover only immediate child files whose suffix is `.csv`, case-insensitively; do not recurse or follow directory entries as datasets. Sort deterministically before naming. The read-only bind mount protects source files from SQL writes, while an in-memory database ensures table mutations are discarded when the container exits.

### Relation naming

Start from each filename without its extension; lowercase it and replace each run of characters outside `[a-z0-9_]` with `_`. Collapse redundant underscores, trim edge underscores, use a stable fallback if no characters remain, and prefix names beginning with a digit with `t_`. Quote every generated identifier using DuckDB SQL identifier quoting, even after normalization.

Process filenames in deterministic lexical order (case-folded name, then original name as a tie-breaker). For duplicate normalized names, keep the first unsuffixed and append `_2`, `_3`, and so on to subsequent names. Retain the original filename-to-relation mapping for startup output and error attribution.

### SQL registration and initialization

Build registration statements from the mapping. SQL identifiers use double-quote escaping; SQL string literals use single-quote escaping. Paths presented inside the container use `/data/<filename>`, not host paths. Virtual mode emits `CREATE VIEW ... AS SELECT * FROM read_csv_auto(...)`; materialized mode emits `CREATE TABLE ... AS SELECT * FROM read_csv_auto(...)`.

Write a complete script to a `tempfile`-managed directory with restrictive permissions and mount only that file at `/init.sql:ro`. The exact CLI fail-fast option and initialization invocation must be established against the pinned image. Initialization failure must terminate with a non-zero status and must not print the ready message or open an apparently usable SQL session. If the image's init mechanism cannot provide this guarantee, use a verified preflight/initialization strategy and account for its materialization cost before choosing the launch flow.

CSV schema inference can read source data during view creation. Virtual views defer most scanning to queries but are not promised to perform zero reads at initialization. Materialized mode imports each CSV into in-memory tables at startup; it costs startup time and memory but avoids reparsing CSVs on subsequent queries and permits session-local table changes.

### Validation and error reporting

Perform checks in a user-actionable order: parse arguments, resolve and validate the directory and readable CSV inputs, confirm the Docker executable and daemon access, then ensure the pinned image is available. Report the failing dataset by filename when initialization or parsing fails. Use non-zero exits for failures, preserve meaningful Docker/CLI exit statuses where possible, and do not claim success until the corresponding operation has succeeded.

`docker info` (or an equivalent daemon query) distinguishes a missing CLI from an inaccessible daemon. Messages should explain when the user needs to install/start Docker, fix Docker permissions, choose a readable directory, or correct a CSV. Never suppress unexpected errors.

### Lifecycle and cleanup

Give each invocation a unique container name. Run attached and interactive with automatic removal (`--rm`); cleanup may additionally target only that invocation's exact container identity if required after interruption. Never enumerate and remove unrelated containers, images, volumes, or files. Use `TemporaryDirectory`/`NamedTemporaryFile`-style standard-library management for initialization artifacts and make cleanup idempotent.

Handle ordinary CLI exit, Ctrl+C, SIGTERM, startup exceptions, and subprocess failures. Restore modified signal handlers and terminal state where applicable. Explain that SIGKILL, host crashes, and an unavailable daemon can prevent prompt cleanup; `--rm` remains the normal-exit safeguard. Cleanup failures are reported without hiding the original execution failure.

## Alternatives Considered

- **Install DuckDB directly on the host:** fewer Docker steps, but adds a host binary/version dependency and weakens runtime isolation. Rejected because Docker is a stated project prerequisite and isolation goal.
- **Use a Python DuckDB package:** would add a third-party Python dependency and would not expose the requested native interactive CLI. Rejected.
- **Implement SQL or CSV parsing in Python:** duplicates mature DuckDB functionality and increases complexity. Rejected; Python remains orchestration only.
- **Import all CSVs by default:** increases startup time and memory and duplicates source data. Rejected in favor of virtual views, with materialization as an explicit opt-in.
- **Persist a database by default:** introduces durable state and cleanup/migration concerns contrary to the disposable-workspace objective. Deferred as an explicit future capability.
- **Use a custom SQL terminal or web UI:** adds a separate user interface and execution surface. Rejected; use DuckDB's native CLI.

## Failure Handling

Validation stops before container creation whenever possible. A failed image pull, initialization, CSV parse, or Docker launch returns a non-zero exit and an actionable message. Temporary files are removed through scoped context management. The container is automatically removed on normal termination and cleanup targets only the unique resource created by the current invocation. Initialization failure must not result in a ready banner or an interactive prompt.

## Security and Privacy

All dataset processing stays local. Only the selected data directory and generated initialization script are mounted, both read-only. The container is unprivileged, has no published ports, has no Docker socket or home-directory mount, and has no runtime network access. SQL generation escapes identifiers and literals independently. Temporary files use restrictive permissions. Docker daemon access is powerful host access and remains the user's responsibility. Registry access may be needed for the initial image pull; optional DuckDB extensions are not installed or fetched by the core workflow.

## Future Extensibility

Keep discovery/registration boundaries format-neutral enough to add TSV, XLSX, Parquet, JSON, and JSON Lines in independent changes, without implementing them now. Future OpenSpec changes may add explicit persistence, query/script execution, exports, recursive discovery, resource settings, image overrides, Parquet caching, configuration files, inspection commands, or optional GUI integrations. None is required by this change, and the core must not gain a mandatory server.

## Risks and Trade-offs

- DuckDB CLI flags and failure semantics can differ by image version; integration tests against the pinned image are a release gate.
- CSV inference may be expensive or ambiguous for large or unusual files; use DuckDB's native inference and attribute errors to their source.
- Materialized mode may exceed available memory; keep it opt-in and document that it is session-local.
- Docker permissions are equivalent to substantial host privileges; communicate this prerequisite and avoid unnecessary mounts.
- Linux bind-mount readability depends on host permissions and user configuration; validate directory access early and provide actionable errors.
- A crash or forced kill can bypass process-level cleanup; document this limitation and use Docker's automatic container removal on normal exit.