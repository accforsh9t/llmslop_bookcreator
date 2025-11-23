from __future__ import annotations

from typing import Any, Dict

from src.agents.llm_agent import LlmAgent
from src.agents.base import AgentResult


class CrossRefAgent(LlmAgent):
    name = "CrossRefAgent"
    role = "text"

    def build_prompt(self, payload: Any, context: Dict[str, Any]) -> str:
        latex_project = payload.get("project_packager") or {}
        return (
            "Ты CrossRefAgent. Проверь LaTeXProject на ссылки/метки.\n"
            "- Найди \\ref без \\label, TODO/??, пустые окружения, несогласованные номера теорем/рисунков/таблиц/упражнений.\n"
            "- Выход JSON строго по схеме crossref.schema.json: {\"issues\": [ {id,severity,msg,location,suggested_fix} ] }.\n"
            f"LaTeXProject:\n{latex_project}"
        )

    def run(self, payload: Any, context: Dict[str, Any]) -> AgentResult:
        # Быстрая локальная проверка на TODO/?? чтобы не ждать LLM.
        project = payload.get("project_packager") or {}
        text_blob = ""
        if isinstance(project, dict):
            for val in project.values():
                if isinstance(val, str):
                    text_blob += val + "\n"
                elif isinstance(val, list):
                    text_blob += "\n".join([str(v) for v in val])
        issues = []
        for token in ("TODO", "FIXME", "??"):
            if token in text_blob:
                issues.append(
                    {
                        "id": f"crossref_{token.lower()}",
                        "severity": "major" if token == "??" else "minor",
                        "msg": f"Найден маркер {token} в LaTeX проекте",
                        "location": "latex_project",
                    }
                )
        # если нет локальных проблем, можно вернуть пустой список
        return AgentResult(output={"issues": issues}, issues=issues or None)
