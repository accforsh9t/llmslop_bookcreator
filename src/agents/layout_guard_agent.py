from __future__ import annotations

from typing import Any, Dict

from src.agents.llm_agent import LlmAgent
from src.agents.base import AgentResult
from src.services.log_parser import parse_tex_log


class LayoutGuardAgent(LlmAgent):
    name = "LayoutGuardAgent"
    role = "text"

    def build_prompt(self, payload: Any, context: Dict[str, Any]) -> str:
        pdf_info = payload.get("pdf_build") or {}
        logs = pdf_info.get("logs") if isinstance(pdf_info, dict) else None
        log_summary = parse_tex_log(logs) if isinstance(logs, str) else {"overfull": 0, "underfull": 0}
        thresholds = context.get("thresholds", {})
        return (
            "Ты LayoutGuardAgent. Проверяй PDF на вёрсточные проблемы.\n"
            "- overfull/underfull boxes (используй логи, если есть), переносы формул на страницы, сиротские заголовки, большие дырки, пересечения элементов.\n"
            "- Выход JSON по guard_issues.schema.json: {\"issues\": [ {id,severity,msg,location,suggested_fix} ] }.\n"
            f"Thresholds:\n{thresholds}\nLog summary (counts): {log_summary}\nLog path:{logs}"
        )

    def run(self, payload: Any, context: Dict[str, Any]) -> AgentResult:
        return super().run(payload=payload, context=context)
