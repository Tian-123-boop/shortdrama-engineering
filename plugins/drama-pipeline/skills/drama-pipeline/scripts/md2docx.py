#!/usr/bin/env python3
"""md2docx.py — 剧本交付稿 Markdown → Word (.docx) 转换。

按 script-format-spec.md 体例排版（对齐海外短剧剧本 docx 样式）：
  - 集名（第一集/第二集…）：居中、加粗、字号加大
  - 「故事梗概：」「人物小传：」：加粗独立段
  - 人物小传节标题（中文名 英文名 #定位）：加粗
  - 场景头（1-1 地点 时间 内/外）：加粗
  - 「人物：」行：加粗「人物：」前缀
  - △ 动作行：普通段落
  - 对白行（角色名（情绪）：台词）：角色名加粗前缀

用法：python md2docx.py <script.md> [-o output.docx]
依赖：python-docx（pip install python-docx）
退出码：0 成功；2 用法/IO 错误。
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt

EP_RE = re.compile(r"^(第[一二三四五六七八九十百]+集)\s*$")
SCENE_RE = re.compile(r"^(\d+-\d+)\s+(.+)$")
BIO_HEAD_RE = re.compile(r"^(.+?)\s+(#.+)$")


def add_para(doc, text: str, *, bold_prefix: str | None = None, bold_all: bool = False,
             center: bool = False, size: int | None = None) -> None:
    p = doc.add_paragraph()
    if center:
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    if bold_prefix:
        r1 = p.add_run(bold_prefix)
        r1.bold = True
        p.add_run(text[len(bold_prefix):])
    else:
        r = p.add_run(text)
        r.bold = bold_all
    if size:
        for r in p.runs:
            r.font.size = Pt(size)
    return p


def convert(md_path: Path, out_path: Path) -> int:
    doc = Document()
    lines = md_path.read_text(encoding="utf-8").splitlines()
    in_code = False
    n_eps = 0
    for raw in lines:
        ln = raw.rstrip()
        if ln.strip().startswith("```"):
            in_code = not in_code
            continue
        if in_code or not ln.strip():
            continue
        s = ln.strip()
        # 剥离 markdown 标记（交付稿应已纯净，兜底处理）
        s = re.sub(r"^#{1,6}\s*", "", s)
        s = s.replace("**", "")
        if not s:
            continue
        # 独立标题组
        if s in ("海外短剧：", "故事梗概：", "人物小传：", "正文"):
            add_para(doc, s, bold_all=True)
            continue
        if EP_RE.match(s):
            n_eps += 1
            add_para(doc, s, bold_all=True, center=True, size=16)
            continue
        m = SCENE_RE.match(s)
        if m:
            add_para(doc, s, bold_all=True)
            continue
        if s.startswith("人物："):
            add_para(doc, s, bold_prefix="人物：")
            continue
        if s.startswith("△"):
            add_para(doc, s)
            continue
        if BIO_HEAD_RE.match(s) and "#" in s and len(s) < 40:
            add_para(doc, s, bold_all=True)
            continue
        # 对白行：角色名（情绪）：台词 → 角色名（情绪）加粗
        m = re.match(r"^([^：]{1,12})：(.+)$", s)
        if m and not s.startswith(("一句话梗概", "外表年龄", "人物性格", "备用名")):
            add_para(doc, s, bold_prefix=m.group(1) + "：")
            continue
        add_para(doc, s)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(out_path))
    print(f"OK: {out_path}  集数={n_eps}  段落={len(doc.paragraphs)}")
    return 0 if n_eps > 0 else 1


def main() -> int:
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        return 2
    src = Path(args[0])
    if not src.exists():
        print(f"ERROR: 文件不存在 {src}")
        return 2
    out = None
    if "-o" in args:
        out = Path(args[args.index("-o") + 1])
    else:
        out = src.with_suffix(".docx")
    return convert(src, out)


if __name__ == "__main__":
    sys.exit(main())
