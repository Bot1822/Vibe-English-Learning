# XP and Auto-Leveling (v1)

This document describes how XP is computed and how auto-leveling works.

## Overview

Per assistant response, XP is earned from:

- `english_words` (total English tokens in the response, after stripping code/URLs)
- `new_words` bonus (distinct eligible words that have never been seen before for this profile)

XP is persisted in a local SQLite DB at:

- `$HOME/.codex/sqlite/vibe-english-learning.sqlite`

## What Text Is Counted

Before counting tokens, the script strips:

- fenced code blocks (``` and ~~~ fences), using a line-based state machine
- inline code spans: `` `[^`]*` ``
- URLs:
  - `https?://[^\\s)]+`
  - `www\\.[^\\s)]+`

To keep counting reliable, any commands, logs, paths, or machine output should be wrapped as code so the stripping rules remove them.

## Token Extraction

English tokens are extracted with:

- `[A-Za-z]+(?:'[A-Za-z]+)?`

Examples:

- `"Don't panic, API works."` -> `["Don't", "panic", "API", "works"]`

## Eligible Words for New-Word Bonus

A token is eligible for the new-word bonus if:

- It is NOT a stopword (see `scripts/config.py` `STOPWORDS`)
- Its length is >= 3 (after lowercasing)
- It is NOT an acronym token matching `^[A-Z]{2,6}$` in its original form (e.g., API/SQL/HTTP)

Eligible words are stored in `known_words` (lowercased). `seen_count` increments once per response (set semantics).

## XP Formula (v1 defaults)

Constants live in `scripts/config.py`:

- `BASE_CAP = 120`
- `NEW_WORD_WEIGHT = 2`
- `BONUS_CAP = 60`

Per response:

- `base = min(english_words, BASE_CAP)`
- `bonus = min(new_words * NEW_WORD_WEIGHT, BONUS_CAP)`
- `xp_gained = base + bonus`

## Auto-Leveling (Anchor-Based)

State:

- `xp_total`: total accumulated XP
- `level_xp_anchor`: the `xp_total` when the current level's progress started

Canonical "start XP" per level:

- L1: 0
- L2: 1000
- L3: 3000
- L4: 7000
- L5: 14000

Per-level XP required (deltas):

- L1 -> L2: 1000
- L2 -> L3: 2000
- L3 -> L4: 4000
- L4 -> L5: 7000

Next level target:

- `next_level_xp = level_xp_anchor + required_delta(level)`

After adding `xp_gained`, auto-leveling loops while:

- `level < 5` and `xp_total >= next_level_xp`

On each level-up:

- `level_xp_anchor += required_delta(level_before)`
- `level += 1`

## Manual Level Changes

`set_level --policy keep_xp`:

- Keep `xp_total` unchanged
- Set `level_xp_anchor = xp_total` so progress to the next level starts "from now"

`set_level --policy reset_xp`:

- Set `xp_total = start_xp_for_level(level)`
- Set `level_xp_anchor = xp_total`

