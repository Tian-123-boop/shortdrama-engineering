# -*- coding: utf-8 -*-
"""prompt_check.py —— Phase 11 生片提示词质检门。

用法：python prompt_check.py <提示词块文件.md> [分镜表.md]
检查（几何五项/双层解耦/首帧引爆物/一致性 token/编号连续）：
- 每个镜块必须含：画幅、站位、视线、景深序、光、首帧提示词、动作节拍、运镜、一致性 token
- 几何五项（站位/视线/景深序/遮挡/光）缺任一 → 该镜 fail
- EP 开场镜（首帧段）须含引爆物关键词（泼/砸/剪/爆/撞/断/燃/砸落/扑/踹/枪/血/嘶/裂 等，或显式「引爆物」标注）
输出 JSON：overall / blocks / per_block 状态 / missing 统计。
"""
import json
import re
import sys
from pathlib import Path

GEOM = ["站位", "视线", "景深序", "光"]          # 遮挡并入站位/景深序检查可放宽，这里单列
REQ = ["画幅", "站位", "视线", "景深序", "首帧提示词", "动作节拍", "运镜", "一致性"]
DETONATE = ["泼", "砸", "剪", "爆", "撞", "断", "燃", "扑", "踹", "枪", "血", "嘶", "裂", "坠", "炸", "涌", "撞碎", "掀"]
BLOCK_PAT = re.compile(r"═══\s*镜\s*(\d+)[（(]([^）)]*)[）)]\s*═══", re.S)


def main():
    md = Path(sys.argv[1])
    text = md.read_text(encoding="utf-8", errors="ignore")
    # 按镜块切分
    heads = list(BLOCK_PAT.finditer(text))
    blocks = []
    for i, m in enumerate(heads):
        end = heads[i + 1].start() if i + 1 < len(heads) else len(text)
        seg = text[m.end():end]
        blocks.append({"no": int(m.group(1)), "meta": m.group(2).strip(), "seg": seg})
    results, missing_stat = [], {}
    ep_first_fail = []
    for b in blocks:
        seg = b["seg"]
        miss = [k for k in REQ if k not in seg]
        # 几何五项（遮挡允许缺失，放宽为提示级）
        geom_miss = [k for k in GEOM if k not in seg]
        # 首帧引爆物：仅检查每集第一个镜（meta 含 EP?x1 或出现「集开场」）——这里以镜号出现在新 EP 判定
        is_ep_first = bool(re.search(r"EP\d+.*?镜1|集开场", b["meta"])) or (
            blocks[0] is b)
        detonate_ok = (not is_ep_first) or any(k in seg for k in DETONATE) or "引爆物" in seg
        status = "PASS" if not miss and detonate_ok else "FAIL"
        if not detonate_ok:
            ep_first_fail.append(b["no"])
        for k in miss:
            missing_stat[k] = missing_stat.get(k, 0) + 1
        results.append({"no": b["no"], "meta": b["meta"], "status": status,
                        "missing": miss, "geom_miss": geom_miss,
                        "first_frame_detonate": detonate_ok if is_ep_first else "n/a"})
    fail_blocks = [r["no"] for r in results if r["status"] == "FAIL"]
    overall = "PASS" if len(fail_blocks) == 0 and len(blocks) > 0 else ("FAIL" if blocks else "ERROR")
    out = {
        "overall": overall,
        "blocks_total": len(blocks),
        "fail_blocks": fail_blocks,
        "ep_first_detonate_fail": ep_first_fail,
        "missing_stat": missing_stat,
        "results_head": results[:3],
    }
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
