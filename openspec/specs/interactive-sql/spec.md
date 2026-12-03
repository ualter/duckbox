# Interactive SQL Specification

## Purpose

Defines the native DuckDB SQL experience and the status information shown as a local workspace starts and ends.

## Requirements

### Requirement: Native DuckDB terminal
After successful dataset registration, the system SHALL expose the native interactive DuckDB CLI as the SQL workspace and SHALL not implement a custom SQL parser or query engine.

#### Scenario: Execute ordinary SQL
- **GIVEN** the workspace is ready and contains registered relations
- **WHEN** the user enters valid DuckDB SQL
- **THEN** DuckDB SHALL execute the statement and render its result in the native terminal

#### Scenario: Query and join registered datasets
- **GIVEN** at least two datasets have been registered
- **WHEN** the user runs a SQL query joining their relations
- **THEN** DuckDB SHALL execute the join using its native SQL capabilities

### Requirement: Startup status and mapping
The system SHALL display concise startup information including the resolved data path, DuckDB engine, active registration mode, ephemeral storage, dataset count, and complete filename-to-relation mapping. It SHALL display success statuses only after the corresponding operation succeeds.

#### Scenario: Show successful workspace details
- **GIVEN** environment validation and dataset initialization succeeded
- **WHEN** the interactive workspace becomes available
- **THEN** DuckBox SHALL show the active mode and every registered filename-to-relation mapping before or at the ready prompt

### Requirement: No false ready state
The system SHALL NOT display a ready status or open an apparently usable interactive session when initialization has failed.

#### Scenario: Initialization failure precedes prompt
- **GIVEN** at least one required dataset registration fails
- **WHEN** startup completes with an error
- **THEN** DuckBox SHALL report the failure, exit non-zero, and not show the ready status

### Requirement: Ephemeral session storage
The system SHALL use an in-memory DuckDB database by default and SHALL discard session-local database changes when the workspace terminates.

#### Scenario: Session changes do not persist
- **GIVEN** the user modifies a materialized table during the session
- **WHEN** the user closes the workspace and starts a new one
- **THEN** the modification SHALL not persist and the original source dataset SHALL remain unchanged