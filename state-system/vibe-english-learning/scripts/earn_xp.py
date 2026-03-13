#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from pathlib import Path

import bootstrap_core

bootstrap_core.add_skill_core_to_sys_path()

import config
import db
import leveling
import text_cleaning


_ACRONYM_RE = re.compile(r"^[A-Z]{2,6}$")


def _parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Earn XP for an assistant response and auto-level up if needed.")
    p.add_argument("--db", type=str, default=str(db.DEFAULT_DB_PATH), help="SQLite DB path")
    p.add_argument("--profile", type=str, default="default", help="Profile id (default: default)")
    p.add_argument("--ts", type=int, default=None, help="Override unix timestamp seconds")
    return p.parse_args()


def _eligible_words(tokens: list[str]) -> set[str]:
    out: set[str] = set()
    for t in tokens:
        if _ACRONYM_RE.fullmatch(t):
            continue
        w = t.lower()
        if len(w) < 3:
            continue
        if w in config.STOPWORDS:
            continue
        out.add(w)
    return out


def main() -> None:
    args = _parse_args()
    ts = int(args.ts if args.ts is not None else time.time())

    raw = sys.stdin.read()
    cleaned = text_cleaning.strip_fenced_code_blocks(raw)
    cleaned = text_cleaning.strip_inline_code(cleaned)
    cleaned = text_cleaning.strip_urls(cleaned)

    tokens = text_cleaning.extract_english_tokens(cleaned)
    english_words = len(tokens)
    unique_english_words = len({t.lower() for t in tokens})

    eligible = _eligible_words(tokens)

    db_path = Path(args.db).expanduser()
    conn = db.connect(db_path)
    try:
        db.ensure_schema(conn)
        profile = db.get_profile(conn, args.profile)
        if profile is None:
            print(f"[ERROR] Profile not found: {args.profile}. Run init_profile.py first.", file=sys.stderr)
            sys.exit(2)

        known = db.get_known_words_set(conn, profile.profile_id)
        new_word_set = eligible - known
        new_words = len(new_word_set)

        # Update known words (per-response set semantics)
        db.upsert_known_words(conn, profile_id=profile.profile_id, words=eligible, ts=ts)

        base = min(english_words, config.BASE_CAP)
        bonus = min(new_words * config.NEW_WORD_WEIGHT, config.BONUS_CAP)
        xp_gained = int(base + bonus)

        level_before = profile.level
        xp_total = profile.xp_total + xp_gained
        level_after, _, anchor_after, leveled_up = leveling.apply_leveling(
            level=level_before,
            xp_total=xp_total,
            level_xp_anchor=profile.level_xp_anchor,
        )

        db.update_profile_progress(
            conn,
            profile_id=profile.profile_id,
            level=level_after,
            xp_total=xp_total,
            level_xp_anchor=anchor_after,
            ts=ts,
        )
        db.insert_event(
            conn,
            profile_id=profile.profile_id,
            ts=ts,
            english_words=english_words,
            new_words=new_words,
            xp_gained=xp_gained,
            level_before=level_before,
            level_after=level_after,
        )

        next_level, next_level_xp, xp_to_next_level = leveling.next_level_info(
            level=level_after,
            xp_total=xp_total,
            level_xp_anchor=anchor_after,
        )

        out = {
            "profile_id": profile.profile_id,
            "db_path": str(db_path),
            "english_words": english_words,
            "unique_english_words": unique_english_words,
            "new_words": new_words,
            "xp_gained": xp_gained,
            "xp_total": xp_total,
            "level_xp_anchor": anchor_after,
            "level_before": level_before,
            "level_after": level_after,
            "leveled_up": bool(leveled_up),
            "next_level": next_level,
            "next_level_xp": next_level_xp,
            "xp_to_next_level": xp_to_next_level,
        }
        print(json.dumps(out, ensure_ascii=True))
    finally:
        conn.close()


if __name__ == "__main__":
    main()
