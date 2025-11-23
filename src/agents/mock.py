from __future__ import annotations

from typing import Any, Dict

from src.agents.base import Agent, AgentResult


class MockAgent(Agent):
    """Возвращает входной payload без изменений (для мок-прогонов)."""

    name = "MockAgent"

    def run(self, payload: Any, context: Dict[str, Any]) -> AgentResult:
        return AgentResult(output={"echo": payload, "note": "mock run"}, metadata={"mock": True})
