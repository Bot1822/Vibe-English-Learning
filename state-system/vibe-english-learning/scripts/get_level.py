#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path

import db


def _parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Get persisted level for vibe-english-learning.")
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
            out = {"initialized": False, "profile_id": args.profile, "level": None}
        else:
            out = {"initialized": True, "profile_id": profile.profile_id, "level": profile.level}
        print(json.dumps(out, ensure_ascii=True))
    finally:
        conn.close()


if __name__ == "__main__":
    main()

