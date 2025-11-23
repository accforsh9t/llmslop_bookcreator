#!/usr/bin/env python3
import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.append(str(ROOT))

from src.orchestrator.factory import build_default_agents  # noqa: E402
from src.orchestrator.pipeline import Pipeline  # noqa: E402


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Запуск книжного пайплайна (LLM агентов).")
    parser.add_argument("--state", default="data/state.json", help="Путь к файлу стейта.")
    parser.add_argument("--user-request", required=True, help="Текст запроса от пользователя.")
    parser.add_argument("--reset", action="store_true", help="Удалить предыдущий стейт и начать с нуля.")
    parser.add_argument("--dry-run", action="store_true", help="Принудительно dry-run (не бить в OpenRouter).")
    parser.add_argument("--mock-build", action="store_true", help="Использовать моковую сборку PDF.")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    state_path = Path(args.state)
    if args.reset and state_path.exists():
        state_path.unlink()

    if args.dry_run:
        # Переключаем через env для LlmAgent/ImageAgent
        import os
        os.environ["OPENROUTER_DRY_RUN"] = "1"

    agents = build_default_agents()
    pipeline = Pipeline(agents=agents, state_path=str(state_path))
    pipeline.run(context={"user_request": args.user_request, "mock_build": args.mock_build})
    print(f"Pipeline finished. State saved to {state_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
