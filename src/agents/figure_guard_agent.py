from __future__ import annotations

from typing import Any, Dict

from src.agents.llm_agent import LlmAgent
from src.agents.base import AgentResult


class FigureGuardAgent(LlmAgent):
    name = "FigureGuardAgent"
    role = "text"

    def build_prompt(self, payload: Any, context: Dict[str, Any]) -> str:
        pdf_info = payload.get("pdf_build") or {}
        return (
            "Ты FigureGuardAgent. На уровне PDF оцени фигуры и подписи.\n"
            "- Проверяй: выход за поля, оторванные captions, несоответствие стиля/палитры, читабельность графиков.\n"
            "- Выход JSON по guard_issues.schema.json: {\"issues\": [ {id,severity,msg,location,suggested_fix} ] }.\n"
            f"PDF summary:\n{pdf_info}"
        )

    def run(self, payload: Any, context: Dict[str, Any]) -> AgentResult:
        return super().run(payload=payload, context=context)
