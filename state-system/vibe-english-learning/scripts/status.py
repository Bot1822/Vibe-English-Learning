#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import bootstrap_core

bootstrap_core.add_skill_core_to_sys_path()

import db
import leveling


def _parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Show current profile status for vibe-english-learning.")
    p.add_argument("--db", type=str, default=str(db.DEFAULT_DB_PATH), help="SQLite DB path")
    p.add_argument("--profile", type=str, default="default", help="Profile id (default: default)")
    return p.parse_args()


def main() -> None:
    args = _parse_args()
    db_path = Path(args.db).expanduser()
    conn = db.connect(db_path)
    try:
        db.ensure_schema(conn)
        profile = db.get_profile(conn, args.profile)
        if profile is None:
            print(f"[ERROR] Profile not found: {args.profile}. Run init_profile.py first.", file=sys.stderr)
            sys.exit(2)

        next_level, next_level_xp, xp_to_next_level = leveling.next_level_info(
            level=profile.level,
            xp_total=profile.xp_total,
            level_xp_anchor=profile.level_xp_anchor,
        )

        out = {
            "profile_id": profile.profile_id,
            "level": profile.level,
            "xp_total": profile.xp_total,
            "level_xp_anchor": profile.level_xp_anchor,
            "next_level": next_level,
            "next_level_xp": next_level_xp,
            "xp_to_next_level": xp_to_next_level,
            "progress_mode": profile.progress_mode,
            "level_change_policy": profile.level_change_policy,
        }
        print(json.dumps(out, ensure_ascii=True))
    finally:
        conn.close()


if __name__ == "__main__":
    main()
