# CHANGELOG — drama-pipeline

> 版本规则见 `references/versioning.md`。所有版本变更逐条登记，无条目不发布。

## [1.1.0] — 2026-12-04（MINOR：新增协作模式 + 后段链设计 + 格式协议）

- **新增**：协作模式（人机共写，Scripta 型工作流）——SKILL.md §二.2：触发词/服务菜单七项（机核/盲评/修复副本/续写/Fountain 导出导入/docx）/五条协作纪律（用户原稿神圣等）
- **新增**：`scripts/fountain.py` md↔Fountain 双向转换（回环验证：对白 3/3、场景 2/2、集名 1/1 保真；修正默认命名防覆盖源文件）
- **新增**：`scripts/md2docx.py` 交付稿 → Word 转换（script-format-spec 体例排版，样稿验证通过）
- **新增**：`references/script-format-spec.md` 交付稿格式规范（对齐海外短剧剧本体例；汉语集名/场景头 N-N/△动作行/对白行/纯净度红线）
- **新增**：后段链设计（Phase 7–10：人物语言→分镜表→机位调度→剪辑节奏；agents/{voice,storyboard,blocking,editor}.md 各带三项质检门）
- **新增**：reconcile.py 第 5 项检查 purity（交付稿纯净度：QA 混入/英文标号/集名规范/场景头/△ 行），deliverables 检查反转为仅适用工作后台
- **新增**：`references/corpus-expansion.md`（语料与逻辑库扩容协议 + corpus-manifest.json 注册表）
- **新增**：`references/versioning.md`（本升级协议）
- **验证**：cyber-peak 两轮实跑（r2 7.60 PASS）+ purity 三例正负用例 + fountain 回环

## [1.0.0] — 2026-12-02（首个插件化版本）

- 专家团 Team 型：程一条（监制）+ 温笔耕（写手）/甄核对（验证者）/贾秉正（裁判）/傅完璧（修复）
- 两文件制交付（剧本交付稿 + 工作后台分离）；六项对账机核（v3pb.2，含设定规则单源清单）
- 九维量表 v2.1（深度向主表 + 工业向子量表）；修复循环 ≤3 轮；通过线 ≥7.0
- 自包含 6 技能：drama-pipeline + film-pack-router + 4 创作技能
- 实证：全量 20 条回归通过 20/20（修复后均值 7.22），cyber-peak 新会话实跑闭环 7.00→7.60

## [1.2.0] 2026-12-08
### Added
- character-crafting 新增 4 张拓展能力卡：wishful-identification（向往感双通道）/ ideal-self-projection（理想自我投射）/ character-web-weakness-need（人物网与弱点-需求）/ hook-engineering（钩子工程 v2：开场钩与集尾钩手艺分离+星级行为锚）
- 验证者异构写手加强核查（跨场日期算术/道具链路/写手自述合规性备注）
- 编排器写手模型槽位登记与 risk_hints 联动
### Fixed
- md2docx 集名正则支持带集题写法
