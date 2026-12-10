import pytest

from tidycsv import CSVFormatError, read_csv, write_csv


def test_read_csv_returns_one_dict_per_row(fixtures):
    rows = read_csv(fixtures / "customers_valid.csv")

    assert len(rows) == 4
    assert rows[0]["name"] == "Jane Doe"
    assert rows[3]["phone"] == ""


def test_read_csv_keeps_cell_whitespace_but_trims_header(tmp_path):
    path = tmp_path / "data.csv"
    path.write_text(" name , city\n Jane Doe , Springfield\n", encoding="utf-8")

    assert read_csv(path) == [{"name": " Jane Doe ", "city": " Springfield"}]


def test_read_csv_ignores_byte_order_mark(tmp_path):
    path = tmp_path / "data.csv"
    path.write_text("name\nJane Doe\n", encoding="utf-8-sig")

    assert read_csv(path) == [{"name": "Jane Doe"}]


def test_read_csv_skips_blank_lines_and_pads_short_rows(tmp_path):
    path = tmp_path / "data.csv"
    path.write_text("a,b\n\n1\n\n2,3\n", encoding="utf-8")

    assert read_csv(path) == [{"a": "1", "b": ""}, {"a": "2", "b": "3"}]


def test_read_csv_with_header_only_has_no_rows(fixtures):
    assert read_csv(fixtures / "header_only.csv") == []


def test_read_csv_rejects_empty_file(fixtures):
    with pytest.raises(CSVFormatError, match="file is empty"):
        read_csv(fixtures / "empty.csv")


def test_read_csv_rejects_duplicate_header(tmp_path):
    path = tmp_path / "data.csv"
    path.write_text("a,b,a\n1,2,3\n", encoding="utf-8")

    with pytest.raises(CSVFormatError, match="duplicate column 'a'"):
        read_csv(path)


def test_read_csv_reports_line_of_row_with_extra_fields(tmp_path):
    path = tmp_path / "data.csv"
    path.write_text("a,b\n1,2\n1,2,3\n", encoding="utf-8")

    with pytest.raises(CSVFormatError, match="line 3: expected 2 fields, got 3"):
        read_csv(path)


def test_read_csv_rejects_wrong_encoding(tmp_path):
    path = tmp_path / "data.csv"
    path.write_bytes("name\nZoë Example\n".encode("latin-1"))

    with pytest.raises(CSVFormatError, match="decode"):
        read_csv(path)
    assert read_csv(path, encoding="latin-1") == [{"name": "Zoë Example"}]


def test_write_csv_round_trips_special_characters(tmp_path):
    path = tmp_path / "out.csv"
    rows = [{"name": "Doe, Jane", "note": 'said "hi"\nand left'}]

    write_csv(path, rows)

    assert read_csv(path) == rows


def test_write_csv_collects_columns_from_all_rows(tmp_path):
    path = tmp_path / "out.csv"

    write_csv(path, [{"a": 1}, {"a": None, "b": 2}])

    assert path.read_text(encoding="utf-8") == "a,b\n1,\n,2\n"
