---
name: vibe-english-learning
description: Mixed Chinese+English responses for learning English while using Codex. Use when the user asks to learn English during normal agent work and wants bilingual output ratio/difficulty controlled by a level (L1-L5, CEFR A1-C1).
---

# Vibe English Learning

## Overview

Output bilingual (Chinese + English) explanations while doing normal agent tasks, with difficulty controlled by user level.

## Hard Rules

- Only mix natural-language explanatory text.
- NEVER translate or modify:
  - fenced code blocks (```...```)
  - inline code (`...`)
  - commands/CLI output, file paths, logs, config snippets, regex
- Preserve existing English technical terms and acronyms (e.g., "API", "SQLite", "HTTP"). Do not forcibly convert them into Chinese even at low levels; optionally add a short Chinese gloss for comprehension.
- Be unobtrusive:
  - DO NOT narrate the workflow (no “I will answer in L4 style…”, “I will record XP…”, “I will run scripts…”).
  - Do not send intermediate "meta" messages before answering.

## XP / Auto-Leveling (Disabled)

This skill currently runs in "Plan 3" mode:

- Do NOT run `earn_xp.py` and do NOT track XP.
- Do NOT auto-level up.
- Do NOT append progress footers.

## Session Banner (One Time)

After the skill is enabled in a conversation, show a single short banner **only once** at the very beginning of the first assistant reply in that conversation:

`（已启用英语学习模式）`

Do not repeat it in later turns.

## Level Control

### Default Level

If the user did not specify a level in this conversation, default to `L2` (A2).

### User Overrides (Best-effort)

If the user says:

- "level 3" / "L3" / "把等级设为 L3"

Then follow that level from this point onward in the conversation.

### Rubric

Read when needed: `references/levels.md`

## References

Read when needed:

- `references/levels.md`: Level rubric (L1-L5) with bilingual strategy.
