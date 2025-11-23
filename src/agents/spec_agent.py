from __future__ import annotations

from typing import Any, Dict

from src.agents.llm_agent import LlmAgent
from src.agents.base import AgentResult


class SpecAgent(LlmAgent):
    name = "SpecAgent"
    role = "text"

    def build_prompt(self, payload: Any, context: Dict[str, Any]) -> str:
        user_request = context.get("user_request", "")
        return (
            "Ты SpecAgent. Сформируй BookSpec v1 в JSON. "
            "Поля: title, audience, rigor_level, style_tone, license, "
            "primary_topics[], exclusions[], references[], output_lang, constraints{length_pages?, deadline?}. "
            "Ответ ТОЛЬКО JSON, валидный по schema book_spec.schema.json, без комментариев.\n\n"
            f"Запрос пользователя:\n{user_request}"
        )

    def run(self, payload: Any, context: Dict[str, Any]) -> AgentResult:
        return super().run(payload={}, context=context)
