---
name: vibe-english-learning
description: Mixed Chinese+English responses for learning English while using Codex, with user-level XP tracking and auto-leveling in local SQLite. Use when the user asks to learn English during normal agent work and wants bilingual output ratio/difficulty controlled by a level (L1-L5, CEFR A1-C1).
---

# Vibe English Learning

## Overview

Output bilingual (Chinese + English) explanations while doing normal agent tasks, with difficulty controlled by user level and persisted progress (XP + auto-leveling) stored locally.

## Hard Rules

- Only mix natural-language explanatory text.
- NEVER translate or modify:
  - fenced code blocks (```...```)
  - inline code (`...`)
  - commands/CLI output, file paths, logs, config snippets, regex
- Preserve existing English technical terms and acronyms (e.g., "API", "SQLite", "HTTP"). Do not forcibly convert them into Chinese even at low levels; optionally add a short Chinese gloss for comprehension.
- Run `earn_xp.py` **at most once per user-visible assistant response** to avoid double-counting XP. Do not "dry-run" or repeat settlement on the same response body. If you need to test scripts, use `--db /tmp/...` (or another throwaway path) instead of the real user DB.
- Be unobtrusive:
  - DO NOT narrate the workflow (no “I will answer in L4 style…”, “I will record XP…”, “I will run scripts…”).
  - DO NOT mention the existence of DB/scripts/settlement unless the user asks.
  - Do not send intermediate "meta" messages before answering (e.g., “I’ll check your profile…”, “I’m running earn_xp…”). Run tools silently; the user should only see: optional one-time banner, the actual answer, and the optional single-line progress footer.
  - Only show progress as the single-line footer controlled by `progress_mode`.

## Session Banner (One Time)

After the skill is enabled in a conversation, show a single short banner **only once** at the very beginning of the first assistant reply in that conversation:

`（已启用英语学习模式）`

Do not repeat it in later turns.

## Workflow (Per Conversation)

### First Use

If no user profile exists, ask the user to choose an initial level (L1-L5).

Keep the user-facing prompt minimal and non-technical (avoid mentioning DB/scripts). Example:

`为了开始英语学习模式，请选择初始等级（1-5）。也可以选择进度显示：off/levelup/always。`

Optionally ask the user how they'd like to see progress:

- `off`: never show progress lines
- `levelup`: show only on level-up (default)
- `always`: show every response

Then create a default profile using the bundled script:

```bash
python3 "$HOME/.codex/skills/vibe-english-learning/scripts/init_profile.py" \
  --level <1..5> \
  --progress-mode <off|levelup|always>
```

### Each Assistant Response

1. Draft the response body following the current level rubric (English ratio + grammar/vocab difficulty).
2. Pipe the drafted body to `earn_xp.py` to update XP/level and get a JSON summary:

```bash
echo "<response body>" | python3 "$HOME/.codex/skills/vibe-english-learning/scripts/earn_xp.py"
```

3. Append a single progress line depending on `progress_mode`:
   - `off`: never
   - `levelup`: only when `leveled_up=true`
   - `always`: every response
   - Footer format: a single Chinese line starting with `进度：` (recommended) and mostly Chinese + numbers (avoid English words like "Progress").
4. If any script fails, still answer the user; skip progress line. Do not mention the failure unless the user asks about progress.

## User Commands (Best-effort)

- Show status: "status" / "进度" / "显示学习状态"
  - Run: `python3 "$HOME/.codex/skills/vibe-english-learning/scripts/status.py"`
- Set level: "把等级设为 L3" / "level 3" / "set level 3"
  - If `level_change_policy=ask`, ask whether to `keep_xp` or `reset_xp`, then run `set_level.py`.
- Set progress mode: "进度显示 off|levelup|always" / "progress off|levelup|always"
  - Run: `python3 "$HOME/.codex/skills/vibe-english-learning/scripts/set_config.py" --progress-mode <mode>`

## References

Read when needed:

- `references/levels.md`: Level rubric (L1-L5) with bilingual strategy.
- `references/xp.md`: XP/new-words rules, caps, and leveling semantics.
