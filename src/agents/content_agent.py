from __future__ import annotations

from typing import Any, Dict

from src.agents.llm_agent import LlmAgent
from src.agents.base import AgentResult


class ContentAgent(LlmAgent):
    name = "ContentAgent"
    role = "text"

    def build_prompt(self, payload: Any, context: Dict[str, Any]) -> str:
        section = context.get("section", "")
        style = payload.get("style") or {}
        outline = payload.get("outline") or {}
        return (
            "Ты ContentAgent. Создай SectionDraft v1 (JSON) для заданной секции outline. "
            "Блоки blocks[].type ∈ {intro,definition,theorem,lemma,proof,example,exercise,remark,note,figure_placeholder,equation}. "
            "Каждый блок: type, text, id?, label?, symbols_introduced[], refs[]. Стиль придерживается StyleGuide.\n\n"
            "Ответ ТОЛЬКО JSON, валидный по schema section_draft.schema.json.\n\n"
            f"StyleGuide:\n{style}\n\nOutline:\n{outline}\n\nTarget section id/title:\n{section}"
        )

    def run(self, payload: Any, context: Dict[str, Any]) -> AgentResult:
        return super().run(payload=payload, context=context)
