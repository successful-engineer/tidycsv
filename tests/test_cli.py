import runpy
import sys

import pytest

import tidycsv
from tidycsv import FLAG_COLUMN, read_csv
from tidycsv.cli import main


@pytest.fixture
def schema_path(fixtures):
    return str(fixtures / "customer_schema.json")


def test_validate_exits_0_for_valid_file(fixtures, schema_path, capsys):
    code = main(
        ["validate", str(fixtures / "customers_valid.csv"), "--schema", schema_path]
    )

    assert code == 0
    assert capsys.readouterr().out == "4 of 4 rows valid, 0 errors\n"


def test_validate_exits_1_and_lists_errors(fixtures, schema_path, capsys):
    code = main(
        ["validate", str(fixtures / "customers_messy.csv"), "--schema", schema_path]
    )

    lines = capsys.readouterr().out.splitlines()
    assert code == 1
    assert lines[0] == "row 3, email: expected an email address, got 'not-an-email'"
    assert lines[-1] == "3 of 8 rows valid, 6 errors"


def test_clean_writes_normalized_file(fixtures, schema_path, tmp_path):
    output = tmp_path / "cleaned.csv"
    source = str(fixtures / "customers_valid.csv")

    code = main(["clean", source, "--schema", schema_path, "-o", str(output)])

    assert code == 0
    assert output.read_text(encoding="utf-8").splitlines()[:2] == [
        "customer_id,name,email,phone,signup_date,age,balance,status",
        "1,Jane Doe,jane.doe@example.com,555-0101,2024-01-15,34,120.5,active",
    ]


def test_clean_drops_invalid_rows_and_exits_1(fixtures, schema_path, tmp_path, capsys):
    output = tmp_path / "cleaned.csv"
    source = str(fixtures / "customers_messy.csv")

    code = main(["clean", source, "--schema", schema_path, "-o", str(output)])

    assert code == 1
    assert [row["customer_id"] for row in read_csv(output)] == ["1", "2", "6"]
    assert capsys.readouterr().out.endswith(
        f"3 of 8 rows written to {output}, 5 dropped\n"
    )


def test_clean_flag_mode_writes_error_column(fixtures, schema_path, tmp_path):
    output = tmp_path / "flagged.csv"
    source = str(fixtures / "customers_messy.csv")
    arguments = ["clean", source, "--schema", schema_path, "-o", str(output)]

    code = main([*arguments, "--on-invalid", "flag"])

    rows = read_csv(output)
    assert code == 1
    assert len(rows) == 8
    assert rows[0][FLAG_COLUMN] == ""
    assert rows[4][FLAG_COLUMN] == "name: required value is empty"


def test_clean_keeps_header_when_every_row_is_dropped(fixtures, schema_path, tmp_path):
    output = tmp_path / "cleaned.csv"
    source = str(fixtures / "customers_missing_column.csv")

    code = main(["clean", source, "--schema", schema_path, "-o", str(output)])

    assert code == 1
    assert output.read_text(encoding="utf-8") == (
        "customer_id,name,phone,signup_date,email,age,balance,status\n"
    )


@pytest.mark.parametrize("name", ["empty.csv", "does_not_exist.csv"])
def test_unreadable_input_exits_2(name, fixtures, schema_path, capsys):
    code = main(["validate", str(fixtures / name), "--schema", schema_path])

    captured = capsys.readouterr()
    assert code == 2
    assert captured.out == ""
    assert captured.err.startswith("tidycsv: error: ")


def test_invalid_schema_exits_2(fixtures, tmp_path, capsys):
    schema = tmp_path / "schema.json"
    schema.write_text('{"columns": [{"name": "a", "type": "money"}]}', encoding="utf-8")
    source = str(fixtures / "customers_valid.csv")

    assert main(["validate", source, "--schema", str(schema)]) == 2
    assert "unknown type 'money'" in capsys.readouterr().err


def test_missing_schema_argument_exits_2(capsys):
    with pytest.raises(SystemExit) as exit_info:
        main(["validate", "data.csv"])

    assert exit_info.value.code == 2
    assert "--schema" in capsys.readouterr().err


def test_module_can_be_run_and_prints_version(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["tidycsv", "--version"])

    with pytest.raises(SystemExit) as exit_info:
        runpy.run_module("tidycsv", run_name="__main__")

    assert exit_info.value.code == 0
    assert capsys.readouterr().out == f"tidycsv {tidycsv.__version__}\n"
