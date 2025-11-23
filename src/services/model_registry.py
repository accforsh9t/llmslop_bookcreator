from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict

try:
    import yaml
except ImportError:
    yaml = None  # type: ignore


@dataclass
class ModelSelection:
    model: str
    role: str
    temperature: float
    max_tokens: int
    api_key_env: str
    api_base: str
    timeout_seconds: int
    max_retries: int
    size: str = "1024x1024"


class ModelRegistry:
    """Загружает models.yaml и выдаёт конфиг для агента или роли."""

    def __init__(self, path: str = "configs/models.yaml"):
        self.path = Path(path)
        self.data: Dict[str, Any] = {}
        self._load()

    def _load(self) -> None:
        if yaml is None:
            raise ImportError("pyyaml не установлен. Установите pyyaml для загрузки models.yaml.")
        if not self.path.exists():
            raise FileNotFoundError(f"Не найден конфиг моделей: {self.path}")
        with self.path.open("r", encoding="utf-8") as f:
            self.data = yaml.safe_load(f) or {}

    def for_agent(self, agent_name: str, default_role: str = "text") -> ModelSelection:
        overrides = (self.data.get("overrides") or {}).get(agent_name, {})  # type: ignore[arg-type]
        roles = self.data.get("roles") or {}
        role = overrides.get("role") or default_role
        role_cfg = roles.get(role)
        if role_cfg is None:
            raise KeyError(f"Не найден конфиг для роли '{role}' в {self.path}")

        model = overrides.get("model") or role_cfg.get("model")
        temperature = float(overrides.get("temperature", role_cfg.get("temperature", 0.4)))
        max_tokens = int(overrides.get("max_tokens", role_cfg.get("max_tokens", 800)))
        api_key_env = overrides.get("api_key_env", role_cfg.get("api_key_env"))

        default = self.data.get("default") or {}
        api_base = overrides.get("api_base", role_cfg.get("api_base", default.get("api_base", "")))
        timeout_seconds = int(
            overrides.get(
                "timeout_seconds",
                role_cfg.get("timeout_seconds", default.get("timeout_seconds", 60)),
            )
        )
        max_retries = int(
            overrides.get(
                "max_retries",
                role_cfg.get("max_retries", default.get("max_retries", 2)),
            )
        )
        size = overrides.get("size", role_cfg.get("size", default.get("size", "1024x1024")))

        return ModelSelection(
            model=model,
            role=role,
            temperature=temperature,
            max_tokens=max_tokens,
            api_key_env=api_key_env,
            api_base=api_base or os.getenv("OPENROUTER_API_BASE", "https://openrouter.ai/api/v1"),
            timeout_seconds=timeout_seconds,
            max_retries=max_retries,
            size=size,
        )
