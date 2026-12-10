"""Allow running the CLI as ``python -m tidycsv``."""

import sys

from tidycsv.cli import main

sys.exit(main())
