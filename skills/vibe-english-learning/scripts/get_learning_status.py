#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path

import db
import leveling


def _parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Get learning status summary for vibe-english-learning.")
    p.add_argument("--db", type=str, default=str(db.DEFAULT_DB_PATH), help="SQLite DB path")
    p.add_argument("--profile", type=str, default="default", help="Profile id (default: default)")
    return p.parse_args()


def _count_known_words(conn, profile_id: str) -> int:
    cur = conn.cursor()
    row = cur.execute(
        "SELECT COUNT(*) AS c FROM known_words WHERE profile_id = ?",
        (profile_id,),
    ).fetchone()
    return int(row["c"] if row is not None else 0)


def _event_totals(conn, profile_id: str) -> dict:
    cur = conn.cursor()
    row = cur.execute(
        """
        SELECT
          COUNT(*) AS event_count,
          COALESCE(SUM(english_words), 0) AS english_words_total,
          COALESCE(SUM(new_words), 0) AS new_words_total,
          COALESCE(SUM(xp_gained), 0) AS points_gained_total,
          COALESCE(MAX(ts), 0) AS last_event_ts
        FROM events
        WHERE profile_id = ?
        """,
        (profile_id,),
    ).fetchone()
    if row is None:
        return {
            "event_count": 0,
            "english_words_total": 0,
            "new_words_total": 0,
            "points_gained_total": 0,
            "last_event_ts": None,
        }
    last_ts = int(row["last_event_ts"])
    return {
        "event_count": int(row["event_count"]),
        "english_words_total": int(row["english_words_total"]),
        "new_words_total": int(row["new_words_total"]),
        "points_gained_total": int(row["points_gained_total"]),
        "last_event_ts": (None if last_ts <= 0 else last_ts),
    }


def main() -> None:
    args = _parse_args()
    db_path = Path(args.db).expanduser()
    conn = db.connect(db_path)
    try:
        db.ensure_schema(conn)
        profile = db.get_profile(conn, args.profile)
        if profile is None:
            out = {"initialized": False, "profile_id": args.profile}
            print(json.dumps(out, ensure_ascii=True))
            return

        next_level, next_level_points, points_to_next_level = leveling.next_level_info(
            level=profile.level,
            xp_total=profile.xp_total,
            level_xp_anchor=profile.level_xp_anchor,
        )

        out = {
            "initialized": True,
            "profile_id": profile.profile_id,
            "level": profile.level,
            "points_total": profile.xp_total,
            "points_since_level_start": max(0, profile.xp_total - profile.level_xp_anchor),
            "next_level": next_level,
            "next_level_points": next_level_points,
            "points_to_next_level": points_to_next_level,
            "known_words_count": _count_known_words(conn, profile.profile_id),
        }
        out.update(_event_totals(conn, profile.profile_id))
        print(json.dumps(out, ensure_ascii=True))
    finally:
        conn.close()


if __name__ == "__main__":
    main()

