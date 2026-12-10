# tidycsv

tidycsv validates and cleans CSV data against a schema you define. Use it to check a
file before importing it, or to turn a messy export into consistent data.

- **Validate**: get a report with the row, column and reason for every problem.
- **Clean**: trim whitespace, convert types, standardize dates and emails, then drop or
  flag the rows that are still invalid.
- **Use it anywhere**: call it from Python or from the command line.

It supports Python 3.10, 3.11 and 3.12 and has no dependencies outside the standard
library.

## Install

From a copy of the repository:

```bash
pip install .
```

Check that the command is available:

```console
$ tidycsv --version
tidycsv 0.1.0
```

## Next steps

- [Quickstart](quickstart.md): validate and clean a small file.
- [Schema reference](schema.md): every column type and rule.
- [API reference](api.md): functions and classes.
