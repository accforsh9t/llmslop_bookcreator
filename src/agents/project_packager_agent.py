from __future__ import annotations

from typing import Any, Dict

from src.agents.llm_agent import LlmAgent
from src.agents.base import AgentResult


class ProjectPackagerAgent(LlmAgent):
    name = "ProjectPackager"
    role = "text"

    def build_prompt(self, payload: Any, context: Dict[str, Any]) -> str:
        latex_blocks = payload.get("latex_build") or {}
        paths = context.get("paths", {})
        return (
            "Ты ProjectPackager. Собери LaTeXProject v1: main.tex, preamble (document_class, packages, custom_commands), "
            "список файлов глав, assets_dir, labels, toc/bibliography.\n"
            "Ответ ТОЛЬКО JSON по схеме LaTeXProject (latex_project.schema.json).\n"
            f"LaTeX blocks:\n{latex_blocks}\nPaths:\n{paths}"
        )

    def run(self, payload: Any, context: Dict[str, Any]) -> AgentResult:
        return super().run(payload=payload, context=context)
