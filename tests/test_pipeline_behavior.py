# ruff: noqa: E402
from dataclasses import dataclass
from pathlib import Path
import sys
from typing import Any, Dict

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.append(str(ROOT))

from src.agents.base import Agent, AgentResult
from src.orchestrator.pipeline import Pipeline
from src.orchestrator.state import PipelineStep
from src.services.cache import ArtifactCache


@dataclass
class BlockerAgent(Agent):
    name: str = "BlockerAgent"
    role: str = "text"

    def run(self, payload: Any, context: Dict[str, Any]) -> AgentResult:
        issues = [{"id": "e1", "severity": "blocker", "msg": "stop"}]
        return AgentResult(output={"ok": False}, issues=issues)


class NonCriticalAgent(Agent):
    name: str = "NonCriticalAgent"
    role: str = "text"

    def __init__(self) -> None:
        self.calls = 0

    def run(self, payload: Any, context: Dict[str, Any]) -> AgentResult:
        self.calls += 1
        if self.calls == 1:
            issues = [{"id": "m1", "severity": "minor", "msg": "minor issue", "location": "sec-1"}]
            return AgentResult(output={"ok": False}, issues=issues)
        return AgentResult(output={"ok": True}, issues=None)


def test_pipeline_stops_on_blocker(tmp_path):
    state_path = tmp_path / "state.json"
    pipeline = Pipeline(
        agents={PipelineStep.SPEC: BlockerAgent()},
        cache=ArtifactCache(cache_dir=tmp_path / "cache"),
        state_path=str(state_path),
    )
    pipeline.run()
    # остаётся на шаге SPEC из-за блокера
    assert pipeline.state.step == PipelineStep.SPEC
    assert pipeline.state.artifacts.get("spec") == {"ok": False}
    assert pipeline.state.artifacts.get("spec_issues")[0]["severity"] == "blocker"


def test_pipeline_rewinds_on_minor_issue(tmp_path):
    state_path = tmp_path / "state.json"
    agent = NonCriticalAgent()
    pipeline = Pipeline(
        agents={PipelineStep.MATH_CHECK: agent},
        cache=ArtifactCache(cache_dir=tmp_path / "cache"),
        state_path=str(state_path),
    )
    pipeline.state.step = PipelineStep.MATH_CHECK
    pipeline.run()
    # Был один откат math_check -> drafting, затем успешный проход.
    assert pipeline.state.rewinds.get("math_check") == 1
    assert pipeline.state.section_rewinds.get("sec-1") == 1
    assert pipeline.state.step == PipelineStep.DONE
    assert agent.calls >= 2
