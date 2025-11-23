# ruff: noqa: E402
from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from typing import Any, Dict, List

import streamlit as st

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.append(str(ROOT))

from src.orchestrator.factory import build_default_agents
from src.orchestrator.pipeline import Pipeline

STATE_PATH = Path("data/state_ui.json")


def load_state_file(path: Path) -> Dict[str, Any]:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}


def aggregate_issues(state: Dict[str, Any]) -> List[Dict[str, Any]]:
    items: List[Dict[str, Any]] = []
    for k, v in state.get("artifacts", {}).items():
        if k.endswith("_issues") and isinstance(v, list):
            for issue in v:
                if isinstance(issue, dict):
                    items.append(issue)
    return items


def run_pipeline(prompt: str, mock_build: bool, dry_run: bool, reset: bool) -> Dict[str, Any]:
    if reset and STATE_PATH.exists():
        STATE_PATH.unlink()
    os.environ["OPENROUTER_DRY_RUN"] = "1" if dry_run else "0"
    agents = build_default_agents()
    pipeline = Pipeline(agents=agents, state_path=str(STATE_PATH))
    pipeline.run(context={"user_request": prompt, "mock_build": mock_build})
    return load_state_file(STATE_PATH)


def main():
    st.set_page_config(page_title="Book Creator", layout="wide")
    st.title("Book Creator (demo)")
    st.write("Минимальный интерфейс запуска конвейера: вводите запрос, получайте PDF/логи/стейт.")

    with st.form("book_form"):
        prompt = st.text_area("Запрос пользователя", height=150, placeholder="Учебник по линейной алгебре для студентов...")
        col1, col2, col3 = st.columns(3)
        with col1:
            mock_build = st.checkbox("Мок-сборка PDF", value=True)
        with col2:
            dry_run = st.checkbox("Dry-run (не бить в OpenRouter)", value=True)
        with col3:
            reset = st.checkbox("Сбросить стейт перед запуском", value=True)
        submitted = st.form_submit_button("Запустить")

    if submitted:
        if not prompt.strip():
            st.warning("Введите запрос.")
        else:
            with st.spinner("Запускаю конвейер..."):
                state = run_pipeline(prompt, mock_build, dry_run, reset)
            st.success("Готово. Стейт сохранён в data/state_ui.json.")

            st.subheader("Итоговый стейт")
            st.json(state)

            artifacts = state.get("artifacts", {}) if isinstance(state, dict) else {}
            issues = aggregate_issues(state)

            st.subheader("Issues")
            if issues:
                st.table(issues)
            else:
                st.write("Нет issues.")

            pdf_path = artifacts.get("pdf_build", {}).get("output_pdf") if isinstance(artifacts.get("pdf_build"), dict) else None
            log_path = artifacts.get("pdf_build", {}).get("logs") if isinstance(artifacts.get("pdf_build"), dict) else None

            if pdf_path and Path(pdf_path).exists():
                st.write(f"PDF: {pdf_path}")
                with open(pdf_path, "rb") as f:
                    st.download_button("Скачать PDF", data=f, file_name="book.pdf")
            if log_path and Path(log_path).exists():
                st.write(f"Лог сборки: {log_path}")
                st.code(Path(log_path).read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
