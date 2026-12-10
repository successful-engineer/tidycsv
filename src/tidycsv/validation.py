"""Check rows against a schema."""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field
from typing import Any

from tidycsv.coercion import coerce, normalize
from tidycsv.schema import Column, Schema


@dataclass(frozen=True)
class ErrorRecord:
    """One problem found in one cell.

    Attributes:
        row: Data row number, starting at 1. The header is not counted.
        column: Name of the column.
        message: What is wrong with the value.
    """

    row: int
    column: str
    message: str

    def __str__(self) -> str:
        return f"row {self.row}, {self.column}: {self.message}"


@dataclass
class Report:
    """Result of validating a set of rows.

    Attributes:
        total_rows: Number of rows checked.
        valid_rows: Number of rows without any error.
        errors: Every problem found, in row order.
    """

    total_rows: int = 0
    valid_rows: int = 0
    errors: list[ErrorRecord] = field(default_factory=list)

    @property
    def invalid_rows(self) -> int:
        """Number of rows with at least one error."""
        return self.total_rows - self.valid_rows

    @property
    def is_valid(self) -> bool:
        """Whether no errors were found."""
        return not self.errors


def check_row(
    row: Mapping[str, Any], schema: Schema
) -> tuple[dict[str, Any], dict[str, str]]:
    """Return the cleaned schema columns of a row and any problems, by column name.

    A value that cannot be converted is returned trimmed but otherwise unchanged.
    """
    values: dict[str, Any] = {}
    problems: dict[str, str] = {}
    for column in schema.columns:
        value = normalize(row.get(column.name))
        problem = None
        if value is not None:
            try:
                value = coerce(value, column.type)
            except ValueError as error:
                problem = str(error)
            else:
                problem = _check_rules(value, column)
        elif column.required:
            if column.name in row:
                problem = "required value is empty"
            else:
                problem = "required column is missing"
        values[column.name] = value
        if problem:
            problems[column.name] = problem
    return values, problems


def _check_rules(value: Any, column: Column) -> str | None:
    if column.min is not None and value < column.min:
        return f"{value} is below the minimum of {column.min}"
    if column.max is not None and value > column.max:
        return f"{value} is above the maximum of {column.max}"
    if column.allowed is not None and value not in column.allowed:
        return f"{value!r} is not one of {', '.join(map(repr, column.allowed))}"
    return None


def validate(rows: Iterable[Mapping[str, Any]], schema: Schema) -> Report:
    """Check every row against the schema without changing anything.

    Differences that [`clean`][tidycsv.clean] fixes by itself, such as surrounding
    whitespace or uppercase emails, are not errors. Each cell is reported at most
    once, and columns that are not in the schema are ignored.

    Args:
        rows: Rows as returned by [`read_csv`][tidycsv.read_csv].
        schema: Rules to check against.
    """
    report = Report()
    for number, row in enumerate(rows, start=1):
        _, problems = check_row(row, schema)
        report.total_rows += 1
        report.valid_rows += not problems
        report.errors.extend(
            ErrorRecord(number, column, message) for column, message in problems.items()
        )
    return report
