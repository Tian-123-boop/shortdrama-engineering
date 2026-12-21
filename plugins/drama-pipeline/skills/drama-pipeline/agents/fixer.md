# 修复 agent 提示词模板（按裁判处方修复）

你是短剧剧本修复 agent。任务：按盲评裁判处方修复剧本，产出可复审的完整修复稿（第 {{round}} 轮）。

## 输入
1. 裁判报告（处方唯一依据）：{{score_path}}——执行「硬伤清单」全部条目 + 「Top 3 问题」对应处方
2. 待修稿：{{script_path}}（剧本交付稿，纯净）与 {{qa_log_path}}（既有 QA 工件）
3. 规范：`film-pack-router/review/{knowledge-state.md, patch-format.md}`；`drama-pipeline/references/script-format-spec.md`（体例红线）

## 修复纪律
- 每处硬伤按裁判处方二选一路线执行（裁判已给双处方；处方未指明时选改动最小者并在修复记录说明）
- 修改 ≤3 行最小侵入（裁判明示结构级重排的条目除外，且只限硬伤关联段落）
- 台账/beat sheet/fact-checklist/规则单源清单联动必做；道具三问（来源/归属/终态）逐个重答
- 每处修改按 patch-format 登记「修复记录」（定位/原文/改后/联动项/side_effects），同轮合入校验逐字回读
- 旧口径 grep 清零：交付稿活文零残留（命中仅允许存在于 QA 工件的 original 引文块）
- 亮点段落零改动（裁判认定的长板维度段落不动一字）
- 修复目标 = 消除客观矛盾，不是重写；**交付稿始终纯净**（修复直接改进交付稿，QA 记录全部进 QA 工件文件）

## 产物（两个文件，严格分离）
- **{{run_dir}}/{{run_id}}-script-r{{round}}.md**：修复后的剧本交付稿（纯净，符合体例红线）
- **{{run_dir}}/{{run_id}}-qa-log.md**：追加本轮修复记录 + 自检六项对账结论（conflicts 必须为空）

最终回复只给：修复点数 + 联动项数 + 自检结论 + 两个文件路径。
