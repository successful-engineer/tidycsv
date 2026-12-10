import pytest

from tidycsv import FLAG_COLUMN, Column, Schema, clean, read_csv


def test_clean_normalizes_valid_rows_and_drops_the_rest(fixtures, customer_schema):
    cleaned = clean(read_csv(fixtures / "customers_messy.csv"), customer_schema)

    assert [row["customer_id"] for row in cleaned] == [1, 2, 6]
    assert cleaned[0] == {
        "customer_id": 1,
        "name": "Jane Doe",
        "email": "jane.doe@example.com",
        "phone": "555-0101",
        "signup_date": "2024-01-15",
        "age": 34,
        "balance": 120.5,
        "status": "active",
    }


def test_clean_turns_blank_cells_into_none(fixtures, customer_schema):
    cleaned = clean(read_csv(fixtures / "customers_messy.csv"), customer_schema)

    dan = cleaned[-1]
    assert dan["name"] == "Dan Placeholder"
    assert (dan["phone"], dan["age"], dan["balance"]) == (None, None, None)


def test_clean_flag_keeps_every_row_and_describes_problems(fixtures, customer_schema):
    rows = read_csv(fixtures / "customers_messy.csv")

    cleaned = clean(rows, customer_schema, on_invalid="flag")

    assert len(cleaned) == len(rows)
    assert cleaned[0][FLAG_COLUMN] is None
    assert cleaned[7][FLAG_COLUMN] == (
        "age: expected an integer, got 'thirty'; "
        "status: 'archived' is not one of 'active', 'inactive', 'pending'"
    )


def test_clean_flag_keeps_unconvertible_values_trimmed():
    schema = Schema([Column("age", type="int"), Column("name")])

    cleaned = clean([{"age": " old ", "name": " Jane "}], schema, on_invalid="flag")

    assert (cleaned[0]["age"], cleaned[0]["name"]) == ("old", "Jane")


def test_clean_tidies_columns_outside_the_schema():
    schema = Schema([Column("id", type="int")])

    cleaned = clean([{"id": "1", "note": "  hi ", "other": " "}], schema)

    assert cleaned == [{"id": 1, "note": "hi", "other": None}]


def test_clean_adds_missing_optional_columns_as_none():
    schema = Schema([Column("id", type="int"), Column("city")])

    assert clean([{"id": "1"}], schema) == [{"id": 1, "city": None}]


def test_clean_does_not_modify_its_input():
    rows = [{"email": " JANE@EXAMPLE.COM "}]

    clean(rows, Schema([Column("email", type="email")]), on_invalid="flag")

    assert rows == [{"email": " JANE@EXAMPLE.COM "}]


def test_clean_twice_changes_nothing(fixtures, customer_schema):
    once = clean(read_csv(fixtures / "customers_messy.csv"), customer_schema)

    assert clean(once, customer_schema) == once


def test_clean_rejects_unknown_mode(customer_schema):
    with pytest.raises(ValueError, match="on_invalid must be 'drop' or 'flag'"):
        clean([], customer_schema, on_invalid="ignore")
