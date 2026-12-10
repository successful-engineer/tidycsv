"""Convert raw cell values into typed ones."""

from __future__ import annotations

import math
import re
from collections.abc import Callable
from datetime import datetime
from typing import Any

# Only formats with a single possible reading. Numeric day/month orders such as
# 03/04/2024 are left out on purpose: guessing would silently corrupt data.
DATE_FORMATS = (
    "%Y-%m-%d",
    "%Y/%m/%d",
    "%d %b %Y",
    "%d %B %Y",
    "%b %d, %Y",
    "%B %d, %Y",
)

# int() and float() accept more than a CSV should contain ("1_000", "nan"),
# so the text is matched first.
_INT = re.compile(r"[+-]?[0-9]+")
_FLOAT = re.compile(r"[+-]?([0-9]+(\.[0-9]*)?|\.[0-9]+)([eE][+-]?[0-9]+)?")

_EMAIL_ATOM = r"[a-z0-9!#$%&'*+/=?^_`{|}~-]+"
_EMAIL = re.compile(
    rf"{_EMAIL_ATOM}(\.{_EMAIL_ATOM})*@([a-z0-9]+(-+[a-z0-9]+)*\.)+[a-z]{{2,}}"
)


def normalize(value: Any) -> Any:
    """Trim strings and turn blank ones into ``None``. Leave other types alone."""
    if isinstance(value, str):
        return value.strip() or None
    return value


def _to_int(text: str) -> int:
    if not _INT.fullmatch(text):
        raise ValueError(f"expected an integer, got {text!r}")
    return int(text)


def _to_float(text: str) -> float:
    if not _FLOAT.fullmatch(text):
        raise ValueError(f"expected a number, got {text!r}")
    number = float(text)
    if not math.isfinite(number):
        raise ValueError(f"number out of range: {text!r}")
    return number


def _to_iso_date(text: str) -> str:
    for date_format in DATE_FORMATS:
        try:
            return datetime.strptime(text, date_format).date().isoformat()
        except ValueError:
            continue
    raise ValueError(f"expected a date such as 2024-01-31, got {text!r}")


def _to_email(text: str) -> str:
    email = text.lower()
    if not _EMAIL.fullmatch(email):
        raise ValueError(f"expected an email address, got {text!r}")
    return email


_CONVERTERS: dict[str, Callable[[str], Any]] = {
    "int": _to_int,
    "float": _to_float,
    "str": str,
    "date": _to_iso_date,
    "email": _to_email,
}

COLUMN_TYPES = tuple(_CONVERTERS)


def coerce(value: Any, type_name: str) -> Any:
    """Convert a non-empty value to the given column type.

    Dates come back as ISO 8601 strings and emails in lowercase. Values that
    already have the right type are accepted, so cleaned rows can be checked again.

    Raises:
        ValueError: If the value does not fit the type.
    """
    return _CONVERTERS[type_name](str(value).strip())
