from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class BookSpec:
    title: str
    audience: str
    rigor_level: str
    primary_topics: List[str]
    output_lang: str
    style_tone: Optional[str] = None
    license: Optional[str] = None
    exclusions: Optional[List[str]] = None
    references: Optional[List[str]] = None
    constraints: Optional[Dict[str, str]] = None


@dataclass
class Section:
    id: str
    title: str
    bullets: List[str] = field(default_factory=list)
    figures_expected: int = 0
    intro: Optional[str] = None
    summary: Optional[str] = None


@dataclass
class Chapter:
    id: str
    title: str
    sections: List[Section]
    learning_objectives: List[str] = field(default_factory=list)
    key_results: List[str] = field(default_factory=list)
    exercises_expected: int = 0
    intro_required: bool = True


@dataclass
class Part:
    id: str
    title: str
    chapters: List[Chapter]
    goal: Optional[str] = None


@dataclass
class BookOutline:
    parts: List[Part]


@dataclass
class StyleGuide:
    tone_of_voice: str
    notation: Dict[str, str]
    theorem_env_names: Dict[str, str] = field(default_factory=dict)
    numbering_scheme: str = "section"
    citation_style: Optional[str] = None
    color_palette: List[str] = field(default_factory=list)
    figure_style: Dict[str, str] = field(default_factory=dict)


@dataclass
class Block:
    type: str
    text: str
    id: Optional[str] = None
    label: Optional[str] = None
    symbols_introduced: List[str] = field(default_factory=list)
    refs: List[str] = field(default_factory=list)
    metadata: Dict[str, str] = field(default_factory=dict)


@dataclass
class SectionDraft:
    section_id: str
    blocks: List[Block]


@dataclass
class FigureSpec:
    id: str
    caption: str
    intent: str
    data_source: Optional[str] = None
    palette: Optional[str] = None
    size_hint: Optional[str] = None
    format_hint: Optional[str] = None


@dataclass
class FigureSpecs:
    section_id: str
    figures: List[FigureSpec]


@dataclass
class LaTeXProject:
    main_tex: str
    preamble: Dict[str, str]
    chapters: List[str]
    assets_dir: Optional[str] = None
    labels: Dict[str, str] = field(default_factory=dict)
    toc: bool = True
    bibliography: Optional[str] = None
