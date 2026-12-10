# tidycsv

Validate and clean tabular CSV data against a simple schema.

You describe the columns you expect, in Python or in a JSON file. tidycsv then tells
you which cells break the rules, or writes a normalized copy of the data. It supports
Python 3.10, 3.11 and 3.12 and has no dependencies outside the standard library.

## Install

From a copy of this repository:

```bash
pip install .
```

## Usage

Describe the columns in `schema.json`:

```json
{
  "columns": [
    {"name": "name", "type": "str", "required": true},
    {"name": "email", "type": "email", "required": true},
    {"name": "signup_date", "type": "date"},
    {"name": "age", "type": "int", "min": 0, "max": 120}
  ]
}
```

Given this `data.csv`:

```csv
name,email,signup_date,age
 Jane Doe ,JANE.DOE@Example.com,15 Jan 2024,34
John Smith,john.smith@example,2024-02-15,41
```

### Command line

```console
$ tidycsv validate data.csv --schema schema.json
row 2, email: expected an email address, got 'john.smith@example'
1 of 2 rows valid, 1 error

$ tidycsv clean data.csv --schema schema.json -o cleaned.csv
row 2, email: expected an email address, got 'john.smith@example'
1 of 2 rows written to cleaned.csv, 1 dropped

$ cat cleaned.csv
name,email,signup_date,age
Jane Doe,jane.doe@example.com,2024-01-15,34
```

Add `--on-invalid flag` to `clean` to keep invalid rows and describe their problems in
an `_errors` column.

Both commands exit with code 1 if they find validation errors, and with code 2 if they
cannot run, for example because a file is missing. `clean` writes its output file in the
first case too.

### Python

```python
from tidycsv import clean, load_schema, read_csv, validate

schema = load_schema("schema.json")
rows = read_csv("data.csv")

report = validate(rows, schema)
print(report.total_rows, report.valid_rows)  # 2 1
for error in report.errors:
    print(error.row, error.column, error.message)

cleaned = clean(rows, schema)
```

The [`docs/`](docs/index.md) folder has a quickstart and the full schema reference.

## Development

Create a virtual environment and install the package with its development tools:

```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -e ".[dev]"
```

Run the tests, with or without coverage:

```bash
pytest
pytest --cov
```

Check the code style, or fix it:

```bash
ruff check .
ruff format --check .

ruff check --fix .
ruff format .
```

Build the documentation into `site/`, or preview it at <http://127.0.0.1:8000>:

```bash
mkdocs build --strict
mkdocs serve
```

Build the source distribution and wheel into `dist/`:

```bash
python -m build
```

The version number is defined only in `src/tidycsv/__init__.py`.

## License

[MIT](LICENSE)
