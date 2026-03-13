#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import bootstrap_core

bootstrap_core.add_skill_core_to_sys_path()

import db
import leveling


def _parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Initialize user profile for vibe-english-learning.")
    p.add_argument("--db", type=str, default=str(db.DEFAULT_DB_PATH), help="SQLite DB path")
    p.add_argument("--profile", type=str, default="default", help="Profile id (default: default)")
    p.add_argument("--level", type=int, required=True, help="Initial level (1..5)")
    p.add_argument(
        "--progress-mode",
        dest="progress_mode",
        type=str,
        default="levelup",
        choices=["off", "levelup", "always"],
        help="Progress display mode",
    )
    p.add_argument(
        "--level-change-policy",
        dest="level_change_policy",
        type=str,
        default="ask",
        choices=["ask", "keep_xp", "reset_xp"],
        help="Manual level change policy default",
    )
    p.add_argument("--ts", type=int, default=None, help="Override unix timestamp seconds")
    return p.parse_args()


def main() -> None:
    args = _parse_args()
    ts = int(args.ts if args.ts is not None else time.time())

    db_path = Path(args.db).expanduser()
    conn = db.connect(db_path)
    try:
        db.ensure_schema(conn)

        existing = db.get_profile(conn, args.profile)
        if existing is not None:
            created = False
            profile = existing
        else:
            xp_total = leveling.start_xp_for_level(args.level)
            level_xp_anchor = xp_total
            created = db.create_profile_if_missing(
                conn,
                profile_id=args.profile,
                level=args.level,
                xp_total=xp_total,
                level_xp_anchor=level_xp_anchor,
                progress_mode=args.progress_mode,
                level_change_policy=args.level_change_policy,
                ts=ts,
            )
            profile = db.get_profile(conn, args.profile)
            assert profile is not None

        out = {
            "created": bool(created),
            "profile": {
                "profile_id": profile.profile_id,
                "level": profile.level,
                "xp_total": profile.xp_total,
                "level_xp_anchor": profile.level_xp_anchor,
                "progress_mode": profile.progress_mode,
                "level_change_policy": profile.level_change_policy,
            },
        }
        print(json.dumps(out, ensure_ascii=True))
    finally:
        conn.close()


if __name__ == "__main__":
    main()
