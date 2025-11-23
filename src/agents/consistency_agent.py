from __future__ import annotations

from typing import Any, Dict

from src.agents.llm_agent import LlmAgent
from src.agents.base import AgentResult


class ConsistencyAgent(LlmAgent):
    name = "ConsistencyAgent"
    role = "text"

    def build_prompt(self, payload: Any, context: Dict[str, Any]) -> str:
        outline = payload.get("outline") or {}
        latex_project = payload.get("project_packager") or {}
        return (
            "Ты ConsistencyAgent. Сравни BookOutline и фактический LaTeXProject/PDF.\n"
            "- Проверяй наличие всех секций/глав, отсутствие пустых разделов, примерное соответствие количеству упражнений/теорем.\n"
            "- Выход JSON по guard_issues.schema.json: {\"issues\": [ {id,severity,msg,location,suggested_fix} ] }.\n"
            f"BookOutline:\n{outline}\nLaTeXProject:\n{latex_project}"
        )

    def run(self, payload: Any, context: Dict[str, Any]) -> AgentResult:
        return super().run(payload=payload, context=context)
