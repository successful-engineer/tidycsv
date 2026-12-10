# Quickstart

This page validates and cleans a small file, first from the command line and then from
Python.

## Create the example files

Save this as `data.csv`:

```csv
name,email,signup_date,age
 Jane Doe ,JANE.DOE@Example.com,15 Jan 2024,34
John Smith,john.smith@example,2024-02-15,41
Alice Example,alice@example.com,2024-03-01,150
```

Save this as `schema.json`:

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

## Command line

### Validate a file

```console
$ tidycsv validate data.csv --schema schema.json
row 2, email: expected an email address, got 'john.smith@example'
row 3, age: 150 is above the maximum of 120
1 of 3 rows valid, 2 errors
```

Row numbers count data rows from 1. The header and blank lines are not counted.

Jane's row is valid even though it has extra spaces and an uppercase email, because
`clean` fixes those by itself.

### Clean a file

```console
$ tidycsv clean data.csv --schema schema.json -o cleaned.csv
row 2, email: expected an email address, got 'john.smith@example'
row 3, age: 150 is above the maximum of 120
1 of 3 rows written to cleaned.csv, 2 dropped
```

`cleaned.csv` now contains:

```csv
name,email,signup_date,age
Jane Doe,jane.doe@example.com,2024-01-15,34
```

To keep the invalid rows, add `--on-invalid flag`. Every row is written, and an
`_errors` column describes what is wrong:

```console
$ tidycsv clean data.csv --schema schema.json -o flagged.csv --on-invalid flag
row 2, email: expected an email address, got 'john.smith@example'
row 3, age: 150 is above the maximum of 120
3 of 3 rows written to flagged.csv, 2 flagged
```

`flagged.csv` now contains:

```csv
name,email,signup_date,age,_errors
Jane Doe,jane.doe@example.com,2024-01-15,34,
John Smith,john.smith@example,2024-02-15,41,"email: expected an email address, got 'john.smith@example'"
Alice Example,alice@example.com,2024-03-01,150,age: 150 is above the maximum of 120
```

### Exit codes

| Code | Meaning |
| ---- | ------- |
| 0 | No validation errors. |
| 1 | Validation errors were found. `clean` still writes its output file. |
| 2 | The command could not run: bad arguments, an invalid schema, or a file that cannot be read or written. |

## Python

### Validate rows

```python
from tidycsv import load_schema, read_csv, validate

schema = load_schema("schema.json")
rows = read_csv("data.csv")

report = validate(rows, schema)
print(f"{report.valid_rows} of {report.total_rows} rows are valid")
for error in report.errors:
    print(error.row, error.column, error.message)
```

```text
1 of 3 rows are valid
2 email expected an email address, got 'john.smith@example'
3 age 150 is above the maximum of 120
```

### Clean rows

```python
from tidycsv import clean, write_csv

cleaned = clean(rows, schema)
print(cleaned)

write_csv("cleaned.csv", cleaned)
```

```text
[{'name': 'Jane Doe', 'email': 'jane.doe@example.com', 'signup_date': '2024-01-15', 'age': 34}]
```

Use `clean(rows, schema, on_invalid="flag")` to keep invalid rows with an `_errors`
column.

### Define the schema in Python

The JSON file is optional. This schema is equivalent to the one above:

```python
from tidycsv import Column, Schema

schema = Schema(
    [
        Column("name", required=True),
        Column("email", type="email", required=True),
        Column("signup_date", type="date"),
        Column("age", type="int", min=0, max=120),
    ]
)
```
