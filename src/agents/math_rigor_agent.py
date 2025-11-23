from __future__ import annotations

from typing import Any, Dict

from src.agents.llm_agent import LlmAgent
from src.agents.base import AgentResult


class MathRigorAgent(LlmAgent):
    name = "MathRigorAgent"
    role = "text"

    def build_prompt(self, payload: Any, context: Dict[str, Any]) -> str:
        section = context.get("section", "")
        draft = payload.get("drafting") or {}
        return (
            "Ты MathRigorAgent. Проверь SectionDraft v1 на математическую корректность.\n"
            "- Проверяй: используются ли символы после определения; нет ли висячих ссылок; дубликатов labels; логические дыры в доказательствах.\n"
            "- Выход JSON: { \"section_id\": ..., \"issues\": [ {\"id\",\"severity\",\"msg\",\"location\",\"suggested_fix\"}? ] , \"draft\": <возможно откорректированный SectionDraft> }.\n"
            f"Target section: {section}\nDraft:\n{draft}"
        )

    def run(self, payload: Any, context: Dict[str, Any]) -> AgentResult:
        return super().run(payload=payload, context=context)
