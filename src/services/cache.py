from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, Optional


class ArtifactCache:
    def __init__(self, cache_dir: str = "data/cache"):
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)

    def _key_to_path(self, key: str) -> Path:
        return self.cache_dir / f"{key}.json"

    def make_key(self, payload: Any) -> str:
        raw = json.dumps(payload, sort_keys=True, ensure_ascii=True)
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()

    def get(self, key: str) -> Optional[Any]:
        path = self._key_to_path(key)
        if not path.exists():
            return None
        with path.open("r", encoding="utf-8") as f:
            return json.load(f)

    def set(self, key: str, value: Any) -> None:
        path = self._key_to_path(key)
        with path.open("w", encoding="utf-8") as f:
            json.dump(value, f, ensure_ascii=True, indent=2)
