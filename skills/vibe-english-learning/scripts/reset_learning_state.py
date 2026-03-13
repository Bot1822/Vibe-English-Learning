#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import db


def _parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="Reset learning state for vibe-english-learning (clears profile, known words, and events)."
    )
    p.add_argument("--db", type=str, default=str(db.DEFAULT_DB_PATH), help="SQLite DB path")
    p.add_argument("--profile", type=str, default="default", help="Profile id (default: default)")
    p.add_argument("--ts", type=int, default=None, help="Override unix timestamp seconds (audit only)")
    return p.parse_args()


def _count(conn, sql: str, params: tuple[object, ...]) -> int:
    cur = conn.cursor()
    row = cur.execute(sql, params).fetchone()
    if row is None:
        return 0
    # sqlite Row supports numeric indexing.
    return int(row[0])


def main() -> None:
    args = _parse_args()
    _ = int(args.ts if args.ts is not None else time.time())

    db_path = Path(args.db).expanduser()
    conn = db.connect(db_path)
    try:
        db.ensure_schema(conn)

        # Count first for deterministic reporting.
        known_words_before = _count(
            conn,
            "SELECT COUNT(*) FROM known_words WHERE profile_id = ?",
            (args.profile,),
        )
        events_before = _count(
            conn,
            "SELECT COUNT(*) FROM events WHERE profile_id = ?",
            (args.profile,),
        )
        profile_before = _count(
            conn,
            "SELECT COUNT(*) FROM profiles WHERE profile_id = ?",
            (args.profile,),
        )

        cur = conn.cursor()
        cur.execute("DELETE FROM known_words WHERE profile_id = ?", (args.profile,))
        cur.execute("DELETE FROM events WHERE profile_id = ?", (args.profile,))
        cur.execute("DELETE FROM profiles WHERE profile_id = ?", (args.profile,))
        conn.commit()

        out = {
            "reset": True,
            "profile_id": args.profile,
            "was_initialized": bool(profile_before),
            "deleted_known_words": known_words_before,
            "deleted_events": events_before,
        }
        print(json.dumps(out, ensure_ascii=True))
    finally:
        conn.close()


if __name__ == "__main__":
    main()

