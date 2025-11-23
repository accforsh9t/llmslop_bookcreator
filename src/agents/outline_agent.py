from __future__ import annotations

from typing import Any, Dict

from src.agents.llm_agent import LlmAgent
from src.agents.base import AgentResult


class OutlineAgent(LlmAgent):
    name = "OutlineAgent"
    role = "text"

    def build_prompt(self, payload: Any, context: Dict[str, Any]) -> str:
        book_spec = payload.get("spec") or {}
        return (
            "Ты OutlineAgent. Построй BookOutline v1 (JSON) на основе BookSpec. "
            "Структура: parts[].{id,title,goal,chapters[]} -> chapters[].{id,title,learning_objectives[],key_results[],exercises_expected,intro_required,sections[]} -> "
            "sections[].{id,title,bullets[],figures_expected,intro,summary}. "
            "Ответ ТОЛЬКО JSON, валидный по schema book_outline.schema.json.\n\n"
            f"BookSpec:\n{book_spec}"
        )

    def run(self, payload: Any, context: Dict[str, Any]) -> AgentResult:
        return super().run(payload=payload, context=context)
