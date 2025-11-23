from __future__ import annotations

import json
from pathlib import Path
from typing import Any, List

try:
    from jsonschema import Draft7Validator
except ImportError:
    Draft7Validator = None  # type: ignore


class SchemaValidator:
    def __init__(self, schemas_dir: str = "schemas") -> None:
        self.schemas_dir = Path(schemas_dir)
        if Draft7Validator is None:
            raise ImportError("jsonschema не установлен. Установите jsonschema для валидации артефактов.")

    def validate(self, schema_name: str, data: Any) -> List[dict]:
        """Возвращает список ошибок; пустой если всё ок."""
        schema_path = self.schemas_dir / schema_name
        if not schema_path.exists():
            return [{"id": "schema_missing", "severity": "major", "msg": f"Schema {schema_name} not found"}]

        with schema_path.open("r", encoding="utf-8") as f:
            schema = json.load(f)
        validator = Draft7Validator(schema)
        errors = []
        for idx, err in enumerate(sorted(validator.iter_errors(data), key=lambda e: e.path)):
            location = ".".join([str(p) for p in err.path]) if err.path else ""
            errors.append(
                {
                    "id": f"schema_error_{idx}",
                    "severity": "major",
                    "msg": err.message,
                    "location": location,
                }
            )
        return errors
