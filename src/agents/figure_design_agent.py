from __future__ import annotations

from typing import Any, Dict

from src.agents.llm_agent import LlmAgent
from src.agents.base import AgentResult


class FigureDesignAgent(LlmAgent):
    name = "FigureDesignAgent"
    role = "text"

    def build_prompt(self, payload: Any, context: Dict[str, Any]) -> str:
        draft = payload.get("drafting") or {}
        style = payload.get("style") or {}
        return (
            "Ты FigureDesignAgent. Определи какие рисунки нужны для SectionDraft v1.\n"
            "- Выдай FigureSpecs v1: section_id, figures[].{id,caption,intent,data_source?,palette?,size_hint,format_hint}.\n"
            "- Учитывай StyleGuide (palette, dpi_min, line_width, шрифты).\n"
            "Ответ ТОЛЬКО JSON, валидный по schema figure_specs.schema.json.\n"
            f"StyleGuide:\n{style}\nDraft:\n{draft}"
        )

    def run(self, payload: Any, context: Dict[str, Any]) -> AgentResult:
        return super().run(payload=payload, context=context)
