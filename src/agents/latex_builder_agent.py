from __future__ import annotations

from typing import Any, Dict

from src.agents.llm_agent import LlmAgent
from src.agents.base import AgentResult


class LaTeXBuilderAgent(LlmAgent):
    name = "LaTeXBuilderAgent"
    role = "text"

    def build_prompt(self, payload: Any, context: Dict[str, Any]) -> str:
        draft = payload.get("polish", payload.get("drafting", {}))
        style = payload.get("style") or {}
        figures = payload.get("figure_render", {})
        return (
            "Ты LaTeXBuilderAgent. Конвертируй SectionDraft v1 в LaTeX-блоки с окружениями theorem/proof/example/exercise и корректной нумерацией.\n"
            "- Учитывай StyleGuide (notation, theorem_env_names, numbering_scheme).\n"
            "- Вставляй figure snippets, если есть.\n"
            "- Выход ТОЛЬКО JSON, валидный по schema latex_build.schema.json: {\"section_id\":..., \"latex\": \"...\", \"labels\": {...}}.\n"
            f"StyleGuide:\n{style}\nFigures:\n{figures}\nDraft:\n{draft}"
        )

    def run(self, payload: Any, context: Dict[str, Any]) -> AgentResult:
        return super().run(payload=payload, context=context)
