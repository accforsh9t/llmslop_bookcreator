from __future__ import annotations

import abc
from dataclasses import dataclass
from typing import Any, Dict, Optional


@dataclass
class AgentResult:
    output: Any
    issues: Optional[Any] = None
    metadata: Optional[Dict[str, Any]] = None


class Agent(abc.ABC):
    """Базовый интерфейс агента."""

    name: str = "Agent"
    role: str = "text"

    @abc.abstractmethod
    def run(self, payload: Any, context: Dict[str, Any]) -> AgentResult:
        raise NotImplementedError
