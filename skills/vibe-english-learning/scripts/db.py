from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from pathlib import Path


DEFAULT_DB_PATH = Path.home() / ".codex" / "sqlite" / "vibe-english-learning.sqlite"


def ensure_parent_dir(db_path: Path) -> None:
    db_path.parent.mkdir(parents=True, exist_ok=True)


def connect(db_path: Path) -> sqlite3.Connection:
    ensure_parent_dir(db_path)
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    return conn


def ensure_schema(conn: sqlite3.Connection) -> None:
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS profiles (
          profile_id TEXT PRIMARY KEY,
          level INTEGER NOT NULL,
          xp_total INTEGER NOT NULL,
          level_xp_anchor INTEGER NOT NULL,
          progress_mode TEXT NOT NULL,
          level_change_policy TEXT NOT NULL,
          created_at INTEGER NOT NULL,
          updated_at INTEGER NOT NULL
        )
        """
    )
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS known_words (
          profile_id TEXT NOT NULL,
          word TEXT NOT NULL,
          seen_count INTEGER NOT NULL,
          last_seen_ts INTEGER NOT NULL,
          PRIMARY KEY (profile_id, word)
        )
        """
    )
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS events (
          id INTEGER PRIMARY KEY,
          profile_id TEXT NOT NULL,
          ts INTEGER NOT NULL,
          english_words INTEGER NOT NULL,
          new_words INTEGER NOT NULL,
          xp_gained INTEGER NOT NULL,
          level_before INTEGER NOT NULL,
          level_after INTEGER NOT NULL
        )
        """
    )
    conn.commit()


@dataclass(frozen=True)
class Profile:
    profile_id: str
    level: int
    xp_total: int
    level_xp_anchor: int
    progress_mode: str
    level_change_policy: str


def get_profile(conn: sqlite3.Connection, profile_id: str) -> Profile | None:
    cur = conn.cursor()
    row = cur.execute(
        """
        SELECT profile_id, level, xp_total, level_xp_anchor, progress_mode, level_change_policy
        FROM profiles
        WHERE profile_id = ?
        """,
        (profile_id,),
    ).fetchone()
    if row is None:
        return None
    return Profile(
        profile_id=row["profile_id"],
        level=int(row["level"]),
        xp_total=int(row["xp_total"]),
        level_xp_anchor=int(row["level_xp_anchor"]),
        progress_mode=row["progress_mode"],
        level_change_policy=row["level_change_policy"],
    )


def create_profile_if_missing(
    conn: sqlite3.Connection,
    *,
    profile_id: str,
    level: int,
    xp_total: int,
    level_xp_anchor: int,
    progress_mode: str,
    level_change_policy: str,
    ts: int,
) -> bool:
    cur = conn.cursor()
    row = cur.execute(
        "SELECT 1 FROM profiles WHERE profile_id = ?",
        (profile_id,),
    ).fetchone()
    if row is not None:
        return False

    cur.execute(
        """
        INSERT INTO profiles (
          profile_id, level, xp_total, level_xp_anchor, progress_mode, level_change_policy, created_at, updated_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            profile_id,
            level,
            xp_total,
            level_xp_anchor,
            progress_mode,
            level_change_policy,
            ts,
            ts,
        ),
    )
    conn.commit()
    return True


def update_profile_progress(
    conn: sqlite3.Connection,
    *,
    profile_id: str,
    level: int,
    xp_total: int,
    level_xp_anchor: int,
    ts: int,
) -> None:
    cur = conn.cursor()
    cur.execute(
        """
        UPDATE profiles
        SET level = ?, xp_total = ?, level_xp_anchor = ?, updated_at = ?
        WHERE profile_id = ?
        """,
        (level, xp_total, level_xp_anchor, ts, profile_id),
    )
    conn.commit()


def update_profile_settings(
    conn: sqlite3.Connection,
    *,
    profile_id: str,
    progress_mode: str | None,
    level_change_policy: str | None,
    ts: int,
) -> bool:
    updates: list[tuple[str, object]] = []
    if progress_mode is not None:
        updates.append(("progress_mode", progress_mode))
    if level_change_policy is not None:
        updates.append(("level_change_policy", level_change_policy))
    if not updates:
        return False

    set_clause = ", ".join([f"{k} = ?" for k, _ in updates] + ["updated_at = ?"])
    params = [v for _, v in updates] + [ts, profile_id]

    cur = conn.cursor()
    cur.execute(f"UPDATE profiles SET {set_clause} WHERE profile_id = ?", params)
    conn.commit()
    return cur.rowcount > 0


def get_known_words_set(conn: sqlite3.Connection, profile_id: str) -> set[str]:
    cur = conn.cursor()
    rows = cur.execute(
        "SELECT word FROM known_words WHERE profile_id = ?",
        (profile_id,),
    ).fetchall()
    return {r["word"] for r in rows}


def upsert_known_words(
    conn: sqlite3.Connection,
    *,
    profile_id: str,
    words: set[str],
    ts: int,
) -> None:
    cur = conn.cursor()
    for w in words:
        cur.execute(
            """
            INSERT INTO known_words (profile_id, word, seen_count, last_seen_ts)
            VALUES (?, ?, 1, ?)
            ON CONFLICT(profile_id, word) DO UPDATE SET
              seen_count = seen_count + 1,
              last_seen_ts = excluded.last_seen_ts
            """,
            (profile_id, w, ts),
        )
    conn.commit()


def insert_event(
    conn: sqlite3.Connection,
    *,
    profile_id: str,
    ts: int,
    english_words: int,
    new_words: int,
    xp_gained: int,
    level_before: int,
    level_after: int,
) -> None:
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO events (
          profile_id, ts, english_words, new_words, xp_gained, level_before, level_after
        ) VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            profile_id,
            ts,
            english_words,
            new_words,
            xp_gained,
            level_before,
            level_after,
        ),
    )
    conn.commit()
