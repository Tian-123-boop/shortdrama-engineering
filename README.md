# Short Drama Engineering（短剧剧本工程）

> 从一句话 logline 到可拍摄的前三集：**写手创作 → 独立机核 → 盲评打分 → 处方修复** 四段闭环，通过线总分 ≥7.0（九维量表 v2.1）。另含**协作模式**：你在任何编辑器里写（Scripta / Final Draft / 记事本），agent 随叫随到做机核、盲评、修复与续写。

[English](#english) ｜ 中文为主

## 安装

### Claude Code（插件市场）

```bash
# 把本仓库发布为 GitHub 仓库后：
/plugin marketplace add <owner>/shortdrama-engineering
/plugin install drama-pipeline@shortdrama-engineering
```

### Claude Code（本地）

```bash
cp -r plugins/drama-pipeline ~/.claude/plugins/
# 或直接把 skills/ 下六个技能目录拷入 ~/.claude/skills/
```

### Codex（CLI / ChatGPT 桌面端）

```bash
codex plugin marketplace add <owner>/shortdrama-engineering
# Plugins → 选择 "Drama Pipeline" → Install
```

两边共用同一份 `skills/` 目录（agentskills.io 标准），不重复、不改写。

## 团队（Claude Code subagents）

| 成员 | Agent ID | 职责 |
|------|----------|------|
| 温笔耕 | drama-writer | 编剧：前三集 + 四格台账 + Pattern Bank 检索 |
| 甄核对 | drama-verifier | 连戏审计：六项对账机核 + 补丁修复 |
| 贾秉正 | drama-judge | 评审：九维盲评 + 硬伤清单 + 处方 |
| 傅完璧 | drama-fixer | 剧本医生：按处方最小侵入修复 |

主对话即监制（编排者）：按 `skills/drama-pipeline/SKILL.md` 的 SOP 派发团员、执行通过标准（≥7.0 PASS / 5.5–6.9 修复循环 ≤3 轮 / <5.5 打回）。

## 两种模式

1. **无人值守流水线**：一句话 logline 进 → 前三集交付稿（.md → .docx）+ 全套质检工件出。
2. **协作模式**：你在自己的编辑器里写，随时呼叫「机核一下」「盲评当前稿」「按处方修复」「导出 Fountain」。支持 Fountain 双向导入导出（`scripts/fountain.py`），与 Scripta / Final Draft 等编辑器互通。

## 语料库（Pattern Bank）

插件不附带语料库（约 18MB）。两种获取方式：
- 向作者索取语料包，解压后在对话中告知路径；
- 自建：按 `skills/drama-pipeline/references/corpus-expansion.md` 的入库 SOP 蒸馏你自己的对标剧。

无语料时流水线仍可运行（跳过检索），质量略降。

## 实证

20 条 logline 全量回归（家庭年代/重生系统/悬疑群像全题材）：**通过 20/20，均值 7.22**；硬伤密度较首跑下降 47%；单条最高 8.25。轨迹与评分报告见作者侧回归档案。

## 升级

遵循 semver（见 `skills/drama-pipeline/references/versioning.md`）：MAJOR 升级需锚点回归验证（±0.3 容差），MINOR/PATCH 逐级降验证强度。变更史见 `skills/drama-pipeline/CHANGELOG.md`。

---

## English

**Short Drama Engineering** — a QA-gated pipeline for vertical short-drama screenplays: a writer agent drafts the first three episodes from a one-sentence logline, an independent verifier runs a six-item ledger reconciliation, a blind judge scores it on a nine-dimension rubric, and a script doctor applies prescriptions — looping until the script passes a 7.0 threshold (validated on a 20-logline regression, 20/20 pass, mean 7.22).

**Collaboration mode**: write in any editor (Scripta, Final Draft, plain text), call the agents on demand for reconciliation, blind judging, prescription-based fixing or continuation. Fountain import/export included.

Install via Claude Code plugin marketplace or copy `skills/` into your skills directory. Skills follow the agentskills.io standard and work in Claude Code and Codex alike. The Pattern Bank corpus (~18MB) is not bundled; see `skills/drama-pipeline/references/corpus-expansion.md`.

## 许可 / License

- 技能与脚本：MIT（见 LICENSE）
- 来源书目与剧本中的引文不在 MIT 范围内，版权归原作者、译者和出版社（见 NOTICE）
