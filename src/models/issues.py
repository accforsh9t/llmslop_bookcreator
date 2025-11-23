from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class Issue:
    id: str
    severity: str  # blocker | major | minor
    msg: str
    location: Optional[str] = None
    suggested_fix: Optional[str] = None


@dataclass
class Issues:
    math: List[Issue] = field(default_factory=list)
    pedagogy: List[Issue] = field(default_factory=list)
    crossref: List[Issue] = field(default_factory=list)
    layout: List[Issue] = field(default_factory=list)
    figures: List[Issue] = field(default_factory=list)
    consistency: List[Issue] = field(default_factory=list)
    warnings: List[Issue] = field(default_factory=list)

    def has_blockers_or_majors(self) -> bool:
        return any(
            issue.severity in {"blocker", "major"}
            for bucket in self._all_buckets().values()
            for issue in bucket
        )

    def _all_buckets(self) -> Dict[str, List[Issue]]:
        return {
            "math": self.math,
            "pedagogy": self.pedagogy,
            "crossref": self.crossref,
            "layout": self.layout,
            "figures": self.figures,
            "consistency": self.consistency,
            "warnings": self.warnings,
        }
