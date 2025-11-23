from __future__ import annotations

from typing import Dict

from src.agents.consistency_agent import ConsistencyAgent
from src.agents.content_agent import ContentAgent
from src.agents.crossref_agent import CrossRefAgent
from src.agents.figure_design_agent import FigureDesignAgent
from src.agents.figure_guard_agent import FigureGuardAgent
from src.agents.figure_render_agent import FigureRenderAgent
from src.agents.language_polish_agent import LanguagePolishAgent
from src.agents.latex_builder_agent import LaTeXBuilderAgent
from src.agents.layout_guard_agent import LayoutGuardAgent
from src.agents.math_rigor_agent import MathRigorAgent
from src.agents.outline_agent import OutlineAgent
from src.agents.pedagogy_agent import PedagogyAgent
from src.agents.pdf_build_agent import PdfBuildAgent
from src.agents.project_packager_agent import ProjectPackagerAgent
from src.agents.spec_agent import SpecAgent
from src.agents.style_agent import StyleGuidelineAgent
from src.orchestrator.state import PipelineStep


def build_default_agents() -> Dict[PipelineStep, object]:
    """Создаёт набор агентов для всех этапов."""
    return {
        PipelineStep.SPEC: SpecAgent(),
        PipelineStep.OUTLINE: OutlineAgent(),
        PipelineStep.STYLE: StyleGuidelineAgent(),
        PipelineStep.DRAFTING: ContentAgent(),
        PipelineStep.MATH_CHECK: MathRigorAgent(),
        PipelineStep.PEDAGOGY: PedagogyAgent(),
        PipelineStep.POLISH: LanguagePolishAgent(),
        PipelineStep.FIGURE_DESIGN: FigureDesignAgent(),
        PipelineStep.FIGURE_RENDER: FigureRenderAgent(),
        PipelineStep.LATEX_BUILD: LaTeXBuilderAgent(),
        PipelineStep.PROJECT_PACKAGER: ProjectPackagerAgent(),
        PipelineStep.CROSSREF: CrossRefAgent(),
        PipelineStep.PDF_BUILD: PdfBuildAgent(),
        PipelineStep.FIGURE_GUARD: FigureGuardAgent(),
        PipelineStep.LAYOUT_GUARD: LayoutGuardAgent(),
        PipelineStep.CONSISTENCY: ConsistencyAgent(),
    }
