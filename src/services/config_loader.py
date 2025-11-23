from __future__ import annotations

import os
from pathlib import Path
from typing import Any, Dict

try:
    import yaml
except ImportError:
    yaml = None  # type: ignore


class ConfigLoader:
    """Читает yaml-конфиги и подставляет env-переменные вида ${VAR}."""

    def __init__(self, base_dir: str = "configs"):
        self.base_dir = Path(base_dir)
        if yaml is None:
            raise ImportError("pyyaml не установлен. Установите pyyaml для загрузки конфигов.")

    def load(self, name: str) -> Dict[str, Any]:
        path = self.base_dir / name
        if not path.exists():
            raise FileNotFoundError(f"Файл конфига не найден: {path}")
        with path.open("r", encoding="utf-8") as f:
            data = yaml.safe_load(f) or {}
        return self._interpolate_env(data)

    def _interpolate_env(self, data: Any) -> Any:
        if isinstance(data, dict):
            return {k: self._interpolate_env(v) for k, v in data.items()}
        if isinstance(data, list):
            return [self._interpolate_env(v) for v in data]
        if isinstance(data, str) and data.startswith("${") and data.endswith("}"):
            env_name = data[2:-1]
            return os.getenv(env_name, "")
        return data
