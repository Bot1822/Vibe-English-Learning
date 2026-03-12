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

## Persistence (SQLite)

### Database Location

Use a local SQLite file under the user's Codex directory:

- `/Users/martini/.codex/sqlite/vibe-english-learning.sqlite`

Do NOT store the DB in the git repo.

### Profile Model

User-level single profile:

- `profile_id = "default"`

### Schema (v1)

Tables:

1. `profiles`
   - `profile_id TEXT PRIMARY KEY`
   - `level INTEGER NOT NULL` (1..5)
   - `xp INTEGER NOT NULL`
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

- Remove fenced code blocks
- Remove inline code
- Remove URLs
- (Optional) Remove the progress line if present (e.g., line starting with "进度：")

### English Word Extraction (v1)

Extract words using a regex like:

- `[A-Za-z]+(?:'[A-Za-z]+)?`

Normalize by lowercasing for storage/comparison.

### "New Word" Definition (v1)

To compute `new_words`:

- Count distinct extracted words that are not already present in `known_words` for this profile.
- Exclude common English stopwords from new-word bonus (e.g., "the", "a", "to", "of", "and", etc.).
- Exclude short tokens (e.g., length < 3) from new-word bonus.
- Exclude acronyms/abbreviations from new-word bonus (heuristic: original token is all-uppercase and short, such as "API", "SQL").

Note: These exclusions apply to the **new-word bonus**, not necessarily to `english_words` total.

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

Total XP thresholds:

- L1 -> L2: 1000
- L2 -> L3: 3000
- L3 -> L4: 7000
- L4 -> L5: 14000

### Level-up Behavior

- XP is added after generating the response content.
- If XP crosses a threshold, the profile `level` is updated immediately.
- The new level's output rubric becomes effective from the NEXT assistant response (not mid-response).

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
```

### Scripts Responsibilities

- `scripts/db.py`: schema creation + SQLite helpers
- `scripts/init_profile.py`: create default profile with initial level + defaults
- `scripts/earn_xp.py`: read stdin text, compute english_words/new_words/xp_gained, update DB, emit JSON summary
- `scripts/status.py`: print current level/xp/progress to next level
- `scripts/set_level.py`: set level with `keep_xp/reset_xp/ask` behavior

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

