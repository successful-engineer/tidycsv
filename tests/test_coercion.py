from datetime import date

import pytest

from tidycsv.coercion import coerce, normalize


@pytest.mark.parametrize(
    ("raw", "type_name", "expected"),
    [
        ("42", "int", 42),
        (" -7 ", "int", -7),
        ("+3", "int", 3),
        ("3.14", "float", 3.14),
        ("10", "float", 10.0),
        (".5", "float", 0.5),
        ("1e3", "float", 1000.0),
        ("  hello ", "str", "hello"),
        ("007", "str", "007"),
        ("Jane.Doe@Example.COM", "email", "jane.doe@example.com"),
    ],
)
def test_coerce_converts_to_the_column_type(raw, type_name, expected):
    result = coerce(raw, type_name)

    assert result == expected
    assert type(result) is type(expected)


@pytest.mark.parametrize("raw", ["abc", "3.0", "1_000", "1,000", "--1", "٣"])
def test_coerce_rejects_malformed_integers(raw):
    with pytest.raises(ValueError, match="expected an integer"):
        coerce(raw, "int")


@pytest.mark.parametrize("raw", ["abc", "nan", "inf", "1_000.5", ".", "1,5"])
def test_coerce_rejects_malformed_floats(raw):
    with pytest.raises(ValueError, match="expected a number"):
        coerce(raw, "float")


def test_coerce_rejects_floats_that_overflow():
    with pytest.raises(ValueError, match="out of range"):
        coerce("1e999", "float")


@pytest.mark.parametrize(
    "raw",
    [
        "2024-03-05",
        "2024-3-5",
        "2024/03/05",
        "5 Mar 2024",
        "05 March 2024",
        "Mar 5, 2024",
        "march 5, 2024",
        date(2024, 3, 5),
    ],
)
def test_coerce_standardizes_dates_to_iso(raw):
    assert coerce(raw, "date") == "2024-03-05"


@pytest.mark.parametrize(
    "raw", ["2024-02-30", "2024-13-01", "yesterday", "2024-01", "20240305"]
)
def test_coerce_rejects_malformed_dates(raw):
    with pytest.raises(ValueError, match="expected a date"):
        coerce(raw, "date")


def test_coerce_rejects_dates_with_ambiguous_day_and_month():
    with pytest.raises(ValueError, match="expected a date"):
        coerce("03/04/2024", "date")


def test_coerce_accepts_leap_day_only_in_leap_years():
    assert coerce("2024-02-29", "date") == "2024-02-29"
    with pytest.raises(ValueError, match="expected a date"):
        coerce("2023-02-29", "date")


@pytest.mark.parametrize(
    "raw",
    [
        "plain",
        "@example.com",
        "jane@",
        "jane@example",
        "jane@@example.com",
        "jane doe@example.com",
        "jane..doe@example.com",
        "jane@-example.com",
        "jane@example..com",
    ],
)
def test_coerce_rejects_bad_emails(raw):
    with pytest.raises(ValueError, match="expected an email address"):
        coerce(raw, "email")


@pytest.mark.parametrize(
    "raw", ["first.last+tag@example.com", "j@mail.example.com", "a_b@my-site.example"]
)
def test_coerce_accepts_common_email_shapes(raw):
    assert coerce(raw, "email") == raw


@pytest.mark.parametrize(
    ("raw", "expected"),
    [("  a b ", "a b"), ("", None), (" \t ", None), (None, None), (0, 0)],
)
def test_normalize(raw, expected):
    assert normalize(raw) == expected
