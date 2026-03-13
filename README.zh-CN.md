# Vibe English Learning（Codex Skill）

[English README](README.md)

这个仓库提供一个 Codex skill：`vibe-english-learning`。启用后，agent 会用「中文 + 英文混合」的方式回答，让你在做事的同时学英语；英文占比和难度由等级 `L1`-`L5` 控制。

## 这个仓库是干什么的

- 提供可安装的 skill：`./skills/vibe-english-learning/`（这是唯一需要软链到 `~/.codex/skills/` 的目录）。
- 提供少量本地脚本，用 SQLite 持久化用户级的学习等级（跨会话）。
- 附带可选的状态系统脚本与单元测试。

## 技能效果

- 只对自然语言解释文本做中英混合，不改写代码块、行内代码、命令、路径、日志、配置片段。
- 低等级也不会把上下文本来就存在的英文术语或缩写强行翻译成中文（例如 API、SQLite、HTTP）。
- 只在会话第一次回复开头提示一次：`（已启用英语学习模式）`，后续不重复。
- 支持唤醒/退出、查询状态、重置学习状态。

## 仓库结构

- `skills/vibe-english-learning/`：要安装的 skill。
- `state-system/vibe-english-learning/`：可选的本地进度引擎（使用 skill 不需要它）。
- `tests/`：脚本单元测试。
- `docs/`：设计文档与计划。

## 安装（给人类）

在仓库根目录执行：

```bash
mkdir -p "$HOME/.codex/skills"
ln -sfn "$(pwd)/skills/vibe-english-learning" "$HOME/.codex/skills/vibe-english-learning"
```

可选：做一次快速校验（需要 Codex 自带的 `skill-creator` 系统 skill）：

```bash
python3 "$HOME/.codex/skills/.system/skill-creator/scripts/quick_validate.py" \
  "$HOME/.codex/skills/vibe-english-learning"
```

## 安装（给 AI 的一行 prompt）

```text
请在当前仓库安装 Codex skill “vibe-english-learning”：把 ./skills/vibe-english-learning 软链到 $HOME/.codex/skills/vibe-english-learning，然后执行 python3 $HOME/.codex/skills/.system/skill-creator/scripts/quick_validate.py $HOME/.codex/skills/vibe-english-learning，并告诉我是否输出了 “Skill is valid!”。
```

## 使用方式

- 启用：`$vibe-english-learning` 或 “开启英语学习模式”。
- 首次使用：如果没有保存过等级，会先询问你从 `L1`-`L5` 开始。
- 调整等级：直接说 `L1`-`L5`（例如 `L3`）。
- 查询状态：问 “我现在的英语学习进度怎么样？” / "What's my learning status?"。
- 重置：说 “重置学习状态” / “清空学习记录” / “重新开始”。
- 退出：说 “关闭英语学习模式” / “退出英语学习模式”。

## 开发与测试

```bash
python3 -m unittest -v
```

