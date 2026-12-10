"""Validate and clean tabular CSV data against a simple schema."""

from tidycsv.cleaning import FLAG_COLUMN, clean
from tidycsv.errors import CSVFormatError, SchemaError, TidyCSVError
from tidycsv.files import read_csv, write_csv
from tidycsv.schema import Column, Schema, load_schema
from tidycsv.validation import ErrorRecord, Report, validate

__version__ = "0.1.0"

__all__ = [
    "FLAG_COLUMN",
    "CSVFormatError",
    "Column",
    "ErrorRecord",
    "Report",
    "Schema",
    "SchemaError",
    "TidyCSVError",
    "__version__",
    "clean",
    "load_schema",
    "read_csv",
    "validate",
    "write_csv",
]
