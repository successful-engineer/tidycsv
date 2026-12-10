from pathlib import Path

import pytest

from tidycsv import Schema, load_schema

FIXTURES = Path(__file__).parent / "fixtures"


@pytest.fixture
def fixtures() -> Path:
    return FIXTURES


@pytest.fixture
def customer_schema() -> Schema:
    return load_schema(FIXTURES / "customer_schema.json")
