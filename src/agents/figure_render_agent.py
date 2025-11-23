from __future__ import annotations

import base64
import os
from pathlib import Path
from typing import Any, Dict, List, Optional
from urllib.parse import urlparse
from urllib.request import urlopen

from src.agents.base import AgentResult
from src.agents.image_agent import ImageAgent


class FigureRenderAgent(ImageAgent):
    name = "FigureRenderAgent"
    role = "image"

    def build_prompt(self, payload: Any, context: Dict[str, Any], figure: Dict[str, Any]) -> str:
        style = payload.get("style") or {}
        return (
            "Сгенерируй изображение по FigureSpec с учётом StyleGuide. "
            "Не возвращай LaTeX, только визуальную сцену.\n"
            f"StyleGuide:\n{style}\nFigureSpec:\n{figure}"
        )

    def run(self, payload: Any, context: Dict[str, Any]) -> AgentResult:
        specs = payload.get("figure_design") or {}
        figures: List[Dict[str, Any]] = specs.get("figures", []) if isinstance(specs, dict) else []
        assets: List[Dict[str, Any]] = []
        latex_snippets: List[str] = []
        issues: List[Dict[str, Any]] = []

        assets_dir = context.get("paths", {}).get("assets_dir", "assets")
        assets_path = Path(assets_dir)
        assets_path.mkdir(parents=True, exist_ok=True)

        cfg = self._config_from_registry(context)
        for fig in figures:
            fig_id = fig.get("id", "fig")
            ext = self._figure_ext(fig)
            prompt = self.build_prompt(payload, context, fig)
            response = self.client.generate_image(
                prompt=prompt,
                model=self.model_override or None,
                config=cfg,
                size=fig.get("size_hint") or cfg.size,
            )
            saved_path = self._save_image_response(response, assets_path, fig_id, ext)
            if not saved_path:
                issues.append(
                    {
                        "id": f"fig_{fig_id}_save_error",
                        "severity": "major",
                        "msg": "Не удалось сохранить изображение, вставлен плейсхолдер",
                        "location": fig_id,
                    }
                )
                latex_snippets.append(self._placeholder_snippet(fig_id, fig.get("caption", "")))
                continue
            assets.append(
                {"id": fig_id, "path": str(saved_path), "caption": fig.get("caption", ""), "format": ext}
            )
            latex_snippets.append(
                "\\begin{figure}[ht]\n"
                "\\centering\n"
                f"\\includegraphics{{{saved_path}}}\n"
                f"\\caption{{{fig.get('caption','')}}}\n"
                f"\\label{{fig:{fig_id}}}\n"
                "\\end{figure}\n"
            )

        return AgentResult(output={"assets": assets, "latex_snippets": latex_snippets}, issues=issues or None)

    def _config_from_registry(self, context: Dict[str, Any]):
        selection = self.model_registry.for_agent(agent_name=self.name, default_role=self.role)
        api_key = os.getenv(selection.api_key_env, "")
        from src.services.openrouter_client import OpenRouterConfig

        return OpenRouterConfig(
            api_base=selection.api_base,
            api_key=api_key,
            timeout_seconds=selection.timeout_seconds,
            temperature=selection.temperature,
            max_tokens=selection.max_tokens,
            max_retries=selection.max_retries,
            size=selection.size,
        )

    def _save_image_response(
        self, response: Dict[str, Any], assets_path: Path, fig_id: str, ext: str = "png"
    ) -> Optional[Path]:
        if not isinstance(response, dict):
            return None
        url = response.get("image_url") or response.get("url")
        b64 = None
        data = response.get("data")
        if isinstance(data, list) and data:
            first = data[0]
            if isinstance(first, dict):
                url = url or first.get("url")
                b64 = first.get("b64_json")
        target = assets_path / f"{fig_id}.{ext}"
        try:
            if b64:
                raw = base64.b64decode(b64)
                target.write_bytes(raw)
                return target
            if url and urlparse(url).scheme in {"http", "https"}:
                with urlopen(url) as resp:
                    target.write_bytes(resp.read())
                return target
            # dry-run fallback
            target.write_bytes(b"")
            return target
        except Exception:
            return None

    def _figure_ext(self, fig: Dict[str, Any]) -> str:
        hint = fig.get("format_hint")
        if isinstance(hint, str):
            return hint.replace(".", "").lower()
        url = fig.get("data_source")
        if isinstance(url, str):
            parsed = urlparse(url)
            suffix = Path(parsed.path).suffix.lower()
            if suffix:
                return suffix.lstrip(".")
        return "png"

    def _placeholder_snippet(self, fig_id: str, caption: str) -> str:
        return (
            "\\begin{figure}[ht]\n"
            "\\centering\n"
            "\\fbox{\\parbox{0.8\\linewidth}{Placeholder for "
            f"{fig_id}: {caption}}}\n"
            f"\\caption{{{caption}}}\n"
            f"\\label{{fig:{fig_id}}}\n"
            "\\end{figure}\n"
        )
