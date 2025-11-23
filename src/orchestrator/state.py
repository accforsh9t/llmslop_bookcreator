from __future__ import annotations

import json
from dataclasses import dataclass, asdict, field
from enum import Enum
from pathlib import Path
from typing import Any, Dict

from src.models.issues import Issues


class PipelineStep(str, Enum):
    SPEC = "spec"
    OUTLINE = "outline"
    STYLE = "style"
    DRAFTING = "drafting"
    MATH_CHECK = "math_check"
    PEDAGOGY = "pedagogy"
    POLISH = "polish"
    FIGURE_DESIGN = "figure_design"
    FIGURE_RENDER = "figure_render"
    LATEX_BUILD = "latex_build"
    PROJECT_PACKAGER = "project_packager"
    CROSSREF = "crossref"
    PDF_BUILD = "pdf_build"
    FIGURE_GUARD = "figure_guard"
    LAYOUT_GUARD = "layout_guard"
    CONSISTENCY = "consistency"
    DONE = "done"


@dataclass
class PipelineState:
    step: PipelineStep = PipelineStep.SPEC
    artifacts: Dict[str, Any] = field(default_factory=dict)
    issues: Issues = field(default_factory=Issues)
    passes: int = 0
    dirty_sections: Dict[str, bool] = field(default_factory=dict)
    rewinds: Dict[str, int] = field(default_factory=dict)
    section_rewinds: Dict[str, int] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "step": self.step.value,
            "artifacts": self.artifacts,
            "issues": self._issues_to_dict(),
            "passes": self.passes,
            "dirty_sections": self.dirty_sections,
            "rewinds": self.rewinds,
            "section_rewinds": self.section_rewinds,
        }

    def _issues_to_dict(self) -> Dict[str, Any]:
        return {k: [asdict(i) for i in v] for k, v in self.issues._all_buckets().items()}

    @staticmethod
    def from_file(path: str) -> "PipelineState":
        p = Path(path)
        if not p.exists():
            return PipelineState()
        with p.open("r", encoding="utf-8") as f:
            raw = json.load(f)
        state = PipelineState()
        state.step = PipelineStep(raw.get("step", PipelineStep.SPEC))
        state.artifacts = raw.get("artifacts", {})
        state.passes = raw.get("passes", 0)
        state.dirty_sections = raw.get("dirty_sections", {})
        state.rewinds = raw.get("rewinds", {})
        state.section_rewinds = raw.get("section_rewinds", {})
        # issues left empty; they can be rehydrated as needed
        return state

    def save(self, path: str) -> None:
        p = Path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        with p.open("w", encoding="utf-8") as f:
            json.dump(self.to_dict(), f, ensure_ascii=True, indent=2)
