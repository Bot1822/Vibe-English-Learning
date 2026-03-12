# Vibe English Learning Skill Design

**Date:** 2026-03-12

## Summary

Build a Codex skill that helps users learn English while they use the agent by producing mixed Chinese + English responses. The English ratio, grammar complexity, and vocabulary difficulty are controlled by a user-level `Level` (1-5), mapped to CEFR (A1-C1). The skill persists user progress in a local SQLite database, awards XP per assistant response based on English word count plus a "new unique words" bonus, and automatically levels up when thresholds are reached.

This skill is designed to be developed in a local folder and symlinked into `~/.codex/skills/` for testing.

## Goals

- Provide mixed Chinese + English assistant responses to support "learn while doing".
- Control English ratio + difficulty by user level (L1-L5, mapped to CEFR A1-C1).
- Preserve code/commands/logs/paths/config snippets exactly (never bilingual-mix inside them).
- Persist user settings + progress (level, XP, known words) at the user level (not project-level).
- On first use, ask user to pick an initial level and create a profile.
- Award XP automatically per assistant response using:
  - English word count (base)
  - New unique words bonus (new words based on a persisted known-words set)
  - Caps to prevent "spam for XP"
- Automatically level up when XP crosses thresholds (upgrade becomes effective from the next assistant response).
- Provide configurable progress display mode (default: show only on level-up).

## Non-goals (v1)

- No external services.
- No full spaced repetition system (SRS) or dedicated "word review" workflow.
- No heavyweight vocabulary difficulty models or third-party NLP dependencies.
- No per-project profiles (progress is user-level).

## User Experience

### Activation

User explicitly activates the skill from the skill list. Once active, the agent follows this workflow for each response.

### Unobtrusive UX (No Meta Narration)

The skill should feel "invisible" during normal work:

- Show a single short "enabled" banner only once at the start of the conversation (example: `（已启用英语学习模式）`).
- Do not narrate the workflow (no "I will answer in L4 style…", "I will record XP…", "I will run scripts…").
- Do not mention DB/scripts/settlement unless the user asks; only show the configured single-line progress footer.

### Output Scope (What Gets Mixed)

Only natural-language explanatory text gets mixed Chinese + English. The following MUST be preserved exactly as-is and MUST NOT be translated or modified:

- Fenced code blocks (```...```)
- Inline code (`...`)
- Commands and CLI output
- File paths
- Logs
- JSON/YAML/TOML/config snippets
- Regular expressions

### Preserve Existing English Terms (Important)

Even at low levels, the agent MUST NOT forcibly translate or replace:

- English words that already appear in the user's question/context (e.g., "API", "SQLite", "Docker")
- English acronyms/abbreviations or professional/technical expressions

Instead:

- Keep those terms in English as originally written.
- Optionally add a short Chinese explanation if needed for comprehension at low levels.

This rule overrides "keep English ratio low": the goal is beginner-friendly explanations, not removing the English that naturally exists in technical conversations.

### Levels (L1-L5) and CEFR Mapping

Mapping:

- L1 = A1
- L2 = A2
- L3 = B1
- L4 = B2
- L5 = C1

Each level controls:

- **English ratio**: higher level = more English
- **Grammar complexity**: higher level allows longer sentences and more complex structures
- **Vocabulary difficulty**: higher level allows lower-frequency/abstract words
- **Bilingual support**: lower level provides more Chinese alignment; higher level only explains new/hard items

Default rubric (v1; stored as reference for the skill):

- **L1 (A1)**: 5-10% English. Primarily replace a few keywords/phrases. Keep Chinese sentence skeleton. Provide Chinese gloss for all English insertions.
- **L2 (A2)**: 15-25% English. Allow very short English simple sentences. Provide Chinese alignment for each English sentence.
- **L3 (B1)**: 40-60% English. Mix by sentence/paragraph. Provide Chinese explanations mainly for new/hard words.
- **L4 (B2)**: 70-85% English. English-first explanation; Chinese for key summaries/clarifications. Allow passive voice + relative clauses with readability constraints.
- **L5 (C1)**: 90%+ English. Near full English; Chinese only for disambiguation or user request. Allow longer complex sentences while keeping a clear main clause.

### Progress Display Mode (User-configurable)

`progress_mode` (user-level setting):

- `off`: never show progress lines
- `levelup`: show progress only when level-up occurs (default for v1)
- `always`: always append a single-line progress summary at the end of the response

Progress line should be mainly Chinese + numbers to avoid affecting English word counting.

### Manual Level Changes (Policy + Default Prompting)

User can say "把等级设为 L3" (or "level 3"). This is used for temporary difficulty adjustment and/or correcting the auto-level.

`level_change_policy` (user-level setting):

- `ask` (default): if user doesn't specify, ask which policy to apply for this change
- `keep_xp`: change output level only, XP remains unchanged
- `reset_xp`: set XP to the starting XP for the chosen level (effectively moving progress to that level's baseline)

### User Commands (v1)

The skill should recognize (best-effort) these user intents and invoke scripts accordingly:

- Show status: "status" / "进度" / "显示学习状态"
  - Run `scripts/status.py` and render a short summary in the current mixed-language style (but keep the JSON hidden).
- Set level: "把等级设为 L3" / "level 3" / "set level 3"
  - If `level_change_policy=ask` and user didn't specify `keep_xp` vs `reset_xp`, ask one follow-up question and then run
    `scripts/set_level.py --policy ...`.
- Set progress mode: "进度显示 off|levelup|always" / "progress off|levelup|always"
  - Persist to profile via `scripts/set_config.py` (or `scripts/set_level.py` if combined for v1 simplicity).

## Persistence (SQLite)

### Database Location

Use a local SQLite file under the user's Codex directory:

- `$HOME/.codex/sqlite/vibe-english-learning.sqlite` (recommended)
  - Example on macOS: `/Users/<username>/.codex/sqlite/vibe-english-learning.sqlite`

The implementation MUST create the parent directory (`$HOME/.codex/sqlite/`) if missing.

Do NOT store the DB in the git repo.

### Profile Model

User-level single profile:

- `profile_id = "default"`

### Schema (v1)

Tables:

1. `profiles`
   - `profile_id TEXT PRIMARY KEY`
   - `level INTEGER NOT NULL` (1..5)
   - `xp_total INTEGER NOT NULL`
   - `level_xp_anchor INTEGER NOT NULL` (see "Level-up Behavior" for meaning)
   - `progress_mode TEXT NOT NULL` (`off|levelup|always`)
   - `level_change_policy TEXT NOT NULL` (`ask|keep_xp|reset_xp`)
   - `created_at INTEGER NOT NULL` (unix seconds)
   - `updated_at INTEGER NOT NULL` (unix seconds)

2. `known_words`
   - `profile_id TEXT NOT NULL`
   - `word TEXT NOT NULL` (lowercase)
   - `seen_count INTEGER NOT NULL`
   - `last_seen_ts INTEGER NOT NULL`
   - PRIMARY KEY (`profile_id`, `word`)

3. `events`
   - `id INTEGER PRIMARY KEY`
   - `profile_id TEXT NOT NULL`
   - `ts INTEGER NOT NULL`
   - `english_words INTEGER NOT NULL`
   - `new_words INTEGER NOT NULL`
   - `xp_gained INTEGER NOT NULL`
   - `level_before INTEGER NOT NULL`
   - `level_after INTEGER NOT NULL`

## XP, Level-up, and Anti-gaming Rules

### What Text Is Counted

XP is earned based on the assistant response text only.

Before counting:

- Remove fenced code blocks (support both ``` and ~~~ fences)
- Remove inline code (single backticks)
- Remove URLs (see "URL Removal" below)
- (Optional) Remove the progress line if present (e.g., line starting with "进度：")

Important: To keep counting reliable, the assistant MUST wrap commands, paths, logs, and machine output as code
(`...` or ```...```), so they are excluded by the "remove code" rules above.

### Code Fence Stripping (v1)

`earn_xp.py` MUST strip fenced code blocks using a simple line-based state machine (not a single regex), so multiple
code blocks are handled correctly.

Rules:

- Fence opener is a line that starts with optional whitespace, then either ``` or ~~~.
- Once a fence opener is seen, ignore all subsequent lines until a matching fence closer is seen (same marker type).
- Nested fences are not supported; treat content as opaque until the first matching closer.

### Inline Code Stripping (v1)

After fenced blocks are removed, strip inline code spans using this exact regex replacement (replace with empty string):

- `` `[^`]*` ``

### URL Removal (v1)

Before extracting English words, remove URLs using these exact regex replacements (replace with empty string):

- `https?://[^\\s)]+`
- `www\\.[^\\s)]+`

### English Word Extraction (v1)

Extract words using a regex like:

- `[A-Za-z]+(?:'[A-Za-z]+)?`

Normalize by lowercasing for storage/comparison.

### "New Word" Definition (v1)

To compute `new_words`:

- Count distinct extracted words that are not already present in `known_words` for this profile.
- Exclude common English stopwords from new-word bonus (exact list in v1 below).
- Exclude short tokens from new-word bonus (v1: token length < 3).
- Exclude acronyms/abbreviations from new-word bonus (v1: original token matches `^[A-Z]{2,6}$`, e.g. "API", "SQL", "HTTP").

Note: These exclusions apply to the **new-word bonus**, not necessarily to `english_words` total.

**Stopwords list (v1, exact):**
`a, an, the, and, or, but, so, if, then, than, that, this, these, those, to, of, in, on, at, for, from, by, with, without, as, is, are, was, were, be, been, being, do, does, did, doing, have, has, had, having, will, would, can, could, should, may, might, must, not, no, yes, i, you, he, she, it, we, they, me, him, her, us, them, my, your, his, our, their`

### `known_words` Storage and Update Semantics (v1)

`known_words` is used only for determining whether a word is "new" for bonus purposes. Therefore:

- Store only **eligible** words (words that are not stopwords, length >= 3, and not acronym tokens matching
  `^[A-Z]{2,6}$` in their original form).
- Normalize stored words to lowercase.

Update rule per assistant response:

- Compute `eligible_words_in_response` as a **set** (distinct words, not per occurrence).
- For each word in the set:
  - If missing in `known_words`: insert with `seen_count = 1` and `last_seen_ts = ts`.
  - If present: update with `seen_count = seen_count + 1` and `last_seen_ts = ts`.

`new_words` for XP bonus equals the count of eligible words that were missing before this response.

### XP Formula (v1, tunable constants)

Per response:

- `base = min(english_words, base_cap)`
- `bonus = min(new_words * new_word_weight, bonus_cap)`
- `xp_gained = base + bonus`

Default constants (initial; can be tuned):

- `base_cap = 120`
- `new_word_weight = 2`
- `bonus_cap = 60`

### Level Thresholds (v1)

Canonical total XP thresholds (the default track):

- L1 -> L2: 1000
- L2 -> L3: 3000
- L3 -> L4: 7000
- L4 -> L5: 14000

Starting XP for each level (used by `reset_xp` and first-time initialization if user starts above L1):

- L1 start: 0
- L2 start: 1000
- L3 start: 3000
- L4 start: 7000
- L5 start: 14000

### Level-up Behavior

To support manual level changes (especially lowering difficulty) without immediately "snapping back" due to already-high
`xp_total`, leveling uses a per-profile anchor.

State:

- `xp_total`: total accumulated XP (monotonic increasing unless user explicitly uses `reset_xp`)
- `level_xp_anchor`: the `xp_total` value at which the current level's progress started

The per-level XP requirements are the differences between canonical thresholds:

- L1 -> L2: 1000 XP
- L2 -> L3: 2000 XP
- L3 -> L4: 4000 XP
- L4 -> L5: 7000 XP

Computed values:

- `next_level_xp = level_xp_anchor + xp_required_for_next_level(level)`
- `xp_to_next_level = max(0, next_level_xp - xp_total)`

Auto-level-up algorithm (run after adding `xp_gained`):

- If `level_xp_anchor > xp_total`, set `level_xp_anchor = xp_total` (data consistency guard).
- While `level < 5` and `xp_total >= next_level_xp`:
  - `level_xp_anchor += xp_required_for_next_level(level)` (using the *current* level before increment)
  - `level += 1`

Output rule:

- If a level-up happens due to XP, the profile `level` is updated immediately in the DB.
- The new level's output rubric becomes effective from the NEXT assistant response (not mid-response).

Manual level changes:

- `set_level --policy keep_xp`:
  - Set `level` to the requested level.
  - Keep `xp_total` unchanged.
  - Set `level_xp_anchor = xp_total` so progress to the next level starts "from now" (prevents instant snap-back).
- `set_level --policy reset_xp`:
  - Set `level` to the requested level.
  - Set `xp_total = start_xp_for_level(level)` (table above).
  - Set `level_xp_anchor = xp_total`.

## Implementation Architecture (Skill Folder)

Skill name (folder): `vibe-english-learning` (lowercase, hyphen-case).

Suggested structure:

```
vibe-english-learning/
  SKILL.md
  agents/openai.yaml
  references/
    levels.md
    xp.md
  scripts/
    db.py
    init_profile.py
    earn_xp.py
    status.py
    set_level.py
    set_config.py
```

### Scripts Responsibilities

- `scripts/db.py`: schema creation + SQLite helpers
- `scripts/init_profile.py`: create default profile with initial level + defaults
- `scripts/earn_xp.py`: read stdin text, compute english_words/new_words/xp_gained, update DB, emit JSON summary
- `scripts/status.py`: print current level/xp/progress to next level
- `scripts/set_level.py`: set level with `keep_xp/reset_xp/ask` behavior
- `scripts/set_config.py`: update `progress_mode` and `level_change_policy` (and possibly other settings later)

### Script Integration Contract (Agent <-> Scripts)

All scripts are local, deterministic, and non-interactive (no prompting in the terminal). The *agent* handles user
conversation; scripts accept explicit CLI arguments and exit.

**Common flags (all scripts):**

- `--db <path>` (optional): DB path override. Default: `$HOME/.codex/sqlite/vibe-english-learning.sqlite`
- `--profile <profile_id>` (optional): Default: `default`

**Exit codes (all scripts):**

- `0`: success
- non-zero: failure (print human-readable error to stderr; stdout should be empty or non-JSON on failure)

**Output format (v1):**

- Scripts that are used by the agent workflow (`init_profile.py`, `earn_xp.py`, `status.py`, `set_level.py`,
  `set_config.py`) MUST output JSON on stdout on success.
- The JSON output is the integration boundary; do not rely on parsing human text.

### Agent-side Failure Policy (v1)

The skill MUST prioritize answering the user's question even if local persistence fails.

- If `init_profile.py` fails: the agent should explain (in Chinese) that progress tracking is unavailable until the local
  DB issue is fixed, and proceed without XP tracking.
- If `earn_xp.py` fails: the agent should still send the response content, but MUST NOT append a progress line. If the
  user's `progress_mode` is not `off`, the agent MAY append a single short Chinese note such as:
  - `进度：本次结算失败（本地脚本错误），已跳过。`

**`scripts/init_profile.py` contract (v1):**

- Required flags:
  - `--level 1..5`
- Optional flags:
  - `--progress-mode off|levelup|always` (default: `levelup`)
  - `--level-change-policy ask|keep_xp|reset_xp` (default: `ask`)
  - `--ts <unix_seconds>` (optional): override timestamps for deterministic testing
- Behavior:
  - Create DB + schema if missing.
  - Create profile if missing; if profile already exists, do not modify it (idempotent).
  - On creation, set `xp_total = start_xp_for_level(level)` and `level_xp_anchor = xp_total`.
- Output JSON MUST include:
  - `created` (bool)
  - `profile` object with `profile_id`, `level`, `xp_total`, `level_xp_anchor`, `progress_mode`, `level_change_policy`

**`scripts/earn_xp.py` I/O contract (v1):**

- Input: read the assistant response body from stdin (UTF-8). This is the text *before* any optional appended progress
  line.
- Output: print a single JSON object to stdout on success.
  - Optional flags:
    - `--ts <unix_seconds>` (optional): override timestamps for deterministic testing

Required JSON fields (v1):

- `profile_id` (string)
- `db_path` (string)
- `english_words` (int)
- `unique_english_words` (int)
- `new_words` (int)
- `xp_gained` (int)
- `xp_total` (int)
- `level_xp_anchor` (int)
- `level_before` (int, 1..5)
- `level_after` (int, 1..5)
- `leveled_up` (bool)
- `next_level` (int|null)
- `next_level_xp` (int|null)
- `xp_to_next_level` (int|null)

Example (not normative):

```json
{
  "profile_id": "default",
  "db_path": "/Users/<username>/.codex/sqlite/vibe-english-learning.sqlite",
  "english_words": 42,
  "unique_english_words": 29,
  "new_words": 6,
  "xp_gained": 54,
  "xp_total": 1088,
  "level_xp_anchor": 1000,
  "level_before": 1,
  "level_after": 2,
  "leveled_up": true,
  "next_level": 3,
  "next_level_xp": 3000,
  "xp_to_next_level": 1912
}
```

**`scripts/set_level.py` policy handling (v1):**

The script SHOULD be called with an explicit `--policy keep_xp|reset_xp`. If the user's configured
`level_change_policy=ask` and the user did not specify, the agent asks the user and then calls the script with the
chosen policy.

The script MUST apply the level/XP semantics described in "Level-up Behavior" (including updating
`level_xp_anchor` appropriately for `keep_xp` vs `reset_xp`).

**`scripts/set_config.py` contract (v1):**

- Optional flags:
  - `--progress-mode off|levelup|always`
  - `--level-change-policy ask|keep_xp|reset_xp`
- Behavior:
  - Update only fields provided (no-op if none provided).
  - Must update `updated_at` on any change.
- Output JSON MUST include:
  - `updated` (bool)
  - `profile` object with `profile_id`, `level`, `xp_total`, `level_xp_anchor`, `progress_mode`, `level_change_policy`

**`scripts/status.py` contract (v1):**

- Output JSON MUST include:
  - `profile_id` (string)
  - `level` (int)
  - `xp_total` (int)
  - `level_xp_anchor` (int)
  - `next_level` (int|null)
  - `next_level_xp` (int|null)
  - `xp_to_next_level` (int|null)
  - `progress_mode` (string)
  - `level_change_policy` (string)

### Skill Workflow (Per Assistant Response)

1. Check profile exists; if not, ask user for initial level and run `init_profile.py`.
2. Draft the response content following the current level rubric and output constraints.
3. Run `earn_xp.py` with the drafted response text (stdin) to update DB and get an XP summary.
4. If `progress_mode=always`, append one progress line.
5. If `progress_mode=levelup` and the summary indicates a level-up, append one progress line and a short level-up notice.
6. Send the final response.

## Testing and Validation (v1)

- Validate skill folder structure and SKILL frontmatter with:
  - `~/.codex/skills/.system/skill-creator/scripts/quick_validate.py <skill-folder>`
- Smoke-test scripts locally:
  - Init profile
  - Earn XP on sample texts with/without code blocks
  - Confirm new-word bonus and stopword exclusions
  - Confirm level-up happens at thresholds
- Manual conversational tests:
  - Mixed output at L1/L3/L5
  - Ensure code blocks remain untouched
  - Ensure existing technical English terms are preserved
