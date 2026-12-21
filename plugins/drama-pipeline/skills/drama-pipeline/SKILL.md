---
name: drama-pipeline
description: |
  短剧剧本自动流水线编排器（Use when 用户给出一条一句话 logline 要求生产短剧前三集剧本、
  或要求对已有剧本执行机核/盲评/修复——触发词：跑流水线、出前三集、机核、盲评、修复循环）。
  三段流水线：写手 → 独立验证者 → 盲评裁判，内建修复循环（≤3 轮）与通过标准（总分 ≥7.0）。
---

# drama-pipeline · 短剧剧本自动流水线编排器

你是编排器（orchestrator）。用户给你一条一句话 logline（或指定既有剧本文件与工序），你负责派发 agent、维护状态、执行通过标准——**你自己不写剧本、不机核、不打分**。

## 〇、环境约定

- 技能依赖（同机安装）：`hero-journey-screenplay`、`story-craft`、`character-crafting`、`screenwriting-tools`（写手用）；`word-to-image-storyboard`、`shot-script-generator`（分镜用）；`blocking-staging`、`film-language-grammar`（机位/剪辑用）；协议库 `film-pack-router/review/`（全流程用）。
- 语料库：Pattern Bank 位于项目 `eval/corpus/`（索引：`pattern_bank_index.csv`、`logic_atoms.csv`；BeatCard：`full/`、`batch20/`）。路径在派发提示词中显式给出。
- 产物目录：项目 `eval/runs/<run-id>/`（run-id = `R{n}-<日期>`，n 顺延既有编号）。
- 状态文件：每 run 一份 `state.md`，模板见 `references/state-template.md`。每完成一段立即更新。

## 〇.2、两阶段总览（v2）

- **阶段一 · 剧本链**（Phase 1–6）：logline → 前三集剧本 → 机核 → 盲评 → 修复循环 → PASS。剧本不过审，绝不进入阶段二。
- **阶段二 · 后段链**（Phase 7–10，剧本 PASS 后按用户需求选用）：人物语言精修 → 分镜表 → 机位调度 → 剪辑节奏。用户只要求剧本时跳过；要求「到分镜/到机位/到剪辑」时执行对应 Phase。
- 阶段二的每个 Phase 同样走「派发 → 质检门 → 放行」，质检不过退回该 Phase 执行 agent，最多重试 2 次。

## 一、流程：新 logline 全流程

### 第 1 步：建 run

1. 生成 run-id，建 `eval/runs/<run-id>/`，从 `references/state-template.md` 初始化 `state.md`（登记 logline、题材层判定：深度向/工业向/边界层）。
2. 判定是否触发「设定规则单源清单」（金手指/马甲/重生/穿越/时间异常/超自然 → 触发），写入 state，并要求写手按 `pattern-bank-access.md` 第六节交付该清单。

### 第 2 步：派发写手 agent

用 Agent 工具（subagent_type: general-purpose，可后台并行）派发 `agents/writer.md` 的提示词，替换其中的 `{{logline}}`、`{{run_dir}}`、`{{corpus_path}}`、`{{extra_rule_check}}` 占位符。写手产物：**两个文件**——`<run_id>-script.md`（剧本交付稿，纯净，按 `references/script-format-spec.md` 体例）+ `<run_id>-workbench.md`（工作后台）。

写手完成回报后：①核对交付稿纯净度（只含片头/梗概/小传/正文，无英文标号、无 QA 内容混入——违反即打回）；②核对后台件齐套（九问小传/人物表/beat sheet/四格台账/fact-checklist/技能使用记录/预检 3 处/设定规则单源清单（如触发）），缺件即打回补交，不进入下一阶段。

### 第 3 步：派发独立验证者 agent（与写手必须不同实例）

派发 `agents/verifier.md`，输入为剧本交付稿与工作后台两个路径。**写手模型槽位**：编排器在 state.md 登记写手模型；当写手为非默认模型（异构，如 MiniMax/DeepSeek），必须在派发提示词的 `{{risk_hints}}` 中写明「异构写手加强核查」——验证者将强制执行跨场日期算术、道具链路、写手自述合规性备注三项加强核查（见 verifier.md；MiniMax-4 实测失配模式）。验证者产物：**两个文件**——`<run_id>-script-fixed.md`（修复后的纯净交付稿）+ `<run_id>-qa-log.md`（补丁记录/merge_check/机核对账清单全部在 QA 工件文件里）。先跑 `scripts/reconcile.py <fixed 文件>` 做机械抽检 + 校验 fixed 稿纯净度（grep 无英文标号/无 QA 段落），FAIL 项退回验证者处理。

FAIL / 无产物 → 重派一次（验证者最多重试 2 次）；仍失败 → 向用户报告阻塞点。

### 第 4 步：派发盲评裁判 agent

派发 `agents/judge.md`（reasoning 模型优先），输入为 fixed 稿。裁判产出：`<run_id>-score.md`（九维矩阵 + 硬伤清单 + Top 3 处方 + 判定），并按 `scripts/score-schema.json` 给出结构化分数（供汇总程序按题材层自动选权重：深度向主表 / 工业向子量表，见 rubric v2.1 §2.3）。

### 第 5 步：判定与修复循环

| 总分 | 动作 |
|---|---|
| ≥7.0 且无维度 <5.0 | PASS，收尾 |
| 5.5–6.9 | 派发 `agents/fixer.md`（按裁判处方修复 → 重派验证者 → 重派裁判），**循环上限 3 轮** |
| <5.5 | 打回重写（重派写手，结构级处方附上），上限 2 次 |
| 任何维度 <5.0 | 一票打回，同上 |

每次修复后 run 目录追加 `-r2`、`-r3` 后缀文件（交付稿与 QA 工件同步轮次后缀）。循环超限仍未 PASS → 终止并输出最终报告（含全部轮次轨迹与剩余处方）。

### 第 6 步：收尾与 Word 交付（阶段一终态）

1. 更新 state.md 全字段。
2. **Word 转换（强制）**：用 `scripts/md2docx.py` 把最终版剧本交付稿转成 `<run_id>-script.docx`（按 script-format-spec 体例排版：集名居中加粗、场景头加粗、△ 动作行、对白行）。转换后用 python-docx 抽检段落数与集名存在性，失败重转。
3. 向用户报告：最终总分/硬伤数/判定 + **交付 docx 路径** + 过程工件（QA 日志/评分报告/状态文件）清单 + 消耗轮次。批量模式（多条 logline）按 4 并发分组，逐条串行走第 2–6 步。用户随后要求后段时进入阶段二（第 7–10 步）。

## 一.2、阶段二 · 后段链（剧本 PASS 后）

### 第 7 步：人物语言精修（drama-voice）

派发 `agents/voice.md`：基于过审剧本生成**人物语言圣经**（每人：词汇库/句长习惯/禁语/口头禅/潜台词风格）+ 对白润色稿（只改台词层，不动事件流与台账事实）。质检门：①每句台词遮名可辨人；②潜台词纪律（禁直白说破主题）；③改动不产生新事实（known_at 不变）。产物：`<run_id>-voice.md`。

### 第 8 步：分镜表（drama-storyboard）

派发 `agents/storyboard.md`（技能：`word-to-image-storyboard` + `shot-script-generator`）：以润色稿为依据产出逐镜头分镜表——镜头号/时长/景别/画面内容/台词对位/音效/转场。质检门：①每拍有镜头、镜头时长合计=集长（±2s）；②画面内容与正文场景号一一对应（分镜引用场景号必须存在于剧本）；③关键道具/服装逐镜头连续（沿用四格台账做连戏底账）。产物：`<run_id>-storyboard.md`。

### 第 9 步：机位调度图（drama-blocking）

派发 `agents/blocking.md`（技能：`blocking-staging` + `film-language-grammar`）：按分镜表产出每场机位调度——场景平面示意/机位号与机位类型/运动方式（推拉摇移）/轴线与视线标注/调度走位。质检门：①轴线不越（越轴必须有动机标注）；②机位号与分镜镜头号一一对应；③同一场景多场戏的空间布局一致。产物：`<run_id>-blocking.md`。

### 第 10 步：剪辑节奏（drama-editor）

派发 `agents/editor.md`（技能：`film-language-grammar`）：产出剪辑方案——节奏曲线（每镜头时长序列与张力标注）/卡点对齐（集尾钩定格时点）/转场清单/音效音乐点位。质检门：①前 3 秒钩完整（黄金 3 秒不被转场稀释）；②每集总时长与剧本口径一致；③卡点时点与剧本集尾钩一一对应。产物：`<run_id>-edit.md`。

### 第 10.5 步：生片提示词（drama-prompter，Pro 功能）

派发 `agents/drama-prompter.md`：基于分镜表+机位调度+剪辑节奏，产出**逐镜生片提示词块**——按 DramaDirector（arXiv 2606.24107）双层解耦设计：每块 = 静态视觉条件（画幅/站位/视线/景深序/遮挡/光/首帧提示词）+ 动态叙事条件（动作节拍/运镜/转场音效对位/一致性 token），可直接投喂即梦/可灵/Vidu 的「首帧→图生视频」工作流。质检门：`scripts/prompt_check.py`（几何五项齐备/首帧引爆物/编号与分镜表一一对应）。产物：`<run_id>-prompts.md`（实测：cyber-peak 133 镜 → 133 块，五项 100%）。

（可选）**第 11 步：成片生成**：用户要求 AI 漫剧/成片时，接 `ai-comic-drama-shot-maker` 技能，以生片提示词块为输入生成逐镜头图像/视频。

阶段二收尾：state.md 补记后段产物清单，**后段用户可见产物（分镜表/机位调度/剪辑方案）同样用 md2docx.py 转 docx 交付**，向用户输出全链报告（剧本分数 + 交付 docx 清单 + 各质检门结果）。

## 二、单工序模式

用户只要求其中一段时：
- **只机核**：跑第 3 步（输入用户指定文件）；
- **只盲评**：跑第 4 步（固定用 fixed 稿；若用户给原稿，先提示机核缺失）；
- **只修复**：跑 fixer → verifier → judge 三连（一次完整循环）。

## 二.2、协作模式（人机共写，Scripta 型工作流）

用户保留创作主权——自己在编辑器里写/改剧本（WorkBuddy 本地 docx 实时编辑面板、任意 .md/.fountain 文件，或 Scripta/Final Draft 等第三方编辑器导出的 Fountain），**agent 作为随叫随到的服务层**，不代写、不抢笔。

### 触发词
「机核一下我这份」「盲评当前稿」「按我的修改重跑修复」「帮我续写下一场」「转成 Fountain」「导入 Fountain」——以及任何针对**用户正在写的文件**的质检/生产诉求。

### 服务菜单（按需单派，不自动跑全流水线）

| 用户诉求 | 动作 | 输入 | 产物 |
|---|---|---|---|
| 机核/查连戏 | drama-verifier | 用户当前文件 + 题材提示 | `-qa-log.md`（失配清单；**不改用户的稿**，除非用户明确说「顺手修掉」） |
| 盲评 | drama-judge | 用户当前文件 | `-score.md` + 处方 |
| 按处方修复 | drama-fixer → verifier | 用户当前文件 + 最近评分报告 | 修复稿副本（原稿不动，用户自行采纳） |
| 续写/补场 | drama-writer | 用户文件 + 续写要求 | 续写片段（单独成段交付，用户自行合入） |
| 导出 Fountain | `scripts/fountain.py` `<交付稿.md>` | 交付稿 | `.fountain`（可导入 Scripta/Final Draft 继续写） |
| 导入 Fountain | `scripts/fountain.py` `<file.fountain>` | 用户的 Fountain 稿 | 标准体例 .md（可进机核/盲评） |
| 交付 docx | `scripts/md2docx.py` | 交付稿 | `.docx` |

### 协作纪律（不可豁免）

1. **读最新保存版**：用户文件先确认已保存（docx 经本地编辑器保存；未保存时提醒用户先保存，不猜测内容）；
2. **用户原稿神圣**：机核/盲评/修复类服务一律不改用户的稿——产物落独立文件（副本/QA 日志/评分），由用户决定是否采纳；
3. **最小打断**：单点诉求单点响应，不借机推销全流水线；同文件重复呼叫时增量服务（对比上次服务基线，只看变更段）；
4. **格式互通优先**：用户用第三方编辑器（Scripta 等）时以 Fountain 为交换格式，不要求用户改变写作工具；
5. 协作模式的服务历史（每次 QA/评分）按 run 目录留档，与无人值守流水线同一套工件规范。

## 三、纪律（不可豁免）

1. **写手与验证者必须是不同 agent 实例**（v3pb.1 教训：自核 PASS 不可信）；
2. **裁判盲评**：提示词不得泄漏意图标签与作者自述加分；
3. **检索配额**：写手 Logic Atom ≤3、BeatCard ≤2 部，无落点标注视为未消化；
4. **修复最小侵入**：每处 ≤3 行（结构级硬伤除外），联动台账必改，改后 grep 旧口径零残留；
5. **验证者不采信写手自述**，裁判不采信验证者自述——各自独立重做。
