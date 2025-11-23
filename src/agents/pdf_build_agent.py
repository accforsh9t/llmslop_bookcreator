from __future__ import annotations

from typing import Any, Dict

from pathlib import Path
from typing import List

from src.agents.llm_agent import LlmAgent
from src.agents.base import AgentResult


class PdfBuildAgent(LlmAgent):
    name = "PdfBuildAgent"
    role = "text"

    def build_prompt(self, payload: Any, context: Dict[str, Any]) -> str:
        project = payload.get("project_packager") or {}
        return (
            "Ты PdfBuildAgent. Подготовь инструкцию/скрипт для сборки PDF из LaTeXProject.\n"
            "- Укажи какие файлы компилировать, последовательность (pdflatex/biber/pdflatex), ожидаемые выходы.\n"
            "- Выход JSON по схеме pdf_build.schema.json: {\"build_steps\": [...], \"logs\": \"...\", \"output_pdf\"?}.\n"
            f"LaTeXProject:\n{project}"
        )

    def run(self, payload: Any, context: Dict[str, Any]) -> AgentResult:
        paths = context.get("paths", {})
        artifacts_dir = paths.get("artifacts_dir", "data/artifacts")
        build_log = f"{artifacts_dir}/build.log"
        output_pdf = f"{artifacts_dir}/book.pdf"

        mock_build = context.get("mock_build", True)
        issues = None
        from subprocess import run, CalledProcessError
        script = "scripts/build_pdf_mock.sh" if mock_build else "scripts/build_pdf_real.sh"
        args = [script, ".", artifacts_dir, "main.tex"]

        # Если есть latex_build, собираем main.tex
        latex_blocks = payload.get("latex_build")
        if latex_blocks:
            self._write_main_tex(artifacts_dir, latex_blocks)

        try:
            run(args, check=True)
        except (CalledProcessError, FileNotFoundError) as exc:
            issues = [
                {
                    "id": "pdf_build_failed",
                    "severity": "major",
                    "msg": f"Build failed: {exc}",
                    "location": artifacts_dir,
                }
            ]
        result = {
            "build_steps": ["pdflatex main.tex", "biber main (если нужен)", "pdflatex main.tex"],
            "logs": build_log,
            "output_pdf": output_pdf,
        }
        # В реальном режиме можно было бы вызвать super().run для LLM-инструкции,
        # но здесь возвращаем локальный результат.
        return AgentResult(output=result, issues=issues)

    def _write_main_tex(self, artifacts_dir: str, latex_blocks: Any) -> None:
        Path(artifacts_dir).mkdir(parents=True, exist_ok=True)
        main_tex = Path(artifacts_dir) / "main.tex"
        blocks: List[str] = []
        if isinstance(latex_blocks, dict):
            # ожидание: latex_build может быть dict with section entries or nested
            for v in latex_blocks.values():
                if isinstance(v, str):
                    blocks.append(v)
                elif isinstance(v, dict) and "latex" in v:
                    blocks.append(str(v["latex"]))
                elif isinstance(v, list):
                    blocks.extend([str(item) for item in v])
        elif isinstance(latex_blocks, list):
            blocks.extend([str(item) for item in latex_blocks])
        body = "\n\n".join(blocks) if blocks else "% no content"
        main_tex.write_text(
            "\\documentclass{article}\n"
            "\\usepackage{amsmath,amsthm,amssymb}\n"
            "\\usepackage{graphicx}\n"
            "\\usepackage{hyperref}\n"
            "\\begin{document}\n"
            f"{body}\n"
            "\\end{document}\n",
            encoding="utf-8",
        )
