from __future__ import annotations

from dataclasses import dataclass

import config


def start_xp_for_level(level: int) -> int:
    return config.LEVEL_START_XP[level]


def xp_required_for_next_level(level: int) -> int:
    return config.XP_REQUIRED_FOR_NEXT_LEVEL[level]


def next_level_info(
    *,
    level: int,
    xp_total: int,
    level_xp_anchor: int,
) -> tuple[int | None, int | None, int | None]:
    """
    Return (next_level, next_level_xp, xp_to_next_level).

    For level 5, return (None, None, None).
    """

    if level >= config.MAX_LEVEL:
        return (None, None, None)

    required = xp_required_for_next_level(level)
    next_level_xp = level_xp_anchor + required
    xp_to_next = max(0, next_level_xp - xp_total)
    return (level + 1, next_level_xp, xp_to_next)


def apply_leveling(
    *,
    level: int,
    xp_total: int,
    level_xp_anchor: int,
) -> tuple[int, int, int, bool]:
    """
    Apply the anchor-based leveling loop (spec v1).

    Returns: (level_after, xp_total, level_xp_anchor_after, leveled_up)
    """

    if level_xp_anchor > xp_total:
        level_xp_anchor = xp_total

    leveled_up = False
    while level < config.MAX_LEVEL:
        required = xp_required_for_next_level(level)
        next_level_xp = level_xp_anchor + required
        if xp_total < next_level_xp:
            break
        level_xp_anchor += required
        level += 1
        leveled_up = True

    return (level, xp_total, level_xp_anchor, leveled_up)


@dataclass(frozen=True)
class LevelingResult:
    level_before: int
    level_after: int
    xp_total: int
    level_xp_anchor: int
    leveled_up: bool
    next_level: int | None
    next_level_xp: int | None
    xp_to_next_level: int | None

