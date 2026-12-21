#!/usr/bin/env python3
"""fountain.py — 剧本交付稿 Markdown ↔ Fountain 双向转换。

用途：与任何支持 Fountain 行业标准的编辑器（Scripta、Final Draft、Arc Studio 等）互通——
  - md → fountain：把按 script-format-spec.md 产出的交付稿导出为 .fountain，
    可直接导入 Scripta 等编辑器继续协作写作；
  - fountain → md：把用户在编辑器里写/改完的 .fountain 导入为标准交付稿格式，
    可直接交给 drama-pipeline 的机核/盲评 agent。

映射规则（md → fountain）：
  - 片头《剧本名》        → Title: 页（Title: 剧本名 / Credit: 海外短剧 / Notes: 备用名）
  - 「故事梗概：」+ 散文   → Notes: 字段段（梗概随稿保留）
  - 集名（第X集 [集题]）   → 段落标题 ## 第一集 集题（Fountain section）
  - 场景头（N-N … 内/外）  → 强制场景行 .N-N 地点 时间 内/外
  - 人物：行              → 注释段 [[人物：…]]
  - △动作行              → 普通动作行（去 △ 前缀，Fountain 动作无前缀）
  - 对白（角色名（情绪）：台词）→ @角色名 / （情绪） / 台词 三行
  - 人物小传节（… #定位）  → 注释段 [[人物小传：…]]（Fountain 无对应块，保真为注释）

反向（fountain → md）按同一映射逆推；场景头若无 N-N 编号前缀则保留原文
（编号可由验证者/编排器补齐）。标题页 Title/Notes 还原为片头与备用名。

已知有损边界：md 的加粗强调、fountain 的强调/下划线语法互不转换；双栏元素不支持。

用法：
  python fountain.py <file> [-o out]        # 按扩展名自动判向（.md→.fountain，.fountain→.md）
  python fountain.py <file> --to fountain   # 强制方向
退出码：0 成功；2 用法/IO 错误。
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

EP_RE = re.compile(r"^(第[一二三四五六七八九十百]+集)(?:\s+(.+))?$")
SCENE_RE = re.compile(r"^(\d+-\d+)\s+(.+)$")
DIALOG_RE = re.compile(r"^([^：]{1,12})：(.+)$")
DIALOG_EMO_RE = re.compile(r"^([^（(]{1,10})[（(]([^）)]{1,12})[）)]：(.+)$")
CUE_RE = re.compile(r"^@(.+)$")
PAREN_RE = re.compile(r"^[（(]([^）)]{1,20})[）)]$")
SECTION_RE = re.compile(r"^#{1,3}\s*(第[一二三四五六七八九十百]+集(?:\s+.+)?)$")


# ---------------------------------------------------------------- md → fountain
def md_to_fountain(text: str) -> str:
    out: list[str] = []
    title_page: list[str] = []
    body: list[str] = []
    in_synopsis = False
    synopsis: list[str] = []
    state = "head"  # head → synopsis → bio → script

    for raw in text.splitlines():
        s = raw.strip()
        if not s:
            continue
        s = re.sub(r"^#{1,6}\s*", "", s)  # 交付稿不应有 md 标记，兜底剥离
        if s == "海外短剧：":
            continue
        m = re.match(r"^《(.+?)》$", s)
        if m and state == "head":
            title_page.append("Title: " + m.group(1))
            title_page.append("Credit: 海外短剧")
            state = "head"
            continue
        if s.startswith("备用名："):
            title_page.append("Notes: " + s)
            continue
        if s == "故事梗概：":
            state = "synopsis"
            continue
        if s == "人物小传：":
            in_synopsis = False
            state = "bio"
            continue
        if s == "正文":
            state = "script"
            continue
        if state == "synopsis":
            synopsis.append(s)
            continue
        if state == "bio":
            # 人物小传整段保真为 Fountain 注释
            body.append(f"[[人物小传 / {s}]]")
            continue
        # ---- script 体 ----
        m = EP_RE.match(s)
        if m:
            t = m.group(1) + (" " + m.group(2) if m.group(2) else "")
            body.append("")
            body.append("## " + t)
            continue
        m = SCENE_RE.match(s)
        if m:
            body.append("")
            body.append("." + s)
            continue
        if s.startswith("人物："):
            body.append("[[" + s + "]]")
            continue
        if s.startswith("△"):
            body.append(s[1:].strip())
            continue
        m = DIALOG_EMO_RE.match(s)
        if m:
            body.append("@" + m.group(1))
            body.append("(" + m.group(2) + ")")
            body.append(m.group(3))
            continue
        m = DIALOG_RE.match(s)
        if m:
            body.append("@" + m.group(1))
            body.append(m.group(2))
            continue
        body.append(s)

    if synopsis:
        title_page.append("Notes: 故事梗概 / " + " ".join(synopsis)[:400])
    out.extend(title_page)
    out.append("")
    out.extend(body)
    # 压缩连续空行
    compact: list[str] = []
    for ln in out:
        if ln == "" and (not compact or compact[-1] == ""):
            continue
        compact.append(ln)
    return "\n".join(compact).strip() + "\n"


# ---------------------------------------------------------------- fountain → md
def fountain_to_md(text: str) -> str:
    lines = text.splitlines()
    # 标题页：首个空行前含 "Key:" 的行
    title: dict[str, str] = {}
    idx = 0
    while idx < len(lines):
        ln = lines[idx].strip()
        if ln == "":
            idx += 1
            break
        m = re.match(r"^([A-Za-z ]+):\s*(.*)$", ln)
        if m:
            title[m.group(1).strip()] = m.group(2).strip()
        else:
            break
        idx += 1

    md: list[str] = []
    md.append("海外短剧：")
    md.append("《" + title.get("Title", "未命名") + "》")
    if title.get("Notes", "").startswith("备用名"):
        md.append(title["Notes"])
    md.append("")

    cur_synopsis = title.get("Notes", "")
    if cur_synopsis.startswith("故事梗概"):
        md.append("故事梗概：")
        md.append(cur_synopsis.split("/", 1)[-1].strip())
        md.append("")

    cue: str | None = None
    emo: str | None = None
    scene_no = 0

    for raw in lines[idx:]:
        s = raw.strip()
        if not s:
            continue
        m = SECTION_RE.match(s)
        if m:
            md.append(m.group(1))
            continue
        if s.startswith("."):
            head = s[1:].strip()
            if SCENE_RE.match(head):
                md.append(head)
            else:
                scene_no += 1
                md.append(f"{scene_no}-{scene_no} {head}（编号待编排器核对）")
            continue
        if s.startswith("[[") and s.endswith("]]"):
            inner = s[2:-2]
            if inner.startswith("人物小传"):
                md.append(inner)
                md.append("")
            elif inner.startswith("人物："):
                md.append(inner)
            else:
                md.append("△" + inner)
            continue
        m = CUE_RE.match(s)
        if m:
            cue = m.group(1)
            continue
        m = PAREN_RE.match(s)
        if m and cue:
            emo = m.group(1)
            continue
        if cue:
            line = f"{cue}（{emo}）：{s}" if emo else f"{cue}：{s}"
            md.append(line)
            cue, emo = None, None
            continue
        md.append("△" + s)
    return "\n".join(md) + "\n"


def main() -> int:
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        return 2
    src = Path(args[0])
    if not src.exists():
        print(f"ERROR: 文件不存在 {src}")
        return 2
    direction = None
    if "--to" in args:
        direction = args[args.index("--to") + 1]
    else:
        direction = "fountain" if src.suffix.lower() == ".md" else "md"
    text = src.read_text(encoding="utf-8")
    if direction == "fountain":
        out_text = md_to_fountain(text)
        default = src.with_suffix(".fountain")
    else:
        out_text = fountain_to_md(text)
        default = src.with_name(src.stem + "-converted.md")
    out = default
    if "-o" in args:
        out = Path(args[args.index("-o") + 1])
    out.write_text(out_text, encoding="utf-8")
    print(f"OK ({direction}): {out}  {len(out_text)} chars")
    return 0


if __name__ == "__main__":
    sys.exit(main())
