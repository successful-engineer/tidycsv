"""Normalize rows and deal with invalid ones."""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from typing import Any

from tidycsv.coercion import normalize
from tidycsv.schema import Schema
from tidycsv.validation import check_row

FLAG_COLUMN = "_errors"
"""Column that `clean` adds when called with `on_invalid="flag"`."""

ON_INVALID_CHOICES = ("drop", "flag")


def clean(
    rows: Iterable[Mapping[str, Any]], schema: Schema, on_invalid: str = "drop"
) -> list[dict[str, Any]]:
    """Return normalized copies of the rows.

    Whitespace is trimmed and empty strings become `None` in every column. Columns
    in the schema are also converted to their type: dates become ISO 8601 strings
    and emails are lowercased. Schema columns missing from a row are added as `None`.

    Args:
        rows: Rows as returned by [`read_csv`][tidycsv.read_csv]. Not modified.
        schema: Rules to apply.
        on_invalid: What to do with rows that break the schema. `"drop"` leaves them
            out. `"flag"` keeps them and adds an `_errors` column to every row, which
            describes the problems or is `None` for valid rows.

    Raises:
        ValueError: If `on_invalid` is not `"drop"` or `"flag"`.
    """
    if on_invalid not in ON_INVALID_CHOICES:
        raise ValueError(f"on_invalid must be 'drop' or 'flag', got {on_invalid!r}")

    cleaned = []
    for row in rows:
        values, problems = check_row(row, schema)
        if problems and on_invalid == "drop":
            continue
        result = {name: normalize(value) for name, value in row.items()}
        result.update(values)
        if on_invalid == "flag":
            summary = "; ".join(f"{name}: {text}" for name, text in problems.items())
            result[FLAG_COLUMN] = summary or None
        cleaned.append(result)
    return cleaned
