#!/usr/bin/env python3
import json
import sys
from pathlib import Path

try:
    from jsonschema import Draft7Validator
except ImportError:
    print("jsonschema not installed. Install with `pip install jsonschema`.", file=sys.stderr)
    sys.exit(1)


def validate_schema_file(path: Path) -> None:
    with path.open("r", encoding="utf-8") as f:
        schema = json.load(f)
    Draft7Validator.check_schema(schema)
    print(f"Schema OK: {path}")


def main() -> int:
    root = Path(__file__).resolve().parent.parent / "schemas"
    if not root.exists():
        print("schemas/ not found", file=sys.stderr)
        return 1
    errors = 0
    for path in sorted(root.glob("*.schema.json")):
        try:
            validate_schema_file(path)
        except Exception as exc:  # noqa: BLE001
            print(f"Schema error in {path}: {exc}", file=sys.stderr)
            errors += 1
    return 0 if errors == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
