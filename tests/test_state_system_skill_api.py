from __future__ import annotations

import json
import subprocess
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
GET_LEVEL = REPO_ROOT / "state-system" / "vibe-english-learning" / "scripts" / "get_level.py"
UPSERT_PROFILE = REPO_ROOT / "state-system" / "vibe-english-learning" / "scripts" / "upsert_profile.py"
GET_LEARNING_STATUS = (
    REPO_ROOT / "state-system" / "vibe-english-learning" / "scripts" / "get_learning_status.py"
)
RESET_LEARNING_STATE = (
    REPO_ROOT / "state-system" / "vibe-english-learning" / "scripts" / "reset_learning_state.py"
)
EARN_POINTS = REPO_ROOT / "state-system" / "vibe-english-learning" / "scripts" / "earn_xp.py"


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


class TestStateSystemSkillApiScripts(unittest.TestCase):
    def test_level_init_override_and_status_output_is_sanitized(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            db_path = str(Path(td) / "progress.sqlite")

            out0 = _run(["python3", str(GET_LEVEL), "--db", db_path])
            self.assertFalse(out0["initialized"])
            self.assertIsNone(out0["level"])

            created = _run(["python3", str(UPSERT_PROFILE), "--db", db_path, "--level", "2", "--ts", "1"])
            self.assertTrue(created["created"])
            self.assertTrue(created["changed"])
            self.assertEqual(created["profile"]["level"], 2)
            self.assertNotIn("xp", json.dumps(created))

            out1 = _run(["python3", str(GET_LEVEL), "--db", db_path])
            self.assertTrue(out1["initialized"])
            self.assertEqual(out1["level"], 2)

            # Idempotent if level is unchanged.
            again = _run(["python3", str(UPSERT_PROFILE), "--db", db_path, "--level", "2", "--ts", "2"])
            self.assertFalse(again["created"])
            self.assertFalse(again["changed"])
            self.assertNotIn("xp", json.dumps(again))

            # Override to L3.
            changed = _run(["python3", str(UPSERT_PROFILE), "--db", db_path, "--level", "3", "--ts", "3"])
            self.assertFalse(changed["created"])
            self.assertTrue(changed["changed"])
            self.assertEqual(changed["profile"]["level"], 3)
            self.assertNotIn("xp", json.dumps(changed))

            status = _run(["python3", str(GET_LEARNING_STATUS), "--db", db_path])
            self.assertTrue(status["initialized"])
            self.assertEqual(status["level"], 3)
            self.assertIn("points_total", status)
            self.assertIn("known_words_count", status)
            self.assertNotIn("xp", json.dumps(status))

    def test_reset_clears_profile_and_requires_reinit(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            db_path = str(Path(td) / "progress.sqlite")

            _run(["python3", str(UPSERT_PROFILE), "--db", db_path, "--level", "2", "--ts", "1"])
            _run(
                ["python3", str(EARN_POINTS), "--db", db_path, "--ts", "2"],
                stdin="Hello world API",
            )

            status_before = _run(["python3", str(GET_LEARNING_STATUS), "--db", db_path])
            self.assertTrue(status_before["initialized"])
            self.assertGreaterEqual(status_before["event_count"], 1)

            reset_out = _run(["python3", str(RESET_LEARNING_STATE), "--db", db_path, "--ts", "3"])
            self.assertTrue(reset_out["reset"])
            self.assertTrue(reset_out["was_initialized"])
            self.assertGreaterEqual(reset_out["deleted_events"], 1)
            self.assertNotIn("xp", json.dumps(reset_out))

            out_level = _run(["python3", str(GET_LEVEL), "--db", db_path])
            self.assertFalse(out_level["initialized"])
            self.assertIsNone(out_level["level"])

            status_after = _run(["python3", str(GET_LEARNING_STATUS), "--db", db_path])
            self.assertFalse(status_after["initialized"])


if __name__ == "__main__":
    unittest.main()
