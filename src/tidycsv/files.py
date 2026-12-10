"""Read and write CSV files."""

from __future__ import annotations

import csv
from collections.abc import Iterable, Mapping, Sequence
from pathlib import Path
from typing import Any

from tidycsv.errors import CSVFormatError


def read_csv(path: str | Path, encoding: str = "utf-8-sig") -> list[dict[str, str]]:
    """Load a CSV file into a list of dicts, one per data row.

    Header names are trimmed, cell values are returned exactly as written. Blank
    lines are skipped and rows shorter than the header are padded with empty strings.

    Args:
        path: File to read.
        encoding: Text encoding. The default is UTF-8, with or without a BOM.

    Raises:
        CSVFormatError: If the file has no header, repeats a header name, has a row
            longer than the header, or cannot be decoded.
        OSError: If the file cannot be opened.
    """
    with Path(path).open(newline="", encoding=encoding) as handle:
        reader = csv.reader(handle)
        try:
            records = [(reader.line_num, record) for record in reader if record]
        except (csv.Error, UnicodeDecodeError) as error:
            raise CSVFormatError(f"{path}: {error}") from error

    if not records:
        raise CSVFormatError(f"{path}: file is empty, expected a header row")

    header = [name.strip() for name in records[0][1]]
    for name in header:
        if header.count(name) > 1:
            raise CSVFormatError(f"{path}: duplicate column {name!r} in header")

    rows = []
    for line, record in records[1:]:
        if len(record) > len(header):
            raise CSVFormatError(
                f"{path}, line {line}: expected {len(header)} fields, got {len(record)}"
            )
        record += [""] * (len(header) - len(record))
        rows.append(dict(zip(header, record, strict=True)))
    return rows


def write_csv(
    path: str | Path,
    rows: Sequence[Mapping[str, Any]],
    fieldnames: Iterable[str] | None = None,
) -> None:
    """Write rows to a UTF-8 CSV file. `None` becomes an empty cell.

    Args:
        path: File to create or overwrite.
        rows: Rows to write.
        fieldnames: Column order. Defaults to every key found in `rows`, in order of
            first appearance. Pass it explicitly to get a header when `rows` is empty.
    """
    if fieldnames is None:
        fieldnames = dict.fromkeys(name for row in rows for name in row)
    with Path(path).open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, list(fieldnames), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
