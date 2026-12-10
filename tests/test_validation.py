import pytest

from tidycsv import Column, ErrorRecord, Schema, clean, read_csv, validate


def messages(value, **rules):
    """Validate a single cell and return its error messages."""
    report = validate([{"x": value}], Schema([Column("x", **rules)]))
    return [error.message for error in report.errors]


def test_valid_file_has_no_errors(fixtures, customer_schema):
    report = validate(read_csv(fixtures / "customers_valid.csv"), customer_schema)

    assert report.is_valid
    assert (report.total_rows, report.valid_rows, report.invalid_rows) == (4, 4, 0)


def test_messy_file_reports_every_error_with_its_position(fixtures, customer_schema):
    report = validate(read_csv(fixtures / "customers_messy.csv"), customer_schema)

    assert not report.is_valid
    assert (report.total_rows, report.valid_rows, report.invalid_rows) == (8, 3, 5)
    assert [(error.row, error.column) for error in report.errors] == [
        (3, "email"),
        (4, "signup_date"),
        (5, "name"),
        (7, "age"),
        (8, "age"),
        (8, "status"),
    ]


@pytest.mark.parametrize("blank", ["", "   ", None])
def test_required_value_must_not_be_blank(blank):
    assert messages(blank, required=True) == ["required value is empty"]


@pytest.mark.parametrize("type_name", ["int", "float", "str", "date", "email"])
def test_optional_value_may_be_blank(type_name):
    assert messages("", type=type_name) == []


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("17", ["17 is below the minimum of 18"]),
        ("18", []),
        ("65", []),
        ("66", ["66 is above the maximum of 65"]),
    ],
)
def test_limits_are_inclusive(value, expected):
    assert messages(value, type="int", min=18, max=65) == expected


def test_limit_of_zero_is_applied():
    assert messages("-0.5", type="float", min=0) == ["-0.5 is below the minimum of 0"]
    assert messages("0.5", type="float", max=0) == ["0.5 is above the maximum of 0"]


def test_allowed_values():
    assert messages("red", allowed=["red", "blue"]) == []
    assert messages("Red", allowed=["red", "blue"]) == [
        "'Red' is not one of 'red', 'blue'"
    ]


def test_allowed_values_are_compared_after_coercion():
    assert messages("02", type="int", allowed=[1, 2]) == []
    assert messages("A@EXAMPLE.COM", type="email", allowed=["a@example.com"]) == []


def test_missing_required_column_is_reported_for_each_row(fixtures, customer_schema):
    rows = read_csv(fixtures / "customers_missing_column.csv")

    report = validate(rows, customer_schema)

    assert report.errors == [
        ErrorRecord(1, "email", "required column is missing"),
        ErrorRecord(2, "email", "required column is missing"),
    ]


def test_columns_outside_the_schema_are_ignored():
    report = validate([{"a": "1", "extra": "?"}], Schema([Column("a", type="int")]))

    assert report.is_valid


def test_no_rows_gives_an_empty_valid_report(customer_schema):
    report = validate([], customer_schema)

    assert report.is_valid
    assert (report.total_rows, report.valid_rows) == (0, 0)


def test_cleaned_rows_pass_validation(fixtures, customer_schema):
    rows = read_csv(fixtures / "customers_messy.csv")

    assert validate(clean(rows, customer_schema), customer_schema).is_valid


def test_error_record_text():
    assert str(ErrorRecord(3, "age", "too low")) == "row 3, age: too low"
