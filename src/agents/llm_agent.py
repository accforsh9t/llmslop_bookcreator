from __future__ import annotations

import os
from typing import Any, Dict, Optional

from src.agents.base import Agent, AgentResult
from src.services.model_registry import ModelRegistry
from src.services.openrouter_client import OpenRouterClient, OpenRouterConfig
from src.services.output_parser import ensure_dict


class LlmAgent(Agent):
    """Агент на базе OpenRouter. Использует мок/реальный клиент в зависимости от флага."""

    name: str = "LlmAgent"
    role: str = "text"

    def __init__(
        self,
        client: Optional[OpenRouterClient] = None,
        model_override: Optional[str] = None,
        agent_name: Optional[str] = None,
        model_registry: Optional[ModelRegistry] = None,
    ):
        if client is not None:
            self.client = client
        else:
            dry_env = os.getenv("OPENROUTER_DRY_RUN", "1").lower()
            dry_run = dry_env not in {"0", "false", "no"}
            self.client = OpenRouterClient(dry_run=dry_run)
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
        )
        response = self.client.generate(prompt=prompt, model=model, config=cfg)

        output = response
        issues = None
        attempts = 0
        max_attempts = int(os.getenv("LLM_PARSE_RETRIES", "2"))
        schema_hint = context.get("schema_hint")

        while attempts <= max_attempts:
            attempts += 1
            parsed_output, parsed_issues = self._extract_parsed(response)
            if parsed_output is not None:
                output = parsed_output
                issues = parsed_issues
                break
            # если не парсится — формируем issue с подсказкой по схеме
            issues = [
                {
                    "id": "llm_parse_error",
                    "severity": "major",
                    "msg": f"Не удалось распарсить JSON ответ. Ожидалась схема {schema_hint or 'unknown'}.",
                }
            ]
            if attempts > max_attempts:
                break
            # Формируем новый prompt с указанием ошибки и требуемой схемы
            retry_prompt = (
                f"{prompt}\n\nВажно: предыдущий ответ не валиден по JSON. "
                f"Верни ЧИСТЫЙ JSON по схеме {schema_hint or 'в предыдущем описании'}, без комментариев."
            )
            response = self.client.generate(prompt=retry_prompt, model=model, config=cfg)

        return AgentResult(output=output, issues=issues, metadata={"model": model, "role": selection.role})

    def _extract_parsed(self, response: Any):
        if isinstance(response, dict):
            message = response.get("message")
            parsed = ensure_dict(message)
            if parsed is not None:
                issues = parsed.get("issues") if isinstance(parsed, dict) else None
                return parsed, issues
        return None, None
