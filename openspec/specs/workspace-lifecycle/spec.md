# Workspace Lifecycle Specification

## Purpose

Defines how DuckBox scopes, terminates, and cleans up the temporary resources created for each SQL session.

## Requirements

### Requirement: Invocation-scoped resources
The system SHALL assign a unique identity to each invocation and SHALL limit container and temporary-file cleanup to resources created by that invocation.

#### Scenario: Concurrent invocations
- **GIVEN** multiple DuckBox workspaces are started
- **WHEN** each invocation provisions a container
- **THEN** each SHALL have a distinct identity and cleanup SHALL not affect another invocation

### Requirement: Automatic cleanup
The system SHALL remove its ephemeral container after normal session termination and delete generated temporary initialization files on normal exit and handled failures.

#### Scenario: User exits the SQL session
- **GIVEN** the interactive DuckDB session is running
- **WHEN** the user exits normally
- **THEN** DuckBox SHALL return control to the caller, remove its container, and delete temporary initialization files

#### Scenario: Startup or Docker execution fails
- **GIVEN** workspace startup or execution fails after temporary resources are created
- **WHEN** DuckBox handles the failure
- **THEN** it SHALL attempt cleanup of its own temporary file and container resources
- **AND** it SHALL return a non-zero status

### Requirement: Signal handling
The system SHALL attempt idempotent cleanup when interrupted by Ctrl+C or SIGTERM and SHALL report cleanup failures without hiding the original failure.

#### Scenario: Session receives a handled termination signal
- **GIVEN** a workspace is active
- **WHEN** DuckBox receives Ctrl+C or SIGTERM
- **THEN** it SHALL attempt to terminate and remove its associated container and delete temporary initialization files

### Requirement: Cleanup limitations
The system SHALL document that forced process termination, operating-system failure, or an unavailable Docker daemon can prevent immediate cleanup.

#### Scenario: Cleanup cannot reach Docker
- **GIVEN** the Docker daemon becomes unavailable during cleanup
- **WHEN** DuckBox attempts to remove its container
- **THEN** it SHALL report the cleanup failure and retain the original execution status where possible