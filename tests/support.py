from __future__ import annotations

import sys
from pathlib import Path


def add_skill_scripts_to_syspath() -> Path:
    """
    Allow tests to import modules from `state-system/vibe-english-learning/scripts/` without packaging.

    We intentionally avoid turning the skill into a Python package because the skill folder
    name contains hyphens (not a valid module name). Tests import modules like:

        import text_cleaning
        import leveling
        import db

    This helper inserts the scripts directory at the front of sys.path to avoid accidentally
    importing similarly-named modules from elsewhere.
    """

    repo_root = Path(__file__).resolve().parents[1]
    scripts_dir = repo_root / "state-system" / "vibe-english-learning" / "scripts"
    sys.path.insert(0, str(scripts_dir))
    return scripts_dir
