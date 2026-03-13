#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import db
import leveling


def _parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Create/update user profile for vibe-english-learning.")
    p.add_argument("--db", type=str, default=str(db.DEFAULT_DB_PATH), help="SQLite DB path")
    p.add_argument("--profile", type=str, default="default", help="Profile id (default: default)")
    p.add_argument("--level", type=int, required=True, choices=[1, 2, 3, 4, 5], help="Target level (1..5)")
    p.add_argument(
        "--ts",
        type=int,
        default=None,
        help="Override unix timestamp seconds (useful for deterministic tests)",
    )
    return p.parse_args()


def main() -> None:
    args = _parse_args()
    ts = int(args.ts if args.ts is not None else time.time())

    db_path = Path(args.db).expanduser()
    conn = db.connect(db_path)
    try:
        db.ensure_schema(conn)

        existing = db.get_profile(conn, args.profile)
        created = False
        changed = False

        if existing is None:
            # Initialize to the start of the selected level.
            xp_total = leveling.start_xp_for_level(args.level)
            level_xp_anchor = xp_total
            created = db.create_profile_if_missing(
                conn,
                profile_id=args.profile,
                level=args.level,
                xp_total=xp_total,
                level_xp_anchor=level_xp_anchor,
                progress_mode="levelup",
                level_change_policy="ask",
                ts=ts,
            )
            changed = True
        else:
            if existing.level != args.level:
                changed = True
                # Keep accumulated progress points, but restart the "next level" counter from now.
                db.update_profile_progress(
                    conn,
                    profile_id=args.profile,
                    level=args.level,
                    xp_total=existing.xp_total,
                    level_xp_anchor=existing.xp_total,
                    ts=ts,
                )

        profile_after = db.get_profile(conn, args.profile)
        assert profile_after is not None

        out = {
            "created": bool(created),
            "changed": bool(changed),
            "profile": {
                "profile_id": profile_after.profile_id,
                "level": profile_after.level,
            },
        }
        print(json.dumps(out, ensure_ascii=True))
    finally:
        conn.close()


if __name__ == "__main__":
    main()

