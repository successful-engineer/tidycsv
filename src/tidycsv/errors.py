"""Exceptions raised by tidycsv."""


class TidyCSVError(Exception):
    """Base class for every error tidycsv raises on purpose."""


class SchemaError(TidyCSVError):
    """The schema itself is invalid, for example an unknown column type."""


class CSVFormatError(TidyCSVError):
    """The CSV file cannot be read as a table with one header row."""
