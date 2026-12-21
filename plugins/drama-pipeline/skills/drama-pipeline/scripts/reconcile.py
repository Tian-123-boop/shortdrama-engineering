#!/usr/bin/env python3
"""drama-pipeline 机械质检脚本（辅助层）。

对剧本交付稿/机核修复稿执行可程序化的机械检查，结果作为验证者 agent 的辅助抽检——
不替代六项对账 agent（语义级核查仍由验证者执行，见 pattern-bank-access.md §〇）。

检查项：
  1. deliverables  交付件齐套（剧本/台账/beat sheet/fact-checklist/预检等章节存在性）
  2. pb_quota      Pattern Bank 配额（Logic Atom ≤3、BeatCard 涉及剧 ≤2、每条有落点标注）
  3. conflicts     台账 conflicts 为空
  4. patch_residue 补丁残留（patch original 引文行若在活文出现，提示残留嫌疑）
  5. purity        交付稿纯净度与集名规范（仅对交付稿文件自动触发）：禁 QA 章节混入、
                   禁英文标号（E1/S1/EP）、集名须为「第X集」（汉语数字，可带集题）、
                   须有场景头（N-N 地点 时间 内/外）、△ 动作行

用法：
  python reconcile.py <script.md> [--report out.json] [--strict-deliverables]
退出码：0 = 全过；1 = 存在 FAIL；2 = 用法/IO 错误。
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

PB_MARK = re.compile(r"〔PB:\s*([A-Za-z0-9\-_.]+?)\s*→\s*([^〕]+)〕")
SECTION_KEYS = {
    "script": ("剧本", "正文", "E1", "第一集"),
    "bio": ("九问", "小传"),
    "characters": ("人物表", "人物小传"),
    "beatsheet": ("beat", "拍", "节拍"),
    "ledger": ("知识状态", "四格台账", "台账"),
    "factcheck": ("fact-checklist", "事实核对", "逐域"),
    "selfcheck": ("最可能被判硬伤", "预检"),
}
ATOM_PAT = re.compile(r"^(T-[A-Z]{2}-[A-Z]\d+|LA-G\d+-\d+|G\d+-LA?\d+)$", re.I)


def read(p: Path) -> str:
    return p.read_text(encoding="utf-8")


def check_deliverables(text: str, strict: bool) -> dict:
    missing = [k for k, keys in SECTION_KEYS.items() if not any(s in text for s in keys)]
    if strict:
        return {"check": "deliverables", "status": "PASS" if not missing else "FAIL",
                "missing_sections": missing}
    # 非严格：剧本与台账、预检是硬要求，其余仅提示
    hard = [k for k in ("script", "ledger", "selfcheck") if k in missing]
    return {"check": "deliverables", "status": "PASS" if not hard else "FAIL",
            "missing_hard_sections": hard, "missing_soft_sections": [m for m in missing if m not in hard]}


def check_pb_quota(text: str) -> dict:
    marks = PB_MARK.findall(text)
    atoms, dramas = [], set()
    bad = 0
    for raw, _target in marks:
        # 跳过交付件中引用的格式模板占位符（如〔PB: id → 拍号〕）
        if raw.strip().lower() in ("id", "id → 拍号"):
            continue
        # 斜杠连写 id（如 T-SW-L16/G015-b1）拆分后逐个归类
        for ident in [s.strip() for s in raw.split("/") if s.strip()]:
            if ATOM_PAT.match(ident):
                atoms.append(ident)
            else:
                m = re.match(r"(G\d+)", ident, re.I)
                if m:
                    dramas.add(m.group(1).lower())
                else:
                    bad += 1
    uniq_atoms = sorted(set(atoms))
    fail = []
    if len(uniq_atoms) > 3:
        fail.append(f"Logic Atom 超配额：{len(uniq_atoms)} > 3")
    if len(dramas) > 2:
        fail.append(f"BeatCard 剧 超配额：{len(dramas)} > 2")
    if bad:
        fail.append(f"{bad} 处 PB 标注 id 无法归类（疑似无落点/格式错）")
    return {"check": "pb_quota", "status": "PASS" if not fail else "FAIL",
            "atoms": uniq_atoms, "dramas": sorted(dramas), "marks_total": len(marks), "fails": fail}


def check_conflicts(text: str) -> dict:
    hits = []
    for line in text.splitlines():
        s = line.strip()
        if re.search(r"conflicts", s, re.I) and re.search(r"非空|非 []|conflicts[:：]\s*\[", s, re.I):
            inner = re.search(r"conflicts[:：]?\s*\[([^\]]*)\]", s, re.I)
            if inner and inner.group(1).strip():
                hits.append(s)
    return {"check": "conflicts", "status": "PASS" if not hits else "FAIL", "hits": hits}


def extract_original_lines(text: str) -> list[str]:
    """提取 patch 记录中 original 块的行（patch-format v1：original: | 缩进块）。"""
    lines = text.splitlines()
    out, in_orig = [], False
    orig_indent = 0
    for i, ln in enumerate(lines):
        if re.match(r"^\s*original\s*:\s*[|>]", ln):
            in_orig = True
            orig_indent = len(ln) - len(ln.lstrip())
            continue
        if in_orig:
            if ln.strip() == "" :
                continue
            cur_indent = len(ln) - len(ln.lstrip())
            if cur_indent <= orig_indent:
                in_orig = False
                continue
            s = ln.strip()
            if len(s) >= 10:
                out.append(s)
    return out


def extract_patch_blocks(text: str) -> tuple[list[str], list[str], str]:
    """返回（各 patch 记录内 original 块的行，revised 块的行，剔除补丁块后的活文）。"""
    live_parts, orig_lines, revised_lines = [], [], []
    lines = text.splitlines()
    in_block, block_is_patch, block_buf, field = False, False, [], None
    orig_ind, rev_ind = 0, 0
    for ln in lines:
        if ln.strip().startswith("```"):
            if not in_block:
                in_block, block_is_patch, block_buf, field = True, False, [], None
                continue
            else:
                if block_is_patch:
                    o, r = extract_orig_revised("\n".join(block_buf))
                    orig_lines.extend(o)
                    revised_lines.extend(r)
                else:
                    live_parts.append("\n".join(block_buf))
                in_block = False
                continue
        if in_block:
            if "patch_id" in ln or re.search(r"^\s*(original|revised|reason|side_effects)\s*:", ln):
                block_is_patch = True
            block_buf.append(ln)
        else:
            live_parts.append(ln)
    if in_block and block_is_patch:
        o, r = extract_orig_revised("\n".join(block_buf))
        orig_lines.extend(o)
        revised_lines.extend(r)
    elif in_block:
        live_parts.append("\n".join(block_buf))
    return orig_lines, revised_lines, "\n".join(live_parts)


def extract_orig_revised(block_text: str) -> tuple[list[str], list[str]]:
    """从单个补丁记录文本中提取 original/revised 缩进块行。"""
    lines = block_text.splitlines()
    out = {"original": [], "revised": []}
    cur, ind = None, 0
    for ln in lines:
        m = re.match(r"^\s*(original|revised)\s*:\s*[|>]", ln)
        if m:
            cur = m.group(1)
            ind = len(ln) - len(ln.lstrip())
            continue
        if cur:
            if ln.strip() == "":
                continue
            ci = len(ln) - len(ln.lstrip())
            if ci <= ind:
                cur = None
                continue
            s = ln.strip()
            if len(s) >= 10:
                out[cur].append(s)
    return out["original"], out["revised"]


def check_patch_residue(text: str) -> dict:
    """original 行出现在活文中、且不在任何 revised 块中（非保留上下文）→ 活文残留。"""
    orig_lines, revised_lines, live = extract_patch_blocks(text)
    revised_set = set(revised_lines)
    suspects = []
    seen = set()
    for s in orig_lines:
        if s in seen or s in revised_set:
            continue
        seen.add(s)
        if s in live:
            suspects.append(s[:60])
    return {"check": "patch_residue", "status": "WARN" if suspects else "PASS",
            "note": "WARN 表示补丁 original 独有行仍存在于活文（已排除 revised 保留的上下文行），需验证者复核",
            "suspects": suspects[:10], "checked_lines": len(orig_lines)}


FORBIDDEN_QA_MARKERS = (
    "九问小传", "beat sheet", "四格台账", "fact-checklist", "技能使用记录",
    "最可能被判硬伤", "设定规则单源清单", "时间口径单源清单",
    "机核对账清单", "merge_check", "补丁落位", "patch_id", "〔PB:",
)
EN_LABEL_RE = re.compile(r"(?:^|\s)(E\d{1,3}|EP\d{1,3}|S\d{1,3}|SC\d{1,3})(?=$|\s|[《《（(：:，,。．.])")
EP_RE = re.compile(r"^#{0,3}\s*第[一二三四五六七八九十百]+集(?:\s+\S.*)?$")
SCENE_RE = re.compile(r"^#{0,3}\s*\d+-\d+\s+\S")


def is_deliverable(path: Path) -> bool:
    """按文件名自动判定是否为剧本交付稿（workbench/qa-log/score 不检查纯净度）。"""
    n = path.name.lower()
    return not any(k in n for k in ("workbench", "qa-log", "score", "report"))


def check_purity(text: str, path: Path) -> dict:
    """交付稿纯净度与集名规范（第 5 项检查）。非交付稿返回 N/A。"""
    if not is_deliverable(path):
        return {"check": "purity", "status": "N/A", "note": "非交付稿文件，跳过纯净度检查"}
    fails, warns = [], []
    # ① QA 内容混入
    hits = [m for m in FORBIDDEN_QA_MARKERS if m in text]
    if hits:
        fails.append(f"QA/工作后台内容混入交付稿：{hits}")
    # ② 英文标号（E1/S1/EP1/SC1 独立标号；剔除 markdown 标记后扫描）
    stripped = re.sub(r"^#{1,6}\s*", "", text, flags=re.M)
    label_hits = [m.group(1) for m in EN_LABEL_RE.finditer(stripped)]
    if label_hits:
        fails.append(f"英文标号残留：{sorted(set(label_hits))[:8]}")
    # ③ 集名规范：至少一个「第X集」行（可带集题）
    eps = [ln.strip() for ln in stripped.splitlines() if EP_RE.match(ln.strip())]
    if not eps:
        fails.append("未找到汉语集名行（第X集）")
    elif len(eps) < 3:
        warns.append(f"集名行仅 {len(eps)} 条（前三集完整稿应为 3）")
    # ④ 场景头与动作行
    scenes = [ln for ln in stripped.splitlines() if SCENE_RE.match(ln.strip())]
    if not scenes:
        fails.append("未找到场景头（N-N 地点 时间 内/外）")
    delta = [ln for ln in stripped.splitlines() if ln.strip().startswith("△")]
    if not delta:
        fails.append("未找到 △ 动作行")
    return {"check": "purity", "status": "FAIL" if fails else ("WARN" if warns else "PASS"),
            "episodes": eps[:6], "scene_headers": len(scenes), "action_lines": len(delta),
            "fails": fails, "warns": warns}


def main() -> int:
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        return 2
    path = Path(args[0])
    if not path.exists():
        print(f"ERROR: 文件不存在 {path}")
        return 2
    strict = "--strict-deliverables" in args
    report_path = None
    if "--report" in args:
        report_path = Path(args[args.index("--report") + 1])

    text = read(path)
    results = [
        check_deliverables(text, strict),
        check_pb_quota(text),
        check_conflicts(text),
        check_patch_residue(text),
        check_purity(text, path),
    ]
    # 交付稿：purity 生效，deliverables（工作后台齐套）不适用；工作后台/QA/评分文件：反之
    for r in results:
        if r["check"] == "deliverables" and is_deliverable(path):
            r["status"] = "N/A"
            r["note"] = "剧本交付稿不检查工作后台齐套（两文件制），本项跳过"
        if r["check"] == "pb_quota" and not is_deliverable(path) and r["status"] == "FAIL":
            r["status"] = "N/A"
            r.setdefault("note", "非交付稿文件，PB 配额仅对写手交付稿判定")
    failed = any(r["status"] == "FAIL" for r in results)
    summary = {
        "file": str(path),
        "overall": "FAIL" if failed else "PASS",
        "results": results,
    }
    out = json.dumps(summary, ensure_ascii=False, indent=2)
    print(out)
    if report_path:
        report_path.write_text(out, encoding="utf-8")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
