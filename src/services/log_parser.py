from __future__ import annotations

import re
from pathlib import Path
from typing import Dict

OVERFULL_RE = re.compile(r"Overfull \\hbox")
UNDERFULL_RE = re.compile(r"Underfull \\hbox")


def parse_tex_log(log_path: str) -> Dict[str, int]:
    """Простой парсер логов LaTeX. Возвращает счётчики overfull/underfull."""
    path = Path(log_path)
    if not path.exists():
        return {"overfull": 0, "underfull": 0}
    overfull = 0
    underfull = 0
    try:
        for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
            if OVERFULL_RE.search(line):
                overfull += 1
            if UNDERFULL_RE.search(line):
                underfull += 1
    except Exception:
        return {"overfull": 0, "underfull": 0}
    return {"overfull": overfull, "underfull": underfull}
