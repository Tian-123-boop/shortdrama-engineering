# 语料与逻辑库扩容协议（v1）

> 适用：drama-pipeline 全体使用者。语料库（Pattern Bank）与逻辑库（Logic Atoms）**不随插件分发**，外置于用户指定路径；本协议定义它的目录结构、版本注册、入库 SOP 与检索纪律——**扩容不需要改插件，只需要按本协议追加语料**。

## 一、目录结构与版本注册

```
<语料根目录>/corpus/
├── corpus-manifest.json        ← 语料版本注册表（必配，见下）
├── pattern_bank_index.csv      ← BeatCard 索引（追加式）
├── logic_atoms.csv             ← Logic Atom 库（追加式）
├── full/  batch20/  …          ← 各批 BeatCard 正文
├── <源文本目录>/               ← 蒸馏用原始剧本文本（可选，运行时不读取）
├── beatcard-protocol.md        ← 蒸馏协议（新增剧入库的执行规范）
├── convert_corpus.py           ← 蒸馏转换脚本
└── 语料体检报告.md             ← 每批入库后的体检记录
```

**corpus-manifest.json**（入库/扩容时必须同步更新）：

```json
{
  "corpus_version": "2026.12.04",
  "drama_count": 30,
  "logic_atom_count": 840,
  "beatcard_count": 612,
  "batches": ["pilot", "batch20", "full", "novel112"],
  "atom_schema": ["lib", "gid", "logic_id", "condition", "source", "track", "deep_reason"],
  "beatcard_schema": ["lib", "gid", "beat_id", "ep", "beat_type", "hook_type", "k_tag", "track", "keywords", "summary", "unsure"],
  "notes": "扩容历史一句话记录"
}
```

规则：`corpus_version` 日期式递增；**schema 列只允许尾部追加，禁止重排/重命名**（写手 agent 的检索依赖列名）。

## 二、入库 SOP（新增一部剧）

1. **选剧**：对标题材与当前库缺口（优先补 track 空缺，如热度轨某类型条目单薄）；
2. **蒸馏**：按 `beatcard-protocol.md` 执行 → 产出该剧 BeatCard（`G{xxx}-beatcards.md`）+ Logic Atoms；
3. **登记**：向 `pattern_bank_index.csv` / `logic_atoms.csv` 尾部追加行（列结构不变，`lib` 字段标注批次名）；`gid` 全库唯一；
4. **体检**：跑语料体检（重复率/字段完整性/unsure 标记占比），更新 `语料体检报告.md`；
5. **抽查**：从新条目随机抽 3 条让写手 agent 做一次落点消化测试（能产出〔PB: id → 拍号〕即为合格）；
6. **注册**：更新 corpus-manifest.json（版本号、计数、notes）。

## 三、检索纪律（写手侧，扩容后不变）

- 配额恒定：Logic Atom ≤3 + BeatCard ≤2 部（`pattern-bank-access.md` §一）——**扩容不改配额**，防语料膨胀导致堆砌；
- 过滤路径：先按 `track`（深度轨优先）与 `keywords`/`k_tag` 圈定候选，再按 `summary` 人工确认相关性——检索质量靠索引三列的填写质量，**新增条目必须填全 keywords 与 summary**；
- 无落点标注视为未消化（引用记录中删除）。

## 四、扩容与插件解耦

- 语料升级**不触发插件版本变更**（两者版本独立，见 versioning.md 兼容矩阵）；
- 插件升级**不强制语料升级**；旧语料在新插件下继续可用（schema 尾部追加原则保证向后兼容）；
- 分发：语料单独打包（含 manifest），接收方解压到任意路径，在对话中告知路径即可。
