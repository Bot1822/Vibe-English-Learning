# Vibe English Learning Skill Implementation Plan

> **For agentic workers:** REQUIRED: Use superpowers:subagent-driven-development (if subagents available) or superpowers:executing-plans to implement this plan. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Implement the `vibe-english-learning` skill folder (SKILL.md + references + Python scripts) that outputs mixed Chinese+English responses by level, and tracks user-level XP/auto-leveling in a local SQLite DB.

**Architecture:** A prompt-driven SKILL.md defines response rules and when to invoke deterministic local scripts. Python scripts persist a single user profile (`profile_id=default`) in SQLite and compute XP/leveling per assistant response based on English word count + new unique eligible words.

**Tech Stack:** Markdown (SKILL.md), Python 3 (stdlib: `sqlite3`, `argparse`, `json`, `re`, `pathlib`), SQLite.

---

## File Structure (Locked In)

Create a top-level skill directory in this repo:

- Create: `vibe-english-learning/SKILL.md`
- Create: `vibe-english-learning/agents/openai.yaml`
- Create: `vibe-english-learning/references/levels.md`
- Create: `vibe-english-learning/references/xp.md`
- Create: `vibe-english-learning/scripts/config.py`
- Create: `vibe-english-learning/scripts/db.py`
- Create: `vibe-english-learning/scripts/text_cleaning.py`
- Create: `vibe-english-learning/scripts/leveling.py`
- Create: `vibe-english-learning/scripts/init_profile.py`
- Create: `vibe-english-learning/scripts/earn_xp.py`
- Create: `vibe-english-learning/scripts/status.py`
- Create: `vibe-english-learning/scripts/set_level.py`
- Create: `vibe-english-learning/scripts/set_config.py`

Add a minimal test suite at repo root:

- Create: `tests/__init__.py`
- Create: `tests/support.py`
- Create: `tests/test_text_cleaning.py`
- Create: `tests/test_leveling.py`
- Create: `tests/test_earn_xp_integration.py`

Rationale:

- `config.py`: all constants (stopwords, caps, thresholds) in one place.
- `text_cleaning.py`: deterministic stripping + token extraction (no DB).
- `leveling.py`: deterministic leveling math and helper funcs (no DB).
- `db.py`: SQLite schema + CRUD helpers only.
- CLI scripts are thin wrappers around the modules above.

---

## Chunk 1: Core Library + Unit Tests (TDD)

### Task 1: Scaffold Skill Folder (no logic yet)

**Files:**
- Create: `vibe-english-learning/` (via init script)
- Create: `vibe-english-learning/scripts/`
- Create: `vibe-english-learning/references/`
- Create: `vibe-english-learning/agents/`

- [ ] **Step 1: Initialize skill skeleton**

Run (from repo root):

```bash
python3 "$HOME/.codex/skills/.system/skill-creator/scripts/init_skill.py" vibe-english-learning --path . --resources scripts,references --interface display_name="Vibe English Learning" --interface short_description="Learn English via bilingual responses with XP + auto-leveling." --interface default_prompt="Output mixed Chinese+English based on user level; track XP and auto-level using local SQLite via bundled scripts."
```

Expected:
- Creates `vibe-english-learning/` with `SKILL.md`, `agents/openai.yaml`, `scripts/`, `references/`.

- [ ] **Step 2: Delete template TODO sections in `vibe-english-learning/SKILL.md` (leave real content for later tasks)**

Expected:
- No `[TODO: ...]` placeholders remain in final v1.

- [ ] **Step 3: Commit scaffold**

```bash
git add vibe-english-learning
git commit -m "feat: scaffold vibe-english-learning skill folder"
```

### Task 2: Implement Text Cleaning + Tokenization (TDD)

**Files:**
- Create: `tests/__init__.py`
- Create: `tests/support.py`
- Create: `vibe-english-learning/scripts/text_cleaning.py`
- Test: `tests/test_text_cleaning.py`

- [ ] **Step 1: Create test import helper**

In `tests/support.py`, add helper(s) to import skill script modules without relying on the hyphenated parent dir name:

- Compute the scripts dir via `Path(__file__).resolve()` so tests work from any CWD.
- Add it with `sys.path.insert(0, ...)` (so we don't accidentally import similarly-named modules from elsewhere).

Then in tests, import modules as `import text_cleaning` / `import leveling` etc.

- [ ] **Step 2: Write failing tests for fenced code stripping**

In `tests/test_text_cleaning.py`, add tests for:
- Multiple fenced blocks (``` and ~~~)
- Fenced opener with info string (e.g., ```python)
- Unclosed fence (EOF before closer): everything after opener is stripped
- Same marker rule: a block opened by ``` must not close on ~~~ (and vice versa)
- Leading whitespace fences
- Mixed content preserved outside fences

Run:

```bash
python3 -m unittest -v tests.test_text_cleaning
```

Expected: FAIL (module/function missing or wrong behavior).

- [ ] **Step 3: Implement minimal `strip_fenced_code_blocks(text: str) -> str`**

Requirements (from spec):
- Line-based state machine
- Fence opener matches optional whitespace + ``` or ~~~
- Ignore until matching closer (same marker)

- [ ] **Step 4: Re-run tests until green**

Run:

```bash
python3 -m unittest -v tests.test_text_cleaning
```

Expected: PASS

- [ ] **Step 5: Write failing tests for inline code stripping**

Test:
- Removes `` `...` `` spans after fences removed

Run: `python3 -m unittest -v tests.test_text_cleaning`
Expected: FAIL

- [ ] **Step 6: Implement minimal `strip_inline_code(text: str) -> str`**

Spec regex: `` `[^`]*` ``

- [ ] **Step 7: Re-run tests until green**

Run: `python3 -m unittest -v tests.test_text_cleaning`
Expected: PASS

- [ ] **Step 8: Write failing tests for URL removal**

Spec regexes:
- `https?://[^\\s)]+` (meaning: match until whitespace or `)`)
- `www\\.[^\\s)]+` (meaning: match until whitespace or `)`)

- [ ] **Step 9: Run tests to verify failure**

Run: `python3 -m unittest -v tests.test_text_cleaning`
Expected: FAIL

- [ ] **Step 10: Implement minimal `strip_urls(text: str) -> str`**

- [ ] **Step 11: Re-run tests until green**

Run: `python3 -m unittest -v tests.test_text_cleaning`
Expected: PASS

- [ ] **Step 12: Write failing tests for English word extraction**

Spec regex: `[A-Za-z]+(?:'[A-Za-z]+)?`

Test:
- Handles "don't"
- `extract_english_tokens()` returns a `list[str]` of tokens preserving original case (needed for acronym detection)
- Tests compute:
  - `english_words == len(tokens)`
  - `unique_lower == {t.lower() for t in tokens}`
 - Also assert an explicit expected token list for at least one input, e.g.:
   - Input: `"Don't panic, API works."`
   - Expected tokens: `["Don't", "panic", "API", "works"]`

- [ ] **Step 13: Run tests to verify failure**

Run: `python3 -m unittest -v tests.test_text_cleaning`
Expected: FAIL

- [ ] **Step 14: Implement `extract_english_tokens(text: str) -> list[str]`**

Return tokens preserving original case for acronym detection.

- [ ] **Step 15: Re-run tests until green**

Run: `python3 -m unittest -v tests.test_text_cleaning`
Expected: PASS

- [ ] **Step 16: Commit text cleaning module**

```bash
git add tests/__init__.py tests/support.py tests/test_text_cleaning.py vibe-english-learning/scripts/text_cleaning.py
git commit -m "feat: add deterministic text cleaning and token extraction"
```

### Task 3: Implement Leveling Math (TDD)

**Files:**
- Create: `vibe-english-learning/scripts/leveling.py`
- Create: `vibe-english-learning/scripts/config.py`
- Test: `tests/test_leveling.py`

- [ ] **Step 1: Write failing tests for `start_xp_for_level` and per-level requirements**

Tests:
- start XP table: L1=0, L2=1000, L3=3000, L4=7000, L5=14000
- per-level required XP: 1000, 2000, 4000, 7000

Run:

```bash
python3 -m unittest -v tests.test_leveling
```

Expected: FAIL

- [ ] **Step 2: Implement minimal constants in `config.py` + helper functions in `leveling.py`**

- [ ] **Step 3: Write failing tests for the anchor-based auto-level loop**

Cases:
- No level up
- Single level up
- Multi-level jump
- Guard: if `level_xp_anchor > xp_total`, anchor resets before computing targets
- L5 guard: never level above 5; `next_level_info(5, ...)` returns `(None, None, None)`

Expected: FAIL

- [ ] **Step 4: Implement `apply_leveling(level, xp_total, level_xp_anchor) -> (level_after, xp_total, anchor_after, leveled_up)`**

- [ ] **Step 5: Implement `next_level_info(level, xp_total, level_xp_anchor) -> (next_level, next_level_xp, xp_to_next)`**

- [ ] **Step 6: Re-run tests and commit**

```bash
python3 -m unittest -v tests.test_leveling
git add tests/test_leveling.py vibe-english-learning/scripts/config.py vibe-english-learning/scripts/leveling.py
git commit -m "feat: add anchor-based leveling helpers"
```

- [ ] **Step 7: Chunk 1 verification**

Run:

```bash
python3 -m unittest -v
```

Expected: PASS

---

## Chunk 2: SQLite + CLI Scripts + Skill Docs + Validation

### Task 4: Implement SQLite Schema + CRUD Helpers

**Files:**
- Create: `vibe-english-learning/scripts/db.py`
- Test: `tests/test_earn_xp_integration.py`

- [ ] **Step 1: Write failing integration test for initializing DB and profile**

Test should:
- Use a temp DB path under `tests/tmp/` (create directory in test)
- Run `scripts/init_profile.py --db <temp> --level 1 --ts 123`
- Assert JSON output includes expected fields and values

Run:
```bash
python -m unittest -v tests.test_earn_xp_integration
```
Expected: FAIL

- [ ] **Step 2: Implement `db.py` minimal helpers**

Must:
- Create parent directory of db path
- Create tables if missing
- Provide `get_profile`, `create_profile_if_missing`, `update_profile`, `get_known_words_set`, `upsert_known_words`, `insert_event`

- [ ] **Step 3: Implement `init_profile.py` (JSON stdout)**

Constraints:
- Idempotent: if profile exists, do not modify
- On creation: set `xp_total = start_xp_for_level(level)` and `level_xp_anchor = xp_total`

- [ ] **Step 4: Re-run integration test until green, then commit**

```bash
python -m unittest -v tests.test_earn_xp_integration
git add vibe-english-learning/scripts/db.py vibe-english-learning/scripts/init_profile.py tests/test_earn_xp_integration.py
git commit -m "feat: add sqlite schema and init_profile script"
```

### Task 5: Implement `earn_xp.py` (Core v1 Behavior)

**Files:**
- Create: `vibe-english-learning/scripts/earn_xp.py`
- Modify: `tests/test_earn_xp_integration.py`

- [ ] **Step 1: Add failing integration tests for XP counting and new word bonus**

Cases:
- Text with code blocks: words inside code not counted
- Stopwords do not count toward `new_words`
- All-uppercase acronyms do not count toward `new_words`
- `known_words` causes `new_words` to be 0 on second run for same text
- Level-up occurs at threshold, and anchor-based logic prevents snap-back after manual set later (smoke-level via direct DB edits or by calling `set_level.py`)

- [ ] **Step 2: Implement `earn_xp.py`**

Must:
- Read stdin
- Clean using `text_cleaning` funcs (fence -> inline -> url)
- Extract tokens
- Compute `english_words`, `unique_english_words`
- Compute eligible words set and new word count based on DB `known_words`
- Update known_words (per-response semantics)
- Compute XP gained with caps
- Update profile xp_total/anchor/level via leveling loop
- Insert `events` row
- Emit required JSON fields (per spec)

- [ ] **Step 3: Re-run tests until green; commit**

```bash
python -m unittest -v
git add vibe-english-learning/scripts/earn_xp.py tests/test_earn_xp_integration.py
git commit -m "feat: add earn_xp script with xp + auto-leveling"
```

### Task 6: Implement Status/Set-Level/Set-Config CLI Scripts

**Files:**
- Create: `vibe-english-learning/scripts/status.py`
- Create: `vibe-english-learning/scripts/set_level.py`
- Create: `vibe-english-learning/scripts/set_config.py`
- Modify: `tests/test_earn_xp_integration.py`

- [ ] **Step 1: Add failing integration tests**

Test:
- `status.py` returns required fields
- `set_config.py` updates only provided settings and updates `updated_at`
- `set_level.py --policy keep_xp` sets anchor to xp_total
- `set_level.py --policy reset_xp` resets xp_total and anchor to start xp

- [ ] **Step 2: Implement scripts (JSON stdout, non-interactive)**

- [ ] **Step 3: Run full test suite and commit**

```bash
python -m unittest -v
git add vibe-english-learning/scripts/status.py vibe-english-learning/scripts/set_level.py vibe-english-learning/scripts/set_config.py tests/test_earn_xp_integration.py
git commit -m "feat: add status and profile config scripts"
```

### Task 7: Write SKILL.md + References + Validate

**Files:**
- Modify: `vibe-english-learning/SKILL.md`
- Modify: `vibe-english-learning/agents/openai.yaml`
- Create: `vibe-english-learning/references/levels.md`
- Create: `vibe-english-learning/references/xp.md`

- [ ] **Step 1: Write `references/levels.md` and `references/xp.md` from the spec**

Keep SKILL.md lean; move rubric/long lists to references.

- [ ] **Step 2: Write `SKILL.md`**

Must include:
- Preserve code and existing English technical terms
- First-use workflow: check profile; ask user for initial level; call `init_profile.py`
- Per-response workflow: draft reply -> call `earn_xp.py` -> append progress line based on `progress_mode`
- User commands: status / set level / set progress mode
- Failure policy: still answer even if scripts fail; skip progress line on failure

- [ ] **Step 3: Validate skill structure**

Run:

```bash
python /Users/martini/.codex/skills/.system/skill-creator/scripts/quick_validate.py vibe-english-learning
```

Expected: validator prints OK / exits 0.

- [ ] **Step 4: Commit docs**

```bash
git add vibe-english-learning/SKILL.md vibe-english-learning/agents/openai.yaml vibe-english-learning/references
git commit -m "docs: finalize skill instructions and references"
```

### Task 8: Symlink + Smoke Tests (Manual)

**Files:**
- None (symlink in user dir)

- [ ] **Step 1: Create/refresh symlink**

Run:

```bash
ln -sfn /Users/martini/workspace/vibe-English-learning/vibe-english-learning /Users/martini/.codex/skills/vibe-english-learning
```

- [ ] **Step 2: Smoke-test scripts against real default DB**

Run:

```bash
python vibe-english-learning/scripts/init_profile.py --level 1
echo "This is a test sentence about SQLite and API usage." | python vibe-english-learning/scripts/earn_xp.py
python vibe-english-learning/scripts/status.py
python vibe-english-learning/scripts/set_config.py --progress-mode always
python vibe-english-learning/scripts/set_level.py --level 2 --policy keep_xp
```

Expected:
- All commands output valid JSON and exit 0.

- [ ] **Step 3: Final verification**

Run:

```bash
python -m unittest -v
python /Users/martini/.codex/skills/.system/skill-creator/scripts/quick_validate.py vibe-english-learning
```

Expected: all PASS / exit 0.
