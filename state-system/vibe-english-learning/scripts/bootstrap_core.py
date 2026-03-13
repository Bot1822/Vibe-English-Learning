from __future__ import annotations

import sys
from pathlib import Path


def add_skill_core_to_sys_path() -> Path | None:
    """
    Ensure the core learning-state modules (db/config/leveling/etc.) are importable.

    The "core" lives under the installed skill folder:
      $HOME/.codex/skills/vibe-english-learning/scripts/

    For local development (this repo), fall back to:
      <repo>/skills/vibe-english-learning/scripts/

    We insert at index 1 (not 0) so the current script directory keeps priority, which
    allows this folder to provide plugin-only modules like text_cleaning.py.
    """

    candidates: list[Path] = [
        Path.home() / ".codex" / "skills" / "vibe-english-learning" / "scripts",
        Path(__file__).resolve().parents[3] / "skills" / "vibe-english-learning" / "scripts",
    ]

    for p in candidates:
        if not p.exists():
            continue
        s = str(p)
        if s not in sys.path:
            sys.path.insert(1, s)
        return p

    return None

