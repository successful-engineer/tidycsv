import json

import pytest

from tidycsv import Column, Schema, SchemaError, load_schema


def test_load_schema_reads_every_rule(fixtures):
    schema = load_schema(fixtures / "customer_schema.json")

    assert schema.column_names == [
        "customer_id",
        "name",
        "email",
        "phone",
        "signup_date",
        "age",
        "balance",
        "status",
    ]
    by_name = {column.name: column for column in schema.columns}
    assert by_name["age"] == Column("age", type="int", min=0, max=120)
    assert by_name["email"].required is True
    assert by_name["phone"].required is False
    assert by_name["status"].allowed == ("active", "inactive", "pending")


def test_column_defaults_to_optional_text():
    column = Column("notes")

    assert (column.type, column.required) == ("str", False)
    assert (column.min, column.max, column.allowed) == (None, None, None)


def test_allowed_values_are_coerced_to_the_column_type():
    assert Column("size", type="int", allowed=["1", 2]).allowed == (1, 2)
    assert Column("day", type="date", allowed=["1 Jan 2024"]).allowed == ("2024-01-01",)


@pytest.mark.parametrize(
    ("rules", "message"),
    [
        ({"name": ""}, "non-empty string"),
        ({"name": "a", "type": "integer"}, "unknown type 'integer'"),
        ({"name": "a", "required": "no"}, "'required' must be true or false"),
        ({"name": "a", "min": 1}, "'min' only applies to int and float"),
        ({"name": "a", "type": "date", "max": 1}, "'max' only applies to"),
        ({"name": "a", "type": "int", "min": "1"}, "'min' must be a number"),
        ({"name": "a", "type": "int", "max": True}, "'max' must be a number"),
        ({"name": "a", "type": "float", "min": float("nan")}, "finite"),
        ({"name": "a", "type": "int", "min": 5, "max": 1}, "greater than 'max'"),
        ({"name": "a", "allowed": []}, "must not be empty"),
        ({"name": "a", "allowed": "yes"}, "must be a list"),
        ({"name": "a", "type": "int", "allowed": ["x"]}, "invalid 'allowed' value"),
    ],
)
def test_column_rejects_invalid_rules(rules, message):
    with pytest.raises(SchemaError, match=message):
        Column(**rules)


@pytest.mark.parametrize(
    ("data", "message"),
    [
        ([], "'columns' list"),
        ({}, "'columns' list"),
        ({"columns": {}}, "'columns' list"),
        ({"columns": []}, "at least one column"),
        ({"columns": ["age"]}, "object with a 'name'"),
        ({"columns": [{"type": "int"}]}, "object with a 'name'"),
        ({"columns": [{"name": "a", "minimum": 1}]}, "unknown keys minimum"),
        ({"columns": [{"name": "a"}, {"name": "a"}]}, "more than once"),
    ],
)
def test_schema_rejects_invalid_structure(data, message):
    with pytest.raises(SchemaError, match=message):
        Schema.from_dict(data)


def test_load_schema_reports_broken_json(tmp_path):
    path = tmp_path / "schema.json"
    path.write_text('{"columns": [', encoding="utf-8")

    with pytest.raises(SchemaError, match="not a valid JSON file"):
        load_schema(path)


def test_load_schema_matches_schema_built_in_python(tmp_path):
    path = tmp_path / "schema.json"
    data = {"columns": [{"name": "age", "type": "int", "required": True, "min": 18}]}
    path.write_text(json.dumps(data), encoding="utf-8")

    expected = Schema([Column("age", type="int", required=True, min=18)])
    assert load_schema(path) == expected
