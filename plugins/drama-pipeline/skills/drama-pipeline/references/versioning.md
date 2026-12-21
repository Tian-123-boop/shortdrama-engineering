# 迭代升级协议（v1）

> 适用：drama-pipeline 技能、film-pack-router 协议库、专家团插件的版本演进。核心原则：**每次升级必须可验证（锚点回归）、可追溯（CHANGELOG）、可兼容（工件不失效）**。

## 一、语义化版本（semver）

`MAJOR.MINOR.PATCH`，挂两层：**协议版本**（pattern-bank-access / rubric 等）与**插件版本**（plugin.json）。

| 级别 | 触发条件 | 验证义务 |
|---|---|---|
| **MAJOR**（x.0.0） | 评分语义变化（维度权重/锚点/硬伤定义）、对账项增删（六项对账变七项）、交付稿格式规范 breaking（如体例红线改写） | **锚点层 5 条全量重跑**（R01–R05），均值漂移 ≤±0.3 且每条判定不跨级（通过↔打回）才可发布；旧 run 工件标注「旧版本产物」 |
| **MINOR**（1.x.0） | 新增检查项（如 purity）、新 agent（如后段链）、新转换脚本（fountain.py）、协作模式 | 新增项的专项验证（正负用例各 ≥1）；现有锚点跑 1 条冒烟 |
| **PATCH**（1.0.x） | 措辞收紧、脚本 bugfix、文档勘误 | 受影响单例验证（如 cyber-peak 交付稿复查） |

## 二、升级触发器（什么时候该升级）

1. **实跑暴露协议盲区**（先例：B 线实跑暴露规则口径矛盾 → v3pb.2 设定规则单源清单；cyber-peak 暴露交付稿混入 → purity 检查 + 格式规范）——每个被机械检查/裁判抓到的失配模式，评估是否值得固化为新检查项；
2. **语料扩容后的校准**（如新增题材导致锚点漂移 → MINOR 调整检索协议）；
3. **宿主变化**（新宿主适配 → 插件层 MINOR）；
4. **用户反馈**（判分争议 ≥2 次同维 → 触发锚点复核）。

## 三、兼容矩阵

| 组件 | 版本来源 | 兼容规则 |
|---|---|---|
| 协议（pattern-bank-access/rubric） | 各自文头版本号 + 修订记录节 | MAJOR 升级时旧 run 工件不重解释；新 run 用新协议 |
| 语料 | corpus-manifest.json 的 corpus_version | 与插件版本解耦（见 corpus-expansion.md §四） |
| 工件格式（qa-log/score JSON/state.md） | scripts/score-schema.json 等 | MINOR 内新增字段可选；改必填字段 = MAJOR |
| 机械脚本（reconcile.py/fountain.py/md2docx.py） | 文件 docstring 版本行 | 脚本输出格式变化 = MINOR |

## 四、CHANGELOG 纪律

- 本技能根目录 `CHANGELOG.md` 逐版本登记：日期 / 版本号 / 级别 / 改动条目 / 验证证据（锚点漂移值或专项用例结果）；
- 无 CHANGELOG 条目的版本禁止发布（专家包 validate 应拦截——见 plugin.json version 与 CHANGELOG 顶部版本一致性）。

## 五、用户侧升级方式

1. WorkBuddy 专家包：重新注册（validate → register）后生效，历史 run 目录不受影响；
2. Claude Code/Codex 插件：`/plugin marketplace update`；
3. 升级后首跑建议：任选一条历史 logline 冒烟（对比上轮分数轨迹，异常漂移 >0.5 时报告）。
