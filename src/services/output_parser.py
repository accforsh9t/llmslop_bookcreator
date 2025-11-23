from __future__ import annotations

import json
from typing import Any, Optional


def parse_json_safe(text: str) -> Optional[Any]:
    """Попробовать распарсить JSON, вернуть None при ошибке."""
    try:
        return json.loads(text)
    except Exception:
        return None


def ensure_dict(data: Any) -> Optional[dict]:
    if isinstance(data, dict):
        return data
    if isinstance(data, str):
        parsed = parse_json_safe(data)
        if isinstance(parsed, dict):
            return parsed
    return None
