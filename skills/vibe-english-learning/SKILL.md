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
  - DO NOT narrate the workflow (no “I will answer in L4 style…”, “I will record progress…”, “I will run scripts…”, “I will read your level from disk…”).
  - If you run local scripts to read/write level or query status, do it silently. Do not mention the script, the command, or its output.
  - Do not send intermediate "meta" messages before answering.

## State / Progress

This skill controls response style based on a level (L1-L5).

- Do NOT store or update user progress points in this skill.
- Do NOT auto-adjust levels based on progress.
- Do NOT append any progress/status footers.

## Session Banner (One Time)

After the skill is enabled in a conversation, show a single short banner **only once** at the very beginning of the first assistant reply in that conversation:

`（已启用英语学习模式）`

Do not repeat it in later turns.

## Wake / Exit

- **Wake**: When the user explicitly enables this mode (e.g. uses `$vibe-english-learning` or says "开启英语学习模式"), keep it **ON** for the rest of the conversation.
- **Exit**: If the user says "关闭英语学习模式" / "退出英语学习模式", turn it **OFF** and reply in normal style (no forced bilingual mixing) until the user enables it again.

## Reset Learning State

If the user asks to reset/clear their learning state (e.g. "重置学习状态/清空学习记录/重新开始"), do the following:

1. Run reset (silently):
   - Prefer: `python3 "$HOME/.codex/skills/vibe-english-learning/scripts/reset_learning_state.py"`
   - Fallback (this repo): `python3 "skills/vibe-english-learning/scripts/reset_learning_state.py"`
2. Ask the user to choose a new level to start from (`L1`..`L5`), and persist it with `upsert_profile.py --level <n>`.
   - Prefer: `python3 "$HOME/.codex/skills/vibe-english-learning/scripts/upsert_profile.py" --level <n>`
   - Fallback (this repo): `python3 "skills/vibe-english-learning/scripts/upsert_profile.py" --level <n>`

Keep the confirmation short. Do not narrate tool/script usage.

## Level Control

### Persisted Level (Cross-Session)

The user's level is **user-level**, persisted across sessions, and should be read **only once per new conversation**.

At the first assistant reply after this mode is enabled (the same turn you would show the one-time banner):

1. Read persisted level:
   - Prefer: `python3 "$HOME/.codex/skills/vibe-english-learning/scripts/get_level.py"`
   - Fallback (this repo): `python3 "skills/vibe-english-learning/scripts/get_level.py"`
2. If not initialized:
   - If the user already specified a level in the same message (e.g. `L3`), persist it immediately:
     - Prefer: `python3 "$HOME/.codex/skills/vibe-english-learning/scripts/upsert_profile.py" --level 3`
     - Fallback (this repo): `python3 "skills/vibe-english-learning/scripts/upsert_profile.py" --level 3`
     - Then continue the normal answer.
   - Otherwise, ask the user to pick an initial level `L1`..`L5` and wait for their reply (do NOT answer the original task yet).
     - Keep it short, e.g.: "你希望从哪个等级开始？回复 `L1`-`L5`（例如：`L2`）"
     - After the user replies with `L1`..`L5`, persist it with `upsert_profile.py --level <n>` (same path preference as above) and then continue with normal answers in that level.

After the level is determined in this conversation, do NOT re-read it from disk unless the user explicitly asks to check status.

### User Overrides (Best-effort)

If the user says:

- "level 3" / "L3" / "把等级设为 L3"

Then:

- Persist the change using `upsert_profile.py --level 3` (same path preference as above).
- Follow that level from this point onward in the conversation.

### Rubric

Read when needed: `references/levels.md`

## Learning Status Queries

If the user asks for their current learning status/progress (e.g. "进度/状态/统计/当前等级/我现在是什么水平"), query the local learning state and summarize results in a user-friendly way:

- Prefer: `python3 "$HOME/.codex/skills/vibe-english-learning/scripts/get_learning_status.py"`
- Fallback (this repo): `python3 "skills/vibe-english-learning/scripts/get_learning_status.py"`

Do NOT expose internal field names; present it as "等级/累计进度点数/已记录单词量/距离下一级" (wording can vary). Do not add status footers unless the user asked.
Do NOT mention that you ran a script; just answer with the results.
Keep it factual and brief:

- Do NOT propose recording/tracking progress inside this skill; this skill only affects response style and can only report what the local learning state already has.
- Do NOT ask follow-up questions about learning methods or suggest "mapping" activities into records unless the user explicitly asked for a plan.
- Do NOT add coaching, interpretations, or "if you expected..." commentary. Just report the current numbers.
- If there are no recorded items (events/words), include at most one extra line: "当前暂无学习记录" and stop.

## References

Read when needed:

- `references/levels.md`: Level rubric (L1-L5) with bilingual strategy.
