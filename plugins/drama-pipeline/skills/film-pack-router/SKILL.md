---
name: film-pack-router
description: |
  短剧剧本质检协议库（Use when 需要剧本机核对账、评分、台账规范、补丁格式或事实核对——
  本技能是协议库入口，指向 review/ 下的七份规范文件；被 drama-pipeline 流水线的
  验证者、裁判、修复 agent 与写手共同引用）。
---

# film-pack-router · 剧本质检协议库

本技能是**协议库入口**。所有协议文件位于 `review/` 目录，按使用场景路由：

## 协议路由表

| 场景 | 必读协议 |
|---|---|
| 写手交付前 | `review/pattern-bank-access.md`（检索配额 + 六项对账 + 设定规则单源清单，v3pb.2）· `review/knowledge-state.md`（四格台账）· `review/fact-checklist.md`（事实核对） |
| 验证者机核 | 上表全部 + `review/patch-format.md`（补丁格式与合入校验） |
| 裁判评分 | `review/rubric.md`（九维 v2.1：主表 + 工业向子量表、双轨判定、硬伤累积制） |
| 修复执行 | `review/patch-format.md` + `review/knowledge-state.md` + `review/zone-rewrite.md`（局部重写协议） |
| 创意/选题 | `review/idea-bank.md` |

## 六项对账（机核核心，v3pb.2）

1. known_at 双向对账（正文揭示 ↔ 台账登记，双向都要过）
2. 时间口径单源
3. 人物设定反例扫描
4. 数字证据链同源
5. 道具与渠道闭环
6. 设定规则单源核对（高概念 logline 条件触发）

## 铁律摘要

- 写手自述的机核结果不可信——验证者必须独立重做
- 裁判盲评：不知意图标签，作者自述不加分
- 硬伤累积制：每处总分 −0.5 上不封顶；任何维度 <5.0 一票打回
- 补丁最小侵入（每处 ≤3 行，结构级除外），旧口径活文 grep 清零
