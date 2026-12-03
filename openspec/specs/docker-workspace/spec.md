# Docker Workspace Specification

## Purpose

Defines the security and execution contract for running the native DuckDB CLI inside an ephemeral Docker workspace.

## Requirements

### Requirement: Restricted Docker workspace
The system SHALL execute the pinned official DuckDB image as an unprivileged attached interactive container, mount the selected data directory at `/data` read-only, mount generated initialization SQL read-only, use an in-memory database, and expose no host ports.

#### Scenario: Construct a local workspace
- **GIVEN** environment validation and initialization generation have succeeded
- **WHEN** DuckBox starts the Docker container
- **THEN** only the selected data directory and initialization file SHALL be mounted
- **AND** both mounts SHALL be read-only
- **AND** no Docker socket, home directory, privileged mode, host network, or published port SHALL be used

### Requirement: Runtime argument safety
The system SHALL invoke Docker using subprocess argument arrays and SHALL NOT interpolate user-controlled values into a shell command.

#### Scenario: Path contains shell metacharacters
- **GIVEN** a valid selected path contains spaces or shell metacharacters
- **WHEN** DuckBox constructs the Docker command
- **THEN** it SHALL pass the path as an argument value without shell evaluation

### Requirement: Verified CLI initialization
The system SHALL use initialization and fail-fast behavior verified against its explicitly pinned DuckDB image. It SHALL open an interactive prompt only after successful initialization and SHALL preserve a meaningful non-zero failure status.

#### Scenario: Initialization succeeds
- **GIVEN** all dataset registration statements execute successfully
- **WHEN** the native DuckDB CLI starts
- **THEN** DuckBox SHALL display the registered relations and ready status and provide the interactive CLI

#### Scenario: Initialization fails
- **GIVEN** any required registration statement fails
- **WHEN** the native CLI processes initialization
- **THEN** DuckBox SHALL terminate the workspace with a non-zero status without presenting a ready prompt

### Requirement: Image retrieval
The system SHALL pull the configured pinned image if it is unavailable locally and reuse the image when already cached.

#### Scenario: Start with an uncached image
- **GIVEN** the configured image is not present locally
- **WHEN** the environment is prepared
- **THEN** DuckBox SHALL retrieve the image before creating the SQL workspace