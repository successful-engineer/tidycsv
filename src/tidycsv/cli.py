"""Command line interface."""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence

from tidycsv import __version__
from tidycsv.cleaning import FLAG_COLUMN, ON_INVALID_CHOICES, clean
from tidycsv.errors import TidyCSVError
from tidycsv.files import read_csv, write_csv
from tidycsv.schema import load_schema
from tidycsv.validation import Report, validate

EXIT_OK = 0
EXIT_INVALID_DATA = 1
EXIT_FAILURE = 2  # Same code argparse uses for bad arguments.


def build_parser() -> argparse.ArgumentParser:
    """Create the argument parser."""
    parser = argparse.ArgumentParser(
        prog="tidycsv",
        description="Validate and clean CSV files against a schema.",
        epilog="Exit codes: 0 no validation errors, 1 validation errors found, "
        "2 the command could not run.",
    )
    parser.add_argument(
        "--version", action="version", version=f"%(prog)s {__version__}"
    )
    commands = parser.add_subparsers(dest="command", required=True)

    shared = argparse.ArgumentParser(add_help=False)
    shared.add_argument("csv_file", help="CSV file to read")
    shared.add_argument("--schema", required=True, help="JSON schema file")

    validate_parser = commands.add_parser(
        "validate", parents=[shared], help="report rows that break the schema"
    )
    validate_parser.set_defaults(handler=_run_validate)

    clean_parser = commands.add_parser(
        "clean", parents=[shared], help="write a normalized copy of the file"
    )
    clean_parser.add_argument(
        "-o", "--output", required=True, help="CSV file to create or overwrite"
    )
    clean_parser.add_argument(
        "--on-invalid",
        choices=ON_INVALID_CHOICES,
        default="drop",
        help=f"drop invalid rows, or keep them and describe the problems in a "
        f"{FLAG_COLUMN} column (default: %(default)s)",
    )
    clean_parser.set_defaults(handler=_run_clean)
    return parser


def _print_errors(report: Report) -> None:
    for error in report.errors:
        print(error)


def _exit_code(report: Report) -> int:
    return EXIT_OK if report.is_valid else EXIT_INVALID_DATA


def _run_validate(args: argparse.Namespace) -> int:
    schema = load_schema(args.schema)
    report = validate(read_csv(args.csv_file), schema)
    _print_errors(report)
    count = len(report.errors)
    print(
        f"{report.valid_rows} of {report.total_rows} rows valid, "
        f"{count} {'error' if count == 1 else 'errors'}"
    )
    return _exit_code(report)


def _run_clean(args: argparse.Namespace) -> int:
    schema = load_schema(args.schema)
    rows = read_csv(args.csv_file)
    report = validate(rows, schema)
    cleaned = clean(rows, schema, on_invalid=args.on_invalid)

    # Built from the input so the header survives even if every row is dropped.
    columns = dict.fromkeys([*(rows[0] if rows else ()), *schema.column_names])
    if args.on_invalid == "flag":
        columns[FLAG_COLUMN] = None
    write_csv(args.output, cleaned, columns)

    _print_errors(report)
    action = "dropped" if args.on_invalid == "drop" else "flagged"
    print(
        f"{len(cleaned)} of {report.total_rows} rows written to {args.output}, "
        f"{report.invalid_rows} {action}"
    )
    return _exit_code(report)


def main(argv: Sequence[str] | None = None) -> int:
    """Run the CLI and return the process exit code."""
    args = build_parser().parse_args(argv)
    try:
        return args.handler(args)
    except (TidyCSVError, OSError) as error:
        print(f"tidycsv: error: {error}", file=sys.stderr)
        return EXIT_FAILURE
