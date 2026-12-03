# Environment Validation Specification

## Purpose

Defines the environment checks DuckBox performs before creating a workspace, so failures are early and actionable.

## Requirements

### Requirement: Dataset directory validation
The system SHALL expand user-relative paths, resolve relative paths to absolute paths, and verify that the selected path is an accessible directory containing at least one supported CSV file before provisioning a container.

#### Scenario: Resolve a user-relative path
- **GIVEN** the supplied path contains a home-directory reference and resolves to a readable directory with CSV files
- **WHEN** DuckBox validates the path
- **THEN** it SHALL use the resolved absolute directory for discovery and mounting

#### Scenario: Reject an unreadable or empty directory
- **GIVEN** the selected path is not a readable directory or contains no supported CSV files
- **WHEN** DuckBox validates the path
- **THEN** it SHALL explain the problem and exit non-zero before creating a container

### Requirement: Docker availability validation
The system SHALL verify that Docker is installed and that the daemon is accessible to the current user before starting a workspace.

#### Scenario: Docker executable is missing
- **GIVEN** no Docker executable is available
- **WHEN** DuckBox validates the environment
- **THEN** it SHALL explain that Docker must be installed and exit non-zero

#### Scenario: Docker daemon or permissions are unavailable
- **GIVEN** Docker is installed but its daemon cannot be reached or the user lacks permission
- **WHEN** DuckBox validates the environment
- **THEN** it SHALL report the Docker access failure and suggest checking daemon status or user permissions

### Requirement: Pinned image availability
The system SHALL use an explicitly version-pinned official `duckdb/duckdb` image and SHALL ensure it is available locally, pulling it when absent. The system SHALL NOT default to the `latest` tag.

#### Scenario: Image is cached
- **GIVEN** the configured pinned image is present locally
- **WHEN** DuckBox validates the image
- **THEN** it SHALL reuse the cached image without an unnecessary pull

#### Scenario: Image is not cached
- **GIVEN** the configured pinned image is absent locally and the registry is reachable
- **WHEN** DuckBox validates the image
- **THEN** it SHALL retrieve that pinned image before workspace startup

#### Scenario: Image retrieval fails
- **GIVEN** the pinned image is absent and cannot be retrieved
- **WHEN** DuckBox validates the image
- **THEN** it SHALL report the image reference and retrieval failure and exit non-zero