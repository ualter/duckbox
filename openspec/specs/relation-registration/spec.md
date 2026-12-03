# Relation Registration Specification

## Purpose

Defines how discovered CSV files become safely named DuckDB relations in virtual-view and materialized modes.

## Requirements

### Requirement: Safe relation names
The system SHALL derive a valid SQL relation identifier from each CSV filename without its extension by lowercasing it, replacing unsupported characters with underscores, and prefixing names that begin with a digit. It SHALL safely quote generated identifiers in SQL and retain the original-filename mapping.

#### Scenario: Normalize a filename
- **GIVEN** datasets named `Sales Report.csv` and `2026-sales.csv`
- **WHEN** DuckBox derives relation names
- **THEN** it SHALL produce `sales_report` and `t_2026_sales` respectively

#### Scenario: Escape a generated identifier
- **GIVEN** a normalized relation identifier must be included in generated SQL
- **WHEN** DuckBox renders the SQL identifier
- **THEN** it SHALL quote it according to DuckDB identifier rules

### Requirement: Deterministic collision handling
The system SHALL resolve relation-name collisions deterministically by retaining the first normalized name and appending increasing numeric suffixes to subsequent colliding names.

#### Scenario: Normalized names collide
- **GIVEN** two or more filenames normalize to the same relation name
- **WHEN** DuckBox assigns relations in deterministic filename order
- **THEN** it SHALL assign the base name to the first and `_2`, `_3`, and subsequent suffixes to the others
- **AND** it SHALL display the complete original-filename-to-relation mapping

### Requirement: Virtual-view default
The system SHALL register each discovered CSV as a virtual SQL view by default using DuckDB's native automatic CSV reader and schema inference.

#### Scenario: Create virtual views
- **GIVEN** one or more valid discovered CSV files and default mode
- **WHEN** initialization runs
- **THEN** DuckBox SHALL create one queryable view per dataset using `read_csv_auto`
- **AND** it SHALL NOT require full dataset materialization before opening the SQL workspace

### Requirement: Optional materialized tables
When `--materialize` is selected, the system SHALL register each discovered CSV as a physical in-memory table using DuckDB's native automatic CSV reader.

#### Scenario: Create materialized tables
- **GIVEN** one or more valid discovered CSV files and materialized mode
- **WHEN** initialization runs
- **THEN** DuckBox SHALL import each dataset into a queryable table before opening the interactive workspace
- **AND** SQL changes SHALL affect only the in-memory table, not source files

### Requirement: Safe SQL rendering and complete initialization
The system SHALL escape SQL string literals and identifiers independently, attribute registration or parsing errors to the source dataset, and fail the complete initialization if any required dataset registration fails.

#### Scenario: Escape a filename in a path literal
- **GIVEN** a discovered filename contains a single quote or other SQL-special characters
- **WHEN** DuckBox creates the initialization script
- **THEN** it SHALL encode the filename as a valid SQL string literal without changing its path meaning

#### Scenario: A dataset fails to parse
- **GIVEN** DuckDB cannot parse one discovered CSV
- **WHEN** initialization runs
- **THEN** DuckBox SHALL identify the affected filename, exit non-zero, and not report a ready workspace