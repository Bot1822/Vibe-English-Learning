# Vibe English Learning 技能设计

**日期：** 2026-03-12

## 摘要

构建一个 Codex skill：在用户正常使用 agent 的过程中，通过输出「中文 + 英文混合」的回答来帮助学习英语。英文占比、语法复杂度与词汇难度由用户等级 `Level`（1-5）控制，并映射到 CEFR（A1-C1）。Skill 会把用户的学习进度持久化到本地 SQLite 数据库：根据每次 assistant response 的英文单词量 +「新出现的唯一单词」奖励来发放 XP，并在达到阈值后自动升级。

该 skill 设计为在本仓库本地开发，并通过软链（symlink）链接到 `~/.codex/skills/` 以便测试。

## 目标

- 在正常 agent 工作流中输出中文+英文混合回答，实现 “learn while doing”。
- 通过等级（L1-L5，映射 CEFR A1-C1）控制：
  - 英文占比
  - 语法复杂度
  - 词汇难度
- 严格保持代码/命令/日志/路径/配置片段不被翻译、不被改写。
- 用户级（不是项目级）地持久化设置与进度（level、XP、已知词）。
- 首次使用时让用户选择初始等级并初始化 profile。
- 每次 assistant response 自动结算 XP：
  - 英文 token 总数（基础）
  - 新出现的唯一 eligible 单词奖励（基于持久化 known-words 集合）
  - 设置上限（cap）防刷
- 达到阈值后自动升级（等级变化从下一次 response 生效）。
- 进度显示方式可配置（默认仅在升级时显示）。

## 非目标（v1）

- 不接入外部服务。
- 不做完整的 SRS（spaced repetition）或独立的“背词/复习”系统。
- 不引入重量级词汇难度模型或第三方 NLP 依赖。
- 不做项目级 profile（进度必须是 user-level）。

## 用户体验

### 启用方式

用户从 skill 列表显式启用该 skill。启用后，agent 在每次回复中遵循本 skill 的工作流。

### 无感体验（不输出流程提示）

该 skill 应尽量做到 “无感”，不打断用户与 agent 的正常对话：

- 仅在会话开头提示一次已启用（示例：`（已启用英语学习模式）`），后续不重复。
- 不要输出流程叙述/自我说明（例如“我会按 L4 风格回答…然后计入 XP…/我会运行脚本…”）。
- 除非用户追问，不要提 DB/脚本/结算细节；进度只通过配置的「单行进度尾注」体现。

### 混合输出的范围（哪些内容会混合）

只对「自然语言解释文本」进行中英混合。以下内容必须原样保留，禁止翻译/改写：

- fenced code blocks（```...```）
- inline code（`...`）
- 命令与 CLI 输出
- 文件路径
- 日志
- JSON/YAML/TOML/各种配置片段
- 正则表达式

### 保留原有英文术语（重要）

即使在低等级，agent 也必须避免因为“英文占比低”而强行把这些内容替换为中文：

- 用户问题/上下文里本来就出现的英文词（例如：`API`、`SQLite`、`Docker`）
- 英文缩写/专业表达

推荐做法：

- 保持这些术语为英文原样。
- 在低等级需要辅助理解时，可以额外加一句很短的中文解释（gloss），但不要把术语替换掉。

该规则优先级高于 “保持英文占比低”：目标是让初学者理解，而不是移除技术对话里自然出现的英文。

### 等级（L1-L5）与 CEFR 映射

映射关系：

- L1 = A1
- L2 = A2
- L3 = B1
- L4 = B2
- L5 = C1

等级控制维度：

- **英文占比**：等级越高英文越多
- **语法复杂度**：等级越高允许更长句、更复杂结构
- **词汇难度**：等级越高允许更低频、更抽象词汇
- **双语支持方式**：等级越低中文对照越多；等级越高仅对关键难点做中文说明

默认 rubric（v1）：

- **L1（A1）**：英文约 5-10%。主要用英文替换少量关键词/短语；句子骨架保持中文；所有英文插入都给中文对照/解释。
- **L2（A2）**：英文约 15-25%。允许非常短的简单英文句；每个英文句后跟一句中文对齐。
- **L3（B1）**：英文约 40-60%。按句/段落混合；主要对新词/难词做中文解释，不必逐句翻译。
- **L4（B2）**：英文约 70-85%。以英文为主解释；中文用于关键总结/澄清；允许被动语态、定语从句，但需可读。
- **L5（C1）**：英文 90%+。几乎全英文；中文只用于消歧或按用户要求；允许长难句，但要有清晰主干。

### 进度显示模式（用户级可配置）

`progress_mode`（user-level setting）：

- `off`：从不显示进度行
- `levelup`：仅当升级发生时显示进度行（v1 默认）
- `always`：每次回复末尾都追加一行进度摘要

进度行应尽量使用中文 + 数字，避免影响英文 token 统计。

### 手动调整等级（策略与默认提示）

用户可说 “把等级设为 L3”（或 “level 3”）。用于临时调整难度或修正自动等级。

`level_change_policy`（user-level setting）：

- `ask`（默认）：若用户没说明，则追问一次选用哪种策略
- `keep_xp`：仅改变输出等级，保留当前 XP
- `reset_xp`：把 XP 重置到该等级的起始 XP（等价于把进度拉到该等级基线）

### 用户命令（v1）

skill 需要 best-effort 识别这些意图并调用脚本：

- 查看状态："status" / "进度" / "显示学习状态"
  - 运行 `scripts/status.py`，并把结果以当前等级的混合风格简要呈现（JSON 不直接展示）。
- 设置等级："把等级设为 L3" / "level 3" / "set level 3"
  - 若 `level_change_policy=ask` 且用户未指定 `keep_xp`/`reset_xp`，则追问一次，然后调用
    `scripts/set_level.py --policy ...`。
- 设置进度显示："进度显示 off|levelup|always" / "progress off|levelup|always"
  - 调用 `scripts/set_config.py` 写入 profile。

## 持久化（SQLite）

### 数据库位置

使用用户 home 目录下的 Codex 目录保存 SQLite 文件：

- `$HOME/.codex/sqlite/vibe-english-learning.sqlite`
  - macOS 示例：`/Users/<username>/.codex/sqlite/vibe-english-learning.sqlite`

实现必须在缺失时创建父目录 `$HOME/.codex/sqlite/`。

禁止把 DB 存在 git repo 内。

### Profile 模型

单用户单 profile：

- `profile_id = "default"`

### Schema（v1）

表：

1. `profiles`
   - `profile_id TEXT PRIMARY KEY`
   - `level INTEGER NOT NULL`（1..5）
   - `xp_total INTEGER NOT NULL`
   - `level_xp_anchor INTEGER NOT NULL`（含义见后文）
   - `progress_mode TEXT NOT NULL`（`off|levelup|always`）
   - `level_change_policy TEXT NOT NULL`（`ask|keep_xp|reset_xp`）
   - `created_at INTEGER NOT NULL`（unix seconds）
   - `updated_at INTEGER NOT NULL`（unix seconds）

2. `known_words`
   - `profile_id TEXT NOT NULL`
   - `word TEXT NOT NULL`（lowercase）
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

## XP、自动升级与防刷规则

### 计数文本范围

XP 只基于 assistant 的 response 文本进行结算。

在统计前需要先清洗：

- 去掉 fenced code blocks（支持 ``` 与 ~~~）
- 去掉 inline code（单反引号）
- 去掉 URL（见下文）
- （可选）去掉进度行（例如以 “进度：” 开头的行）

重要：为了让统计可靠，agent 必须把命令、路径、日志、机器输出包装为 code（`...` 或 ```...```），以便被剔除。

### fenced code 剔除（v1）

`earn_xp.py` 必须用「按行状态机」剔除 code fence（不要用单个大正则），以确保多个代码块可正确处理。

规则：

- fence opener：可选空白 + ``` 或 ~~~ 开头的一行。
- 进入 fence 后，忽略所有后续行，直到遇到同类型 fence closer。
- 不支持嵌套 fence；视内容为不透明，直到第一个匹配 closer。

### inline code 剔除（v1）

在剔除 fenced blocks 后，用以下正则替换为空字符串：

- `` `[^`]*` ``

### URL 剔除（v1）

在提取英文 token 前，使用以下正则替换为空字符串：

- `https?://[^\\s)]+`
- `www\\.[^\\s)]+`

### 英文单词提取（v1）

使用类似正则提取英文 token：

- `[A-Za-z]+(?:'[A-Za-z]+)?`

存储/对比时需小写化（lowercase）。

### “新词”定义（v1）

计算 `new_words` 时：

- 统计本次响应里提取到的英文 token 中，去重后不在 `known_words`（该 profile）里的 token 数量。
- 新词奖励需要排除：
  - 常见停用词（stopwords）
  - 太短的 token（v1：长度 < 3）
  - 纯缩写/大写 token（v1：原 token 匹配 `^[A-Z]{2,6}$`，如 API/SQL/HTTP）

注意：这些排除规则只用于「新词奖励」，不一定影响 `english_words` 总数。

**停用词列表（v1，精确）：**
`a, an, the, and, or, but, so, if, then, than, that, this, these, those, to, of, in, on, at, for, from, by, with, without, as, is, are, was, were, be, been, being, do, does, did, doing, have, has, had, having, will, would, can, could, should, may, might, must, not, no, yes, i, you, he, she, it, we, they, me, him, her, us, them, my, your, his, our, their`

### `known_words` 的存储与更新语义（v1）

`known_words` 仅用于判断新词奖励，因此：

- 只存储 eligible words（不在 stopwords、长度 >= 3、且原 token 不是 `^[A-Z]{2,6}$` 的纯缩写）。
- 存储时统一小写化。

每次 assistant response 更新规则：

- 计算 `eligible_words_in_response` 为一个 set（按“本次出现过即可”，不按出现次数）。
- 对 set 内每个单词：
  - 若不存在：插入 `seen_count = 1`，`last_seen_ts = ts`
  - 若存在：`seen_count += 1`，`last_seen_ts = ts`

用于奖励的 `new_words` 等于本次 eligible set 中「此前不存在」的数量。

### XP 公式（v1，可调常量）

每次响应：

- `base = min(english_words, base_cap)`
- `bonus = min(new_words * new_word_weight, bonus_cap)`
- `xp_gained = base + bonus`

默认常量：

- `base_cap = 120`
- `new_word_weight = 2`
- `bonus_cap = 60`

### 等级阈值（v1）

canonical total XP 阈值（默认成长轨道）：

- L1 -> L2: 1000
- L2 -> L3: 3000
- L3 -> L4: 7000
- L4 -> L5: 14000

每个等级的起始 XP（用于 `reset_xp` 与首次初始化选择高于 L1 的情况）：

- L1 start: 0
- L2 start: 1000
- L3 start: 3000
- L4 start: 7000
- L5 start: 14000

### 升级行为（Anchor-Based）

为了支持手动调整等级（尤其是降低难度）后不被现有高 `xp_total` 立即“拉回”高等级，升级逻辑使用 per-profile 的 anchor。

状态：

- `xp_total`：累计总 XP（除非用户显式 `reset_xp`，否则单调递增）
- `level_xp_anchor`：当前等级的进度起点，即进入当前 level 时的 `xp_total`

每级所需 XP（为 canonical 阈值差值）：

- L1 -> L2: 1000
- L2 -> L3: 2000
- L3 -> L4: 4000
- L4 -> L5: 7000

计算：

- `next_level_xp = level_xp_anchor + xp_required_for_next_level(level)`
- `xp_to_next_level = max(0, next_level_xp - xp_total)`

自动升级算法（在加上 `xp_gained` 后执行）：

- 若 `level_xp_anchor > xp_total`，则设 `level_xp_anchor = xp_total`（数据一致性保护）。
- 当 `level < 5` 且 `xp_total >= next_level_xp` 时循环：
  - `level_xp_anchor += xp_required_for_next_level(level)`（用升级前的当前等级计算）
  - `level += 1`

输出规则：

- 若因 XP 升级，DB 中的 `level` 立即更新。
- 新等级的输出 rubric 从“下一次 assistant response”开始生效（不要在同一条回复中途切换风格）。

手动调整等级：

- `set_level --policy keep_xp`：
  - `level` 改为目标值
  - `xp_total` 保持不变
  - `level_xp_anchor = xp_total`（进度从此刻重新开始，避免立即 snap-back）
- `set_level --policy reset_xp`：
  - `level` 改为目标值
  - `xp_total = start_xp_for_level(level)`（取上表）
  - `level_xp_anchor = xp_total`

## 实现架构（Skill 目录）

skill 目录名：`vibe-english-learning`（小写，连字符）。

建议结构：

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

### 脚本职责

- `scripts/db.py`：schema 创建与 SQLite helper
- `scripts/init_profile.py`：创建默认 profile（初始等级 + 默认设置）
- `scripts/earn_xp.py`：读取 stdin 文本，计算 english_words/new_words/xp_gained，更新 DB，输出 JSON
- `scripts/status.py`：输出当前 level/xp/到下一级还差多少
- `scripts/set_level.py`：按策略（keep_xp/reset_xp/ask 由 agent 处理）设置等级
- `scripts/set_config.py`：更新 `progress_mode` 与 `level_change_policy`（后续可扩展更多设置）

### 脚本集成契约（Agent <-> Scripts）

所有脚本都应是本地、确定性、非交互式（不在终端里询问用户）。由 agent 负责对话与追问；脚本只接受显式 CLI 参数并退出。

**通用参数（所有脚本）：**

- `--db <path>`（可选）：覆盖 DB 路径。默认：`$HOME/.codex/sqlite/vibe-english-learning.sqlite`
- `--profile <profile_id>`（可选）：默认 `default`

**退出码（所有脚本）：**

- `0`：成功
- 非 0：失败（stderr 输出人类可读错误；stdout 应为空或非 JSON）

**输出格式（v1）：**

- `init_profile.py` / `earn_xp.py` / `status.py` / `set_level.py` / `set_config.py` 成功时必须在 stdout 输出 JSON。
- JSON 是集成边界，不依赖解析人类描述文本。

### Agent 侧失败策略（v1）

skill 必须优先回答用户问题，即使本地持久化失败也不能“卡住”。

- 若 `init_profile.py` 失败：用中文说明进度跟踪暂不可用，继续回答但不做 XP。
- 若 `earn_xp.py` 失败：仍然输出回答正文，但不要追加进度行。若用户 `progress_mode` 非 `off`，可追加一行中文提示：
  - `进度：本次结算失败（本地脚本错误），已跳过。`

### 脚本契约（v1）

**`scripts/init_profile.py`：**

- 必填参数：`--level 1..5`
- 可选参数：
  - `--progress-mode off|levelup|always`（默认 `levelup`）
  - `--level-change-policy ask|keep_xp|reset_xp`（默认 `ask`）
  - `--ts <unix_seconds>`（可选）用于确定性测试
- 行为：
  - 若 DB/schema 不存在则创建
  - profile 不存在则创建；若已存在则不修改（幂等）
  - 创建时 `xp_total = start_xp_for_level(level)`，`level_xp_anchor = xp_total`
- 成功 JSON 必须包含：
  - `created`（bool）
  - `profile`：`profile_id`、`level`、`xp_total`、`level_xp_anchor`、`progress_mode`、`level_change_policy`

**`scripts/earn_xp.py`：**

- 输入：从 stdin 读取本次 assistant response 正文（UTF-8，且不包含后续追加的进度行）。
- 输出：成功时 stdout 输出单个 JSON 对象
- 可选参数：
  - `--ts <unix_seconds>`（可选）用于确定性测试

v1 必含 JSON 字段：

- `profile_id`（string）
- `db_path`（string）
- `english_words`（int）
- `unique_english_words`（int）
- `new_words`（int）
- `xp_gained`（int）
- `xp_total`（int）
- `level_xp_anchor`（int）
- `level_before`（int, 1..5）
- `level_after`（int, 1..5）
- `leveled_up`（bool）
- `next_level`（int|null）
- `next_level_xp`（int|null）
- `xp_to_next_level`（int|null）

示例（仅示意，非规范）：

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

**`scripts/set_level.py`：**

脚本应以显式 `--policy keep_xp|reset_xp` 被调用。若用户配置 `level_change_policy=ask` 且用户未指定，由 agent 追问后再调用脚本。

脚本必须实现“升级行为”章节描述的语义（尤其是 `keep_xp` 与 `reset_xp` 对 `level_xp_anchor` 的处理）。

**`scripts/set_config.py`：**

- 可选参数：
  - `--progress-mode off|levelup|always`
  - `--level-change-policy ask|keep_xp|reset_xp`
- 行为：
  - 只更新提供的字段（都没提供则 no-op）
  - 任意变更必须更新 `updated_at`
- 成功 JSON 必须包含：
  - `updated`（bool）
  - `profile`（同上字段）

**`scripts/status.py`：**

- 成功 JSON 必须包含：
  - `profile_id`（string）
  - `level`（int）
  - `xp_total`（int）
  - `level_xp_anchor`（int）
  - `next_level`（int|null）
  - `next_level_xp`（int|null）
  - `xp_to_next_level`（int|null）
  - `progress_mode`（string）
  - `level_change_policy`（string）

### 每次回复的 skill 工作流

1. 检查 profile 是否存在；若不存在，询问用户初始等级并运行 `init_profile.py`。
2. 按当前等级 rubric 与输出约束撰写回复正文（中英混合）。
3. 把正文通过 stdin 交给 `earn_xp.py` 结算，更新 DB 并拿到 XP 结果。
4. 若 `progress_mode=always`，追加一行进度摘要。
5. 若 `progress_mode=levelup` 且本次 `leveled_up=true`，追加一行进度摘要和升级提示。
6. 输出最终回复。

## 测试与验证（v1）

- 用以下脚本验证 skill 目录结构与 SKILL frontmatter：
  - `~/.codex/skills/.system/skill-creator/scripts/quick_validate.py <skill-folder>`
- 本地 smoke test：
  - init profile
  - earn XP（含/不含 code blocks）
  - 验证新词奖励与 stopwords/缩写排除
  - 验证在阈值处升级
- 对话式手工测试：
  - L1/L3/L5 的混合输出效果
  - 确认 code blocks 完全不受影响
  - 确认技术英文术语被保留
