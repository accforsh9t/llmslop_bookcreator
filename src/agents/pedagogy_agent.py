from __future__ import annotations

from typing import Any, Dict

from src.agents.llm_agent import LlmAgent
from src.agents.base import AgentResult


class PedagogyAgent(LlmAgent):
    name = "PedagogyAgent"
    role = "text"

    def build_prompt(self, payload: Any, context: Dict[str, Any]) -> str:
        draft = payload.get("drafting") or {}
        style = payload.get("style") or {}
        return (
            "Ты PedagogyAgent. Оцени SectionDraft v1 на понятность.\n"
            "- Проверяй плавность переходов, наличие простых примеров, градиент сложности.\n"
            "- Учитывай StyleGuide (тон/обозначения не ломать).\n"
            "- Выход JSON: {\"section_id\":..., \"comments\": [...], \"issues\": [ {id,severity,msg,location} ], \"draft\": <при необходимости улучшенный SectionDraft> }.\n"
            f"StyleGuide:\n{style}\nDraft:\n{draft}"
        )

    def run(self, payload: Any, context: Dict[str, Any]) -> AgentResult:
        return super().run(payload=payload, context=context)
