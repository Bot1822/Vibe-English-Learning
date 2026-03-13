# Vibe English Learning (Codex Skill)

[中文说明](README.zh-CN.md)

Learn English while you work with Codex: the assistant replies in mixed Chinese + English, with the ratio and difficulty controlled by your level (`L1`-`L5`).

## What This Repo Is

This repo contains a Codex skill named `vibe-english-learning` plus small local scripts for persisting your learning level (user-level, cross-session).

Canonical install target: `./skills/vibe-english-learning/`.

## What The Skill Does

- Produces bilingual explanations (Chinese + English) during normal agent work.
- Keeps code blocks, inline code, commands, file paths, logs, and config snippets unchanged.
- Preserves existing English technical terms and acronyms (API, SQLite, HTTP) even at low levels.
- Shows a one-time banner at the start of the first reply in a conversation: `（已启用英语学习模式）`.
- Supports wake/exit, status queries, and reset.

## Repo Layout

- `skills/vibe-english-learning/`: the skill you install into `~/.codex/skills/`.
- `state-system/vibe-english-learning/`: optional local progress engine scripts (not required to use the skill).
- `tests/`: unit tests for the scripts.
- `docs/`: design notes and plans.

## Install (Human)

From the repo root:

```bash
mkdir -p "$HOME/.codex/skills"
ln -sfn "$(pwd)/skills/vibe-english-learning" "$HOME/.codex/skills/vibe-english-learning"
```

Optional validation (requires the system `skill-creator` shipped with Codex):

```bash
python3 "$HOME/.codex/skills/.system/skill-creator/scripts/quick_validate.py" \
  "$HOME/.codex/skills/vibe-english-learning"
```

## Install (AI Prompt)

Use this as a single prompt to an agent running on your machine:

```text
In the current repo, install the Codex skill "vibe-english-learning" by symlinking ./skills/vibe-english-learning to $HOME/.codex/skills/vibe-english-learning, then run: python3 $HOME/.codex/skills/.system/skill-creator/scripts/quick_validate.py $HOME/.codex/skills/vibe-english-learning . Report whether it prints "Skill is valid!".
```

## Usage

- Enable: `$vibe-english-learning` or "开启英语学习模式".
- First time only: if no level is saved yet, it will ask you to pick `L1`..`L5`.
- Change level: say `L1`..`L5` (for example `L3`).
- Status: ask "What's my learning status?" / "我现在的英语学习进度怎么样？".
- Reset: say "重置学习状态" / "清空学习记录" / "重新开始".
- Exit: say "关闭英语学习模式" / "退出英语学习模式".

## Development

Run tests:

```bash
python3 -m unittest -v
```
