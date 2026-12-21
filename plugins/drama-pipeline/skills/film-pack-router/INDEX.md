# 影视创作整合包 — 总索引与交接协议 (film-pack INDEX)

> 本目录**暂不包含 SKILL.md**，因此不会被加载为可调用技能——这是 B 方案（交接段模式）的配套资料。
> 升级到 C 方案（总调度技能）时，按同目录 [UPGRADE-TO-C.md](./UPGRADE-TO-C.md) 操作，约 10 分钟。
> 版本：2026-11-26；成员 9 个（8 技能整合包 + hero-journey-screenplay 新并入）。

## 成员清单与链路位置

| # | 技能 | 链路层 | 一句话职责 |
|---|---|---|---|
| 1 | `story-craft` | ① 结构层（通用上游） | 三书合参：logline/三幕/节拍表/类型判定/短剧集划分 |
| 2 | `hero-journey-screenplay` | ① 结构层（神话侧上游+诊断器） | 英雄之旅八步骤/反派阴影外化/守护者导师/五节奏诊断/故事医生；**短剧 J 模块**（references/短剧映射.md）：八步骤×全季排布、卡点借步骤张力，与分支 K 工业层协同 |
| 3 | `screenwriting-tools` | ② 场景技法层 | 单场戏：目标障碍冲突/伏笔悬念/信息控制/对白 |
| 4 | `character-crafting` | ② 人物层 | 人物造活：小传/关系/幕后/反派配角/潜台词 |
| 5 | `blocking-staging` | ③ 调度层 | 走位与场面调度方案（文本） |
| 6 | `word-to-image-storyboard` | ④ 图稿层 | 机位平面图/画格/构图色彩 |
| 7 | `shot-script-generator` | ④ 镜头表层 | 镜号/景别/机位/时长/切频镜头表；竖屏短剧分镜 |
| 8 | `film-language-grammar` | ③④ 规则裁定层 | 轴线/三角形机位/运动匹配/连续性校验 |
| 9 | `blink-editing-advisor` | ⑤ 剪辑层 | 落刀点/眨眼理论/情绪优先/节奏诊断 |

## 生产链路图

```mermaid
graph LR
    U["用户点子 / 素材 / 事件"] --> SC
    subgraph STRUCT["结构层：二选一或互为第二意见"]
        SC["story-craft"]
        HJ["hero-journey-screenplay"]
    end
    SC --> SW["screenwriting-tools"]
    HJ --> SW
    SC --> CC["character-crafting"]
    HJ --> CC
    SW --> BS["blocking-staging"]
    CC --> BS
    BS --> FLG["film-language-grammar<br/>规则校验"]
    BS --> SS["shot-script-generator"]
    FLG --> SS
    SS --> W2I["word-to-image-storyboard<br/>画成图稿"]
    SS --> BE["blink-editing-advisor"]
    W2I --> BE
```

## 交接协议（每个技能 SKILL.md 末尾「交接与全链路」段的公共约定）

1. **上游输入**：技能激活后先问/检查是否已有上游交付物；有则按其格式承接，无则按本技能流程从头做。
2. **下游交接**：本技能产出完成后，**主动**向用户提示"是否进入下一环节（→ 某技能）"，并给出交接物清单。
3. **最小交接物**：下游技能能直接开工所需的最低限度产出（见下表），宁多勿少、附格式说明。
4. **冲突裁定**：结构层两技能诊断冲突时，以 story-craft 为主结构、hero-journey-screenplay 供内在弧与节奏修正，并向用户说明分歧。

## 最小交接物清单

| 交接 | 交接物 |
|---|---|
| 结构层 → 场景/人物层 | logline + 三幕 beat sheet + 场景列表（含每场价值转折） + 人物弧光表 |
| 结构层（英雄侧）→ 下游 | 九问人物小传 + 八步骤 beat sheet + 五节奏波形表 +（诊断模式）诊断报告 |
| 场景/人物层 → 调度层 | 定稿场景文本（含场景目标、人物动机、冲突走向） |
| 调度层 → 镜头表/图稿层 | 走位方案文本：每人起止位、移动节拍、谁挡谁、关键瞬间 |
| 镜头表层 → 图稿层/剪辑层 | 镜头表：镜号/景别/机位/角度/运动/时长/切频 |
| 剪辑层输出 | 剪辑决策清单：落刀点/节奏曲线/情绪优先级 |

## 评审系统（OSOD 步骤 1 产出，2026-11-28 定稿）

- [`review/rubric.md`](./review/rubric.md) — 九维带刻度评分卡 v2（深度轴=人物弧光20%+主题层次10%；硬伤累积制 −0.5/处上不封顶；0.5 步进+四级锚点+证据纪律）
- [`review/patch-format.md`](./review/patch-format.md) — 补丁式修订协议（禁整稿重写；两路评审→一致执行/冲突仲裁；≤3 轮）
- [`review/idea-bank.md`](./review/idea-bank.md) — 被删点子登记与终稿复活协议
- [`review/fact-checklist.md`](./review/fact-checklist.md) — 题材事实核对清单（婚姻/继承/劳动/刑事/年代/医疗，开笔前逐项核对，硬伤第一道闸；盲评新硬伤回填）
- [`review/zone-rewrite.md`](./review/zone-rewrite.md) — 分区重写协议（集内开场/中段/结尾三区独立审计+证据隔离+分区改写权；建议数量与分数硬挂钩）——OSOD 步骤 2 产出
- [`review/knowledge-state.md`](./review/knowledge-state.md) — 知识状态四格表（观众/角色/仍隐藏/新增证据逐场对账；conflicts 非空不得交付）——OSOD 步骤 3 产出
- 回归测试集：工作区 `eval/baseline/manifest.md`（5 条 logline，2026-11-28 基线锁定：7.60–7.90/均值 7.78，v1 量表）；rubric v2 下需先重评基线再对比。

## 升级到 C 方案（总调度技能）

见 [UPGRADE-TO-C.md](./UPGRADE-TO-C.md)。核心动作：在本目录新建 SKILL.md（frontmatter 触发条件＝全链路/多环节/从零到成片类请求），正文复用本 INDEX 的链路图与交接协议。B 方案的交接段与 C 方案兼容，无需回退。
