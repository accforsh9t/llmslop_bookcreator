#!/usr/bin/env python3
# ruff: noqa: E402
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT))

from src.orchestrator.factory import build_default_agents
from src.orchestrator.pipeline import Pipeline


def main() -> int:
    agents = build_default_agents()
    state_path = Path("data/state.json")
    pipeline = Pipeline(agents=agents, state_path=str(state_path))
    pipeline.run(context={"mock": True})
    print(f"Pipeline finished. State saved to {state_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
