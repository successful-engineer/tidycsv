# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project follows [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.1.0] - 2026-12-09

### Added

- Read CSV files into a list of dicts and write them back, using only the standard
  library.
- Schemas with column types (`int`, `float`, `str`, `date`, `email`), required
  columns, numeric limits and allowed values, defined in Python or loaded from JSON.
- `validate()`, which reports total rows, valid rows and every error with its row,
  column and message.
- `clean()`, which trims whitespace, converts types, standardizes dates and emails,
  and drops or flags invalid rows.
- `tidycsv validate` and `tidycsv clean` commands.
