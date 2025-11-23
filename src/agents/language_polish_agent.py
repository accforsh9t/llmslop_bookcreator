from __future__ import annotations

from typing import Any, Dict

from src.agents.llm_agent import LlmAgent
from src.agents.base import AgentResult


class LanguagePolishAgent(LlmAgent):
    name = "LanguagePolishAgent"
    role = "text"

    def build_prompt(self, payload: Any, context: Dict[str, Any]) -> str:
        draft = payload.get("pedagogy", payload.get("drafting", {}))
        style = payload.get("style") or {}
        return (
            "Ты LanguagePolishAgent. Полируй текст SectionDraft v1 по StyleGuide, без ломания структуры и обозначений.\n"
            "- Сохраняй типы блоков и поля id/label/refs.\n"
            "- Выход JSON: {\"section_id\":..., \"draft\": SectionDraft}.\n"
            f"StyleGuide:\n{style}\nDraft:\n{draft}"
        )

    def run(self, payload: Any, context: Dict[str, Any]) -> AgentResult:
        return super().run(payload=payload, context=context)
