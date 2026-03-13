#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import bootstrap_core

bootstrap_core.add_skill_core_to_sys_path()

import db


def _parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Update profile settings for vibe-english-learning.")
    p.add_argument("--db", type=str, default=str(db.DEFAULT_DB_PATH), help="SQLite DB path")
    p.add_argument("--profile", type=str, default="default", help="Profile id (default: default)")
    p.add_argument(
        "--progress-mode",
        dest="progress_mode",
        type=str,
        default=None,
        choices=["off", "levelup", "always"],
        help="Progress display mode",
    )
    p.add_argument(
        "--level-change-policy",
        dest="level_change_policy",
        type=str,
        default=None,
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
        profile = db.get_profile(conn, args.profile)
        if profile is None:
            print(f"[ERROR] Profile not found: {args.profile}. Run init_profile.py first.", file=sys.stderr)
            sys.exit(2)

        updated = db.update_profile_settings(
            conn,
            profile_id=args.profile,
            progress_mode=args.progress_mode,
            level_change_policy=args.level_change_policy,
            ts=ts,
        )
        profile_after = db.get_profile(conn, args.profile)
        assert profile_after is not None

        out = {
            "updated": bool(updated),
            "profile": {
                "profile_id": profile_after.profile_id,
                "level": profile_after.level,
                "xp_total": profile_after.xp_total,
                "level_xp_anchor": profile_after.level_xp_anchor,
                "progress_mode": profile_after.progress_mode,
                "level_change_policy": profile_after.level_change_policy,
            },
        }
        print(json.dumps(out, ensure_ascii=True))
    finally:
        conn.close()


if __name__ == "__main__":
    main()
