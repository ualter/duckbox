# Implementation Tasks

## 1. Project Skeleton and Defaults

- [x] 1.1 Define the minimal Python package/entrypoint for `duckbox`, keeping runtime dependencies to the standard library.
- [x] 1.2 Centralize the default data path (`/home/ualter/csv`), registration mode, container paths, and an explicitly pinned verified `duckdb/duckdb:<version>` image reference.
- [x] 1.3 Provide a simple installation mechanism that makes the executable available on `PATH` without adding third-party Python runtime dependencies.
- [x] 1.4 Add `.gitignore` and the proposed MIT licence; document the supported Linux/Python baseline.
- [x] 1.5 Add unit-test discovery using `unittest` and a documented command for unit tests versus Docker-required integration tests.

## 2. CLI and Validation

- [x] 2.1 Implement argparse options for `--path`, `--materialize`, `--help`, and `--version`, including clear descriptions and defaults.
- [x] 2.2 Implement dataset path expansion, absolute resolution, directory/readability checks, and actionable validation errors.
- [x] 2.3 Implement Docker executable/daemon checks and pinned-image availability/pull handling with meaningful exit behavior.
- [x] 2.4 Add focused unit tests for argument parsing, defaults, paths, Docker checks, image handling, and error propagation.

## 3. Discovery and Registration

- [x] 3.1 Discover immediate regular `.csv` files case-insensitively in deterministic order; reject an empty supported dataset set.
- [x] 3.2 Implement relation normalization, valid identifier quoting, stable collision suffixes, and a retained filename-to-relation mapping.
- [x] 3.3 Generate virtual-view SQL by default and physical-table SQL with `--materialize`, escaping identifiers and SQL string literals correctly.
- [x] 3.4 Add unit tests for extension matching, ordering, naming edge cases/collisions, SQL escaping, mode selection, and mapping output.

## 4. Docker Workspace and Lifecycle

- [x] 4.1 Verify the selected official image tag, its entrypoint, native CLI initialization flags, fail-fast behavior, and exit statuses; pin the verified version centrally and document it.
- [x] 4.2 Build Docker invocation as an argument array with a unique per-run container identity, interactive TTY, read-only `/data` and `/init.sql` mounts, in-memory database, no ports, no privileged mode, no socket/home mounts, and no session network.
- [x] 4.3 Generate initialization SQL in a restrictive temporary location and implement cleanup for normal exit, Ctrl+C, SIGTERM, startup failure, and Docker/CLI errors.
- [x] 4.4 Ensure initialization failure exits non-zero before ready output or interactive use; report cleanup failures without masking the original failure.
- [x] 4.5 Add unit tests for Docker arguments, temporary file lifecycle, signal/error cleanup, scoped container cleanup, and status propagation.

## 5. End-to-End Verification

- [x] 5.1 Add Docker integration fixtures with small synthetic CSVs, including multiple files and filenames with spaces/special characters.
- [x] 5.2 Verify registration, view and materialized modes, joins/queries, invalid CSV and initialization failures, and non-misleading startup output.
- [x] 5.3 Verify the source mount is read-only, session table changes do not affect source data, the container is removed, and temporary files are cleaned.
- [x] 5.4 Run all unit tests and Docker integration tests; fix failures within the affected behavior and record any environment-dependent test prerequisites.

## 6. User Documentation and Acceptance

- [x] 6.1 Write README sections for motivation, architecture, prerequisites, installation/PATH setup, quick start, CLI, SQL examples, naming, view/materialization trade-offs, lifecycle, security, performance, troubleshooting, testing, and the deferred-capability roadmap.
- [x] 6.2 Document Docker's host-permission implications, image-pull/extension network caveats, and forced-termination/daemon-unavailable cleanup limitations.
- [x] 6.3 Review each acceptance criterion against implementation and tests; confirm deferred roadmap features are not accidentally included in initial scope.