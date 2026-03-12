from __future__ import annotations

import unittest

from tests.support import add_skill_scripts_to_syspath


add_skill_scripts_to_syspath()

import leveling  # noqa: E402


class TestStartXpForLevel(unittest.TestCase):
    def test_start_xp_table(self) -> None:
        self.assertEqual(leveling.start_xp_for_level(1), 0)
        self.assertEqual(leveling.start_xp_for_level(2), 1000)
        self.assertEqual(leveling.start_xp_for_level(3), 3000)
        self.assertEqual(leveling.start_xp_for_level(4), 7000)
        self.assertEqual(leveling.start_xp_for_level(5), 14000)


class TestXpRequiredForNextLevel(unittest.TestCase):
    def test_required_xp_deltas(self) -> None:
        self.assertEqual(leveling.xp_required_for_next_level(1), 1000)
        self.assertEqual(leveling.xp_required_for_next_level(2), 2000)
        self.assertEqual(leveling.xp_required_for_next_level(3), 4000)
        self.assertEqual(leveling.xp_required_for_next_level(4), 7000)


class TestNextLevelInfo(unittest.TestCase):
    def test_next_level_info_normal(self) -> None:
        next_level, next_level_xp, xp_to_next = leveling.next_level_info(
            level=2,
            xp_total=1100,
            level_xp_anchor=1000,
        )
        self.assertEqual(next_level, 3)
        self.assertEqual(next_level_xp, 3000)
        self.assertEqual(xp_to_next, 1900)

    def test_next_level_info_level5(self) -> None:
        self.assertEqual(
            leveling.next_level_info(level=5, xp_total=999999, level_xp_anchor=0),
            (None, None, None),
        )


class TestApplyLeveling(unittest.TestCase):
    def test_no_level_up(self) -> None:
        level_after, xp_total, anchor_after, leveled_up = leveling.apply_leveling(
            level=1,
            xp_total=10,
            level_xp_anchor=0,
        )
        self.assertEqual(level_after, 1)
        self.assertEqual(xp_total, 10)
        self.assertEqual(anchor_after, 0)
        self.assertFalse(leveled_up)

    def test_single_level_up(self) -> None:
        level_after, xp_total, anchor_after, leveled_up = leveling.apply_leveling(
            level=1,
            xp_total=1000,
            level_xp_anchor=0,
        )
        self.assertEqual(level_after, 2)
        self.assertEqual(xp_total, 1000)
        self.assertEqual(anchor_after, 1000)
        self.assertTrue(leveled_up)

    def test_multi_level_jump(self) -> None:
        level_after, xp_total, anchor_after, leveled_up = leveling.apply_leveling(
            level=1,
            xp_total=7000,
            level_xp_anchor=0,
        )
        self.assertEqual(level_after, 4)
        self.assertEqual(xp_total, 7000)
        self.assertEqual(anchor_after, 7000)
        self.assertTrue(leveled_up)

    def test_anchor_guard(self) -> None:
        # Anchor can become invalid due to manual edits; guard should clamp it to xp_total.
        level_after, xp_total, anchor_after, leveled_up = leveling.apply_leveling(
            level=2,
            xp_total=50,
            level_xp_anchor=100,
        )
        self.assertEqual(level_after, 2)
        self.assertEqual(xp_total, 50)
        self.assertEqual(anchor_after, 50)
        self.assertFalse(leveled_up)

    def test_level5_guard(self) -> None:
        level_after, xp_total, anchor_after, leveled_up = leveling.apply_leveling(
            level=5,
            xp_total=999999,
            level_xp_anchor=14000,
        )
        self.assertEqual(level_after, 5)
        self.assertEqual(xp_total, 999999)
        self.assertEqual(anchor_after, 14000)
        self.assertFalse(leveled_up)


if __name__ == "__main__":
    unittest.main()

