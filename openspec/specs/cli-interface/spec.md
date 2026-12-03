# CLI Interface Specification

## Purpose

Defines the DuckBox command-line contract, including defaults, options, help, version, and installation expectations.

## Requirements

### Requirement: Command-line entry point
The system SHALL provide an executable named `duckbox` that starts the default interactive workspace when invoked without arguments. The default dataset directory SHALL be `/home/ualter/csv`.

#### Scenario: Start with defaults
- **GIVEN** Docker is available and the configured default data directory contains CSV files
- **WHEN** the user runs `duckbox`
- **THEN** DuckBox SHALL use the default data directory and virtual-view mode and proceed to workspace startup

### Requirement: PATH installation
The system SHALL provide a simple installation mechanism that makes the `duckbox` executable available through the user's `PATH` without adding third-party Python runtime dependencies.

#### Scenario: Install the executable
- **GIVEN** the user has installed DuckBox using the documented installation mechanism
- **WHEN** the user invokes `duckbox` from a terminal
- **THEN** the shell SHALL resolve the DuckBox executable through `PATH`

### Requirement: Dataset path option
The system SHALL accept `--path <directory>` to select a dataset directory for the current invocation.

#### Scenario: Select a custom directory
- **GIVEN** the selected directory is valid and contains supported CSV files
- **WHEN** the user runs `duckbox --path <directory>`
- **THEN** DuckBox SHALL use that directory instead of the default

### Requirement: Materialization option
The system SHALL accept `--materialize` and use physical in-memory tables for the current workspace.

#### Scenario: Enable materialized tables
- **GIVEN** the selected directory contains supported CSV files
- **WHEN** the user runs `duckbox --materialize`
- **THEN** DuckBox SHALL register datasets as materialized tables rather than virtual views

#### Scenario: Combine a custom path and materialization
- **GIVEN** the selected custom directory contains supported CSV files
- **WHEN** the user runs `duckbox --path <directory> --materialize`
- **THEN** DuckBox SHALL use the custom directory and register its datasets as materialized tables

### Requirement: Help and version
The system SHALL provide meaningful `--help` and `--version` output without provisioning a workspace.

#### Scenario: Request help
- **WHEN** the user runs `duckbox --help`
- **THEN** DuckBox SHALL display command and option descriptions and exit successfully without invoking Docker

#### Scenario: Request version
- **WHEN** the user runs `duckbox --version`
- **THEN** DuckBox SHALL display the DuckBox version and exit successfully without invoking Docker

### Requirement: CLI failures
The system SHALL report invalid arguments and validation failures with actionable messages and non-zero exit codes.

#### Scenario: Invalid dataset option
- **GIVEN** the user specifies an invalid dataset path
- **WHEN** DuckBox validates arguments
- **THEN** it SHALL identify the invalid path, explain the corrective action, and exit non-zero