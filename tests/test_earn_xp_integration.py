from __future__ import annotations

import json
import subprocess
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
INIT_PROFILE = REPO_ROOT / "vibe-english-learning" / "scripts" / "init_profile.py"
EARN_XP = REPO_ROOT / "vibe-english-learning" / "scripts" / "earn_xp.py"
STATUS = REPO_ROOT / "vibe-english-learning" / "scripts" / "status.py"
SET_LEVEL = REPO_ROOT / "vibe-english-learning" / "scripts" / "set_level.py"
SET_CONFIG = REPO_ROOT / "vibe-english-learning" / "scripts" / "set_config.py"


def _run(cmd: list[str], *, stdin: str | None = None) -> dict:
    res = subprocess.run(
        cmd,
        input=stdin,
        text=True,
        capture_output=True,
        check=False,
    )
    if res.returncode != 0:
        raise AssertionError(f"Command failed: {cmd}\nstdout:\n{res.stdout}\nstderr:\n{res.stderr}")
    try:
        return json.loads(res.stdout)
    except Exception as e:
        raise AssertionError(
            f"Command did not output valid JSON: {cmd}\nstdout:\n{res.stdout}\nstderr:\n{res.stderr}"
        ) from e


class TestInitProfile(unittest.TestCase):
    def test_creates_profile_and_is_idempotent(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            db_path = str(Path(td) / "progress.sqlite")

            created1 = _run(
                ["python3", str(INIT_PROFILE), "--db", db_path, "--level", "1", "--ts", "123"]
            )
            self.assertTrue(created1["created"])
            profile1 = created1["profile"]
            self.assertEqual(profile1["profile_id"], "default")
            self.assertEqual(profile1["level"], 1)
            self.assertEqual(profile1["xp_total"], 0)
            self.assertEqual(profile1["level_xp_anchor"], 0)
            self.assertEqual(profile1["progress_mode"], "levelup")
            self.assertEqual(profile1["level_change_policy"], "ask")

            created2 = _run(
                ["python3", str(INIT_PROFILE), "--db", db_path, "--level", "1", "--ts", "999"]
            )
            self.assertFalse(created2["created"])
            profile2 = created2["profile"]
            # Must not mutate existing profile
            self.assertEqual(profile2, profile1)

    def test_creates_parent_directory(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            db_path = str(Path(td) / "nested" / "progress.sqlite")
            out = _run(["python3", str(INIT_PROFILE), "--db", db_path, "--level", "1", "--ts", "1"])
            self.assertTrue(Path(db_path).exists())
            self.assertTrue(out["created"])


if __name__ == "__main__":
    unittest.main()

