# Bootstrap DuckBox

## Why

Querying local CSV files with SQL currently requires users to install and configure a database, import data, and manage its lifecycle. DuckBox will provide a disposable, local DuckDB workspace through one command, using Docker to keep runtime dependencies isolated and the source directory protected.

## What Changes

- Add a Python 3 CLI named `duckbox` with standard-library-only orchestration and a documented PATH installation method.
- Validate Docker, the Docker daemon, the selected dataset directory, and a pinned official DuckDB image before startup.
- Discover immediate-directory CSV files deterministically and register each as a safely named SQL relation.
- Use virtual views by default and offer opt-in in-memory materialized tables.
- Generate protected temporary initialization SQL and run the native DuckDB interactive CLI in an ephemeral, non-privileged container with read-only data mounts.
- Clean up temporary files and the current workspace container on supported exits and failures.
- Add unit tests, Docker-dependent integration tests, README documentation, `.gitignore`, and an MIT licence.

## Capabilities

### New Capabilities
- `cli-interface`: CLI arguments, defaults, help, version, output, and installation contract.
- `environment-validation`: validation of Docker, its daemon, the image, and the dataset directory.
- `dataset-discovery`: deterministic discovery of supported CSV datasets.
- `relation-registration`: normalized relation names and safe virtual-view or materialized-table initialization.
- `docker-workspace`: secure Docker invocation and native DuckDB CLI handoff.
- `workspace-lifecycle`: ephemeral resources, signal handling, and scoped cleanup.
- `interactive-sql`: ready-state reporting and interactive SQL behavior.

### Modified Capabilities

None.

## Impact

The change creates the initial Python application, tests, and user documentation in this repository. Runtime requirements are Python 3, Docker with daemon access, and the official DuckDB image; no third-party Python packages or permanent database service are introduced. Docker integration tests require a functioning local daemon and registry access if the pinned image is not cached.

The initial release is Linux-only and non-recursive, accepts CSV files only, and uses an in-memory database. Persistence, non-interactive queries, additional formats, recursive discovery, configurable resource limits, caching, configuration files, dataset inspection commands, and GUI integrations remain roadmap items rather than requirements of this change.