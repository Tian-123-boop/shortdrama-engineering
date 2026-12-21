# 流水线状态文件模板（每 run 一份，编排器持续维护）

```markdown
# run: {{run_id}}（{{date}}）

## 输入
- logline: {{logline}}
- 题材层: {{depth|industrial|boundary}}（判定依据：…）
- 设定规则单源清单: {{触发/不触发}}（触发条件见 pattern-bank-access.md §六）

## 阶段进度
| 阶段 | 状态 | 产物 | 备注 |
|---|---|---|---|
| 写手 | pending/✅/打回 | runs/{{run_id}}/{{run_id}}-script.md | 字数/引用数 |
| 验证者 | pending/✅/重试n | …-script-fixed.md | 补丁数/失配数/PASS |
| 裁判 | pending/✅ | …-score.md | 总分/硬伤数/判定 |
| 修复 r2 | — | …-script-r2.md | 修复点数 |
| 复审 r2 | — | …-score-r2.md | 总分 |
| （循环至 PASS 或超限） | | | |
| — 阶段二（后段链，剧本 PASS 后） — | | | |
| 人物语言 | pending/✅/重试n | …-voice.md | 润色条数/三项质检 |
| 分镜表 | pending/✅/重试n | …-storyboard.md | 镜头数/时长/三项质检 |
| 机位调度 | pending/✅/重试n | …-blocking.md | 场次/机位数/三项质检 |
| 剪辑节奏 | pending/✅/重试n | …-edit.md | 节奏曲线/三项质检 |
| （可选）成片 | — | …-shots/ | ai-comic-drama-shot-maker |

## 分数轨迹
- r1: {{x.xx}}（{{hard_flaws}} 硬伤）
- r2: …

## 终态
- 判定: {{pass/revise/rewrite}}
- 结构化分数: （judge JSON，工业向分由编排器按 rubric v2.1 §2.3 回填）
- 遗留处方: （未合入的 Top 3 处方，登记位置）
```

维护纪律：
1. 每完成一段立即更新（阶段表 + 分数轨迹），不补记；
2. agent 重试、打回、超限事件全部留痕（备注列）；
3. 终态区未填满视为 run 未关闭，不得开始下一个 run 的汇总报告。
