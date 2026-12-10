# Schema reference

A schema is a list of columns. Each column has a name and, optionally, a type and some
rules. The same keys work in a JSON file and as arguments of
[`Column`][tidycsv.Column].

```json
{
  "columns": [
    {"name": "order_id", "type": "int", "required": true, "min": 1},
    {"name": "email", "type": "email", "required": true},
    {"name": "ordered_on", "type": "date"},
    {"name": "total", "type": "float", "min": 0},
    {"name": "status", "allowed": ["open", "paid", "cancelled"]}
  ]
}
```

## Column keys

| Key | Default | Meaning |
| --- | ------- | ------- |
| `name` | | Column name in the CSV header. Required, and unique within the schema. |
| `type` | `"str"` | One of the [types](#types) below. |
| `required` | `false` | If true, the column must exist and every row must have a value. |
| `min` | none | Smallest accepted value, inclusive. Only for `int` and `float`. |
| `max` | none | Largest accepted value, inclusive. Only for `int` and `float`. |
| `allowed` | none | List of the only accepted values. Text is case sensitive. |

Any other key is an error, so a typo such as `"requierd"` does not go unnoticed.

## Types

| Type | Accepts | Cleaned value |
| ---- | ------- | ------------- |
| `int` | Digits with an optional sign: `42`, `-7` | `int` |
| `float` | Decimal or scientific notation: `3.14`, `10`, `1e3` | `float` |
| `str` | Any text | Trimmed `str` |
| `date` | The [date formats](#dates) below | ISO 8601 `str`: `2024-01-31` |
| `email` | `name@domain.tld` | Lowercase `str` |

Numbers with thousands separators (`1,000`) and the special values `nan` and `inf` are
rejected.

The email check covers the shape of the address. It does not confirm that the address
exists.

### Dates

| Format | Example |
| ------ | ------- |
| Year, month, day | `2024-01-31`, `2024/01/31` |
| Day, month name, year | `31 Jan 2024`, `31 January 2024` |
| Month name, day, year | `Jan 31, 2024`, `January 31, 2024` |

!!! note "Dates such as 03/04/2024 are rejected"
    They mean 3 April in some countries and March 4 in others. tidycsv reports them as
    errors instead of guessing.

## Empty values

A cell that is empty or contains only whitespace has no value. It is an error in a
required column. In an optional column it is valid, the other rules are skipped, and
`clean` returns `None`.

## Columns that do not match the file

- **In the schema but not in the file**: if the column is required, every row gets an
  error. If it is optional, `clean` adds it as `None`.
- **In the file but not in the schema**: `validate` ignores the column. `clean` keeps it,
  trims it and turns empty strings into `None`.

A file with a header but no data rows is valid, even if required columns are missing from
the header, because there are no rows to check.
