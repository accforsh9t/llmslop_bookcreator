from __future__ import annotations

import os
from typing import Any, Dict, Optional

from src.agents.base import Agent, AgentResult
from src.services.model_registry import ModelRegistry
from src.services.openrouter_client import OpenRouterConfig, OpenRouterImageClient


class ImageAgent(Agent):
    """Агент для генерации изображений через OpenRouter."""

    name: str = "ImageAgent"
    role: str = "image"

    def __init__(
        self,
        client: Optional[OpenRouterImageClient] = None,
        model_override: Optional[str] = None,
        agent_name: Optional[str] = None,
        model_registry: Optional[ModelRegistry] = None,
    ):
        if client is not None:
            self.client = client
        else:
            dry_env = os.getenv("OPENROUTER_DRY_RUN", "1").lower()
            dry_run = dry_env not in {"0", "false", "no"}
            self.client = OpenRouterImageClient(dry_run=dry_run)
        self.model_override = model_override
        self.agent_name = agent_name or self.name
        self.model_registry = model_registry or ModelRegistry()

    def build_prompt(self, payload: Any, context: Dict[str, Any]) -> str:
        return str(payload)

    def run(self, payload: Any, context: Dict[str, Any]) -> AgentResult:
        selection = self.model_registry.for_agent(agent_name=self.agent_name, default_role=self.role)
        model = self.model_override or context.get("model") or selection.model
        prompt = self.build_prompt(payload, context)
        api_key = os.getenv(selection.api_key_env, "")
        cfg = OpenRouterConfig(
            api_base=selection.api_base,
            api_key=api_key,
            timeout_seconds=selection.timeout_seconds,
            temperature=selection.temperature,
            max_tokens=selection.max_tokens,
            max_retries=selection.max_retries,
            size=selection.size,
        )
        response = self.client.generate_image(prompt=prompt, model=model, config=cfg)
        return AgentResult(output=response, issues=None, metadata={"model": model, "role": selection.role})
