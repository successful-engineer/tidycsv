"""Schema definitions and loading."""

from __future__ import annotations

import json
import math
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, fields
from pathlib import Path
from typing import Any

from tidycsv.coercion import COLUMN_TYPES, coerce
from tidycsv.errors import SchemaError

_NUMERIC_TYPES = ("int", "float")


@dataclass(frozen=True)
class Column:
    """Rules for one column.

    Attributes:
        name: Column name as it appears in the CSV header.
        type: One of `int`, `float`, `str`, `date` or `email`.
        required: Whether every row must have a non-empty value.
        min: Smallest accepted value, inclusive. Numeric columns only.
        max: Largest accepted value, inclusive. Numeric columns only.
        allowed: If given, the only accepted values.

    Raises:
        SchemaError: If the rules are invalid or contradict each other.
    """

    name: str
    type: str = "str"
    required: bool = False
    min: float | None = None
    max: float | None = None
    allowed: Iterable[Any] | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.name, str) or not self.name.strip():
            raise SchemaError("column name must be a non-empty string")
        if self.type not in COLUMN_TYPES:
            raise self._error(
                f"unknown type {self.type!r}, expected one of {', '.join(COLUMN_TYPES)}"
            )
        if not isinstance(self.required, bool):
            raise self._error("'required' must be true or false")
        self._check_limits()
        if self.allowed is not None:
            # The dataclass is frozen, so the normalized values are set this way.
            object.__setattr__(self, "allowed", self._coerce_allowed(self.allowed))

    def _error(self, message: str) -> SchemaError:
        return SchemaError(f"column {self.name!r}: {message}")

    def _check_limits(self) -> None:
        for label, limit in (("min", self.min), ("max", self.max)):
            if limit is None:
                continue
            if self.type not in _NUMERIC_TYPES:
                raise self._error(f"{label!r} only applies to int and float columns")
            if isinstance(limit, bool) or not isinstance(limit, int | float):
                raise self._error(f"{label!r} must be a number")
            if isinstance(limit, float) and not math.isfinite(limit):
                raise self._error(f"{label!r} must be a finite number")
        if self.min is not None and self.max is not None and self.min > self.max:
            raise self._error("'min' is greater than 'max'")

    def _coerce_allowed(self, allowed: Any) -> tuple[Any, ...]:
        if isinstance(allowed, str | Mapping) or not isinstance(allowed, Iterable):
            raise self._error("'allowed' must be a list of values")
        try:
            values = tuple(coerce(value, self.type) for value in allowed)
        except ValueError as error:
            raise self._error(f"invalid 'allowed' value: {error}") from error
        if not values:
            raise self._error("'allowed' must not be empty")
        return values


@dataclass(frozen=True)
class Schema:
    """An ordered collection of columns with unique names.

    Attributes:
        columns: The column rules, in order.

    Raises:
        SchemaError: If there are no columns or a name is repeated.
    """

    columns: Iterable[Column]

    def __post_init__(self) -> None:
        columns = tuple(self.columns)
        if not columns:
            raise SchemaError("schema must define at least one column")
        seen = set()
        for column in columns:
            if column.name in seen:
                raise SchemaError(f"column {column.name!r} is defined more than once")
            seen.add(column.name)
        object.__setattr__(self, "columns", columns)

    @property
    def column_names(self) -> list[str]:
        """Names of all columns, in order."""
        return [column.name for column in self.columns]

    @classmethod
    def from_dict(cls, data: Any) -> Schema:
        """Build a schema from the structure used in JSON schema files.

        Args:
            data: A mapping such as `{"columns": [{"name": "age", "type": "int"}]}`.

        Raises:
            SchemaError: If the structure or any column definition is invalid.
        """
        if not isinstance(data, Mapping) or not isinstance(data.get("columns"), list):
            raise SchemaError("schema must be an object with a 'columns' list")
        return cls(_column_from_dict(item) for item in data["columns"])


def _column_from_dict(item: Any) -> Column:
    if not isinstance(item, Mapping) or "name" not in item:
        raise SchemaError("each column must be an object with a 'name'")
    unknown = sorted(set(item) - {field.name for field in fields(Column)})
    if unknown:
        raise SchemaError(f"column {item['name']!r}: unknown keys {', '.join(unknown)}")
    return Column(**item)


def load_schema(path: str | Path) -> Schema:
    """Load a schema from a JSON file.

    Raises:
        SchemaError: If the file is not valid JSON or not a valid schema.
        OSError: If the file cannot be opened.
    """
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except ValueError as error:  # Covers both bad JSON and bad UTF-8.
        raise SchemaError(f"{path}: not a valid JSON file: {error}") from error
    return Schema.from_dict(data)
