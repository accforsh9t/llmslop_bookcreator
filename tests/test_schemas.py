import json
from pathlib import Path

import pytest

try:
    from jsonschema import Draft7Validator
except ImportError:  # pragma: no cover
    Draft7Validator = None


@pytest.mark.skipif(Draft7Validator is None, reason="jsonschema not installed")
def test_schemas_are_valid():
    schemas_dir = Path(__file__).resolve().parent.parent / "schemas"
    for schema_file in schemas_dir.glob("*.schema.json"):
        data = json.loads(schema_file.read_text(encoding="utf-8"))
        Draft7Validator.check_schema(data)
