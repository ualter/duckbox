# Dataset Discovery Specification

## Purpose

Defines which local CSV files DuckBox discovers and how their order and original filenames are preserved.

## Requirements

### Requirement: Immediate CSV discovery
The system SHALL discover regular files directly inside the selected directory whose extension is `.csv`, case-insensitively. It SHALL ignore subdirectories, nested files, and unsupported formats.

#### Scenario: Discover CSV files case-insensitively
- **GIVEN** a directory contains regular files ending in `.csv`, `.CSV`, and an unsupported extension
- **WHEN** DuckBox discovers datasets
- **THEN** it SHALL return only the CSV files

#### Scenario: Do not recurse
- **GIVEN** a directory contains a CSV file in a child subdirectory
- **WHEN** DuckBox discovers datasets
- **THEN** it SHALL not include that nested file

### Requirement: Deterministic discovery
The system SHALL return discovered datasets in a deterministic order and preserve original filenames, including spaces and special characters.

#### Scenario: Stable ordering
- **GIVEN** the same directory contents are enumerated more than once
- **WHEN** DuckBox discovers datasets
- **THEN** it SHALL produce the same ordered file list each time

#### Scenario: Filename preservation
- **GIVEN** a CSV filename contains spaces or shell-special characters
- **WHEN** DuckBox discovers and reports datasets
- **THEN** it SHALL preserve the exact filename without shell interpretation or truncation

### Requirement: Empty discovery handling
The system SHALL reject a dataset directory when no supported CSV files are discovered and SHALL do so before opening the SQL workspace.

#### Scenario: No CSV datasets
- **GIVEN** a valid directory contains no immediate regular CSV files
- **WHEN** DuckBox discovers datasets
- **THEN** it SHALL report that no supported datasets were found and exit non-zero