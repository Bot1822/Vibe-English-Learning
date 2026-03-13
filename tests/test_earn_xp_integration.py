from __future__ import annotations

import json
import subprocess
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
INIT_PROFILE = REPO_ROOT / "state-system" / "vibe-english-learning" / "scripts" / "init_profile.py"
EARN_XP = REPO_ROOT / "state-system" / "vibe-english-learning" / "scripts" / "earn_xp.py"
STATUS = REPO_ROOT / "state-system" / "vibe-english-learning" / "scripts" / "status.py"
SET_LEVEL = REPO_ROOT / "state-system" / "vibe-english-learning" / "scripts" / "set_level.py"
SET_CONFIG = REPO_ROOT / "state-system" / "vibe-english-learning" / "scripts" / "set_config.py"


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


class TestEarnXp(unittest.TestCase):
    def test_counts_words_excluding_code_blocks_and_tracks_new_words(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            db_path = str(Path(td) / "progress.sqlite")
            _run(["python3", str(INIT_PROFILE), "--db", db_path, "--level", "1", "--ts", "1"])

            body = "\n".join(
                [
                    "Hello",
                    "```python",
                    "print('Hello world')",
                    "```",
                    "world",
                ]
            )
            out1 = _run(["python3", str(EARN_XP), "--db", db_path, "--ts", "2"], stdin=body)
            self.assertEqual(out1["english_words"], 2)
            self.assertEqual(out1["unique_english_words"], 2)
            self.assertEqual(out1["new_words"], 2)
            self.assertEqual(out1["level_before"], 1)
            self.assertEqual(out1["level_after"], 1)

            out2 = _run(["python3", str(EARN_XP), "--db", db_path, "--ts", "3"], stdin=body)
            self.assertEqual(out2["english_words"], 2)
            self.assertEqual(out2["unique_english_words"], 2)
            self.assertEqual(out2["new_words"], 0)  # now known_words prevents bonus

    def test_stopwords_and_acronyms_not_eligible_for_new_word_bonus(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            db_path = str(Path(td) / "progress.sqlite")
            _run(["python3", str(INIT_PROFILE), "--db", db_path, "--level", "1", "--ts", "1"])

            out = _run(["python3", str(EARN_XP), "--db", db_path, "--ts", "2"], stdin="the and or API SQL")
            self.assertEqual(out["english_words"], 5)
            self.assertEqual(out["new_words"], 0)

    def test_urls_do_not_contribute_tokens(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            db_path = str(Path(td) / "progress.sqlite")
            _run(["python3", str(INIT_PROFILE), "--db", db_path, "--level", "1", "--ts", "1"])

            out = _run(
                ["python3", str(EARN_XP), "--db", db_path, "--ts", "2"],
                stdin="see https://example.com/path?q=1 now",
            )
            self.assertEqual(out["english_words"], 2)
            self.assertEqual(out["unique_english_words"], 2)

    def test_level_up_at_threshold(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            db_path = Path(td) / "progress.sqlite"
            _run(["python3", str(INIT_PROFILE), "--db", str(db_path), "--level", "1", "--ts", "1"])

            # Fast-forward close to the L1->L2 threshold (1000 XP).
            import sqlite3

            conn = sqlite3.connect(str(db_path))
            try:
                conn.execute("UPDATE profiles SET xp_total = 999, level = 1, level_xp_anchor = 0 WHERE profile_id = 'default'")
                conn.commit()
            finally:
                conn.close()

            out = _run(["python3", str(EARN_XP), "--db", str(db_path), "--ts", "2"], stdin="hello")
            self.assertTrue(out["leveled_up"])
            self.assertEqual(out["level_before"], 1)
            self.assertEqual(out["level_after"], 2)
            self.assertEqual(out["level_xp_anchor"], 1000)


class TestStatusAndConfigScripts(unittest.TestCase):
    def test_status_has_required_fields(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            db_path = str(Path(td) / "progress.sqlite")
            _run(["python3", str(INIT_PROFILE), "--db", db_path, "--level", "1", "--ts", "1"])

            out = _run(["python3", str(STATUS), "--db", db_path])
            self.assertEqual(out["profile_id"], "default")
            self.assertEqual(out["level"], 1)
            self.assertEqual(out["xp_total"], 0)
            self.assertEqual(out["level_xp_anchor"], 0)
            self.assertIn("next_level", out)
            self.assertIn("next_level_xp", out)
            self.assertIn("xp_to_next_level", out)
            self.assertEqual(out["progress_mode"], "levelup")
            self.assertEqual(out["level_change_policy"], "ask")

    def test_set_config_updates_only_provided_fields(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            db_path = str(Path(td) / "progress.sqlite")
            _run(["python3", str(INIT_PROFILE), "--db", db_path, "--level", "1", "--ts", "1"])

            out1 = _run(["python3", str(SET_CONFIG), "--db", db_path, "--progress-mode", "always", "--ts", "2"])
            self.assertTrue(out1["updated"])
            self.assertEqual(out1["profile"]["progress_mode"], "always")
            self.assertEqual(out1["profile"]["level_change_policy"], "ask")

            out2 = _run(
                ["python3", str(SET_CONFIG), "--db", db_path, "--level-change-policy", "keep_xp", "--ts", "3"]
            )
            self.assertTrue(out2["updated"])
            self.assertEqual(out2["profile"]["progress_mode"], "always")
            self.assertEqual(out2["profile"]["level_change_policy"], "keep_xp")

            out3 = _run(["python3", str(SET_CONFIG), "--db", db_path, "--ts", "4"])
            self.assertFalse(out3["updated"])


class TestSetLevel(unittest.TestCase):
    def test_keep_xp_sets_anchor_to_xp_total(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            db_path = str(Path(td) / "progress.sqlite")
            _run(["python3", str(INIT_PROFILE), "--db", db_path, "--level", "1", "--ts", "1"])

            # Earn some XP so xp_total is non-zero.
            _run(["python3", str(EARN_XP), "--db", db_path, "--ts", "2"], stdin="hello world")
            status1 = _run(["python3", str(STATUS), "--db", db_path])
            self.assertGreater(status1["xp_total"], 0)

            out = _run(
                ["python3", str(SET_LEVEL), "--db", db_path, "--level", "2", "--policy", "keep_xp", "--ts", "3"]
            )
            self.assertTrue(out["updated"])
            p = out["profile"]
            self.assertEqual(p["level"], 2)
            self.assertEqual(p["xp_total"], status1["xp_total"])
            self.assertEqual(p["level_xp_anchor"], p["xp_total"])

    def test_reset_xp_resets_xp_and_anchor(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            db_path = str(Path(td) / "progress.sqlite")
            _run(["python3", str(INIT_PROFILE), "--db", db_path, "--level", "1", "--ts", "1"])

            out = _run(
                ["python3", str(SET_LEVEL), "--db", db_path, "--level", "3", "--policy", "reset_xp", "--ts", "2"]
            )
            self.assertTrue(out["updated"])
            p = out["profile"]
            self.assertEqual(p["level"], 3)
            self.assertEqual(p["xp_total"], 3000)
            self.assertEqual(p["level_xp_anchor"], 3000)


if __name__ == "__main__":
    unittest.main()
