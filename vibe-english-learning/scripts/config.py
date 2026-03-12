from __future__ import annotations

# XP tuning (spec v1 defaults)
BASE_CAP = 120
NEW_WORD_WEIGHT = 2
BONUS_CAP = 60

MAX_LEVEL = 5

# Canonical start XP per level (spec v1)
LEVEL_START_XP: dict[int, int] = {
    1: 0,
    2: 1000,
    3: 3000,
    4: 7000,
    5: 14000,
}

# Per-level XP required to reach next level (threshold deltas)
XP_REQUIRED_FOR_NEXT_LEVEL: dict[int, int] = {
    1: LEVEL_START_XP[2] - LEVEL_START_XP[1],
    2: LEVEL_START_XP[3] - LEVEL_START_XP[2],
    3: LEVEL_START_XP[4] - LEVEL_START_XP[3],
    4: LEVEL_START_XP[5] - LEVEL_START_XP[4],
}

# Stopwords list (spec v1, exact)
STOPWORDS: set[str] = {
    "a",
    "an",
    "the",
    "and",
    "or",
    "but",
    "so",
    "if",
    "then",
    "than",
    "that",
    "this",
    "these",
    "those",
    "to",
    "of",
    "in",
    "on",
    "at",
    "for",
    "from",
    "by",
    "with",
    "without",
    "as",
    "is",
    "are",
    "was",
    "were",
    "be",
    "been",
    "being",
    "do",
    "does",
    "did",
    "doing",
    "have",
    "has",
    "had",
    "having",
    "will",
    "would",
    "can",
    "could",
    "should",
    "may",
    "might",
    "must",
    "not",
    "no",
    "yes",
    "i",
    "you",
    "he",
    "she",
    "it",
    "we",
    "they",
    "me",
    "him",
    "her",
    "us",
    "them",
    "my",
    "your",
    "his",
    "our",
    "their",
}

