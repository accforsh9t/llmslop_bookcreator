from __future__ import annotations

from typing import Any, Dict

from src.agents.llm_agent import LlmAgent
from src.agents.base import AgentResult


class StyleGuidelineAgent(LlmAgent):
    name = "StyleGuidelineAgent"
    role = "text"

    def build_prompt(self, payload: Any, context: Dict[str, Any]) -> str:
        book_spec = payload.get("spec") or {}
        return (
            "Ты StyleGuidelineAgent. Сформируй StyleGuide v1 (JSON). "
            "Поля: tone_of_voice, notation{vectors,scalars,sets,operators}, theorem_env_names{theorem,lemma,proposition,corollary,definition,example,exercise}, "
            "numbering_scheme, citation_style, color_palette[], figure_style{fonts,line_width,dpi_min,bg_rules}. "
            "Ответ ТОЛЬКО JSON, валидный по schema style_guide.schema.json.\n\n"
            f"BookSpec:\n{book_spec}"
        )

    def run(self, payload: Any, context: Dict[str, Any]) -> AgentResult:
        return super().run(payload=payload, context=context)
