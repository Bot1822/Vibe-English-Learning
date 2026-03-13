from __future__ import annotations

import sys
from pathlib import Path


def add_skill_scripts_to_syspath() -> Path:
    """
    Allow tests to import modules used by the skill and its companion tooling without packaging.

    We intentionally avoid turning the skill into a Python package because the skill folder
    name contains hyphens (not a valid module name). Tests import modules like:

        import text_cleaning
        import leveling
        import db

    Paths inserted:
    - Core modules (installed with the skill): `skills/vibe-english-learning/scripts/`
    - Plugin/tooling modules (not required by the skill itself): `state-system/vibe-english-learning/scripts/`

    This helper inserts these directories at the front of sys.path to avoid accidentally importing
    similarly-named modules from elsewhere.
    """

    repo_root = Path(__file__).resolve().parents[1]
    core_scripts_dir = repo_root / "skills" / "vibe-english-learning" / "scripts"
    plugin_scripts_dir = repo_root / "state-system" / "vibe-english-learning" / "scripts"

    # Maintain order: core first, then plugin.
    # (We insert at sys.path[0], so insert plugin first, then core.)
    for p in [plugin_scripts_dir, core_scripts_dir]:
        s = str(p)
        if s not in sys.path:
            sys.path.insert(0, s)

    return core_scripts_dir
