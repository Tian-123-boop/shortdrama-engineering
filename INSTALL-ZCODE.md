# ZCode 安装指引（INSTALL-ZCODE）

> 把本压缩包交给 ZCode 时，连同下面的指令一起发给它即可。

## 给 ZCode 的安装指令（直接粘贴）

```
请把压缩包 <zip 路径> 解压到临时目录，然后完成以下安装：
1. 读取 README.md 了解本插件是什么；
2. 把 plugins/drama-pipeline/skills/ 下的 6 个技能文件夹
   （drama-pipeline、film-pack-router、hero-journey-screenplay、
   story-craft、character-crafting、screenwriting-tools）
   复制到你的技能目录（按你自己的技能目录约定放置）；
3. 读取 plugins/drama-pipeline/agents/ 下四个团员定义
   （drama-writer / drama-verifier / drama-judge / drama-fixer），
   如果你的子智能体支持自定义配置，按你的格式录入这四个团员；
4. 安装完成后向我报告：装了哪些技能、技能目录位置、四个团员是否注册成功。
```

## 安装后验证

发一条测试指令：

```
用这条 logline 跑完整流水线出前三集剧本：
雨夜的城中村，维修工陆沉给黑中介的讨债队修好了他们的车，
却发现自己妹妹的名字出现在明天的强拆名单上。
语料路径：<你的 Pattern Bank 语料目录，没有可省略此行>
产物放到当前工作区的 runs\ 目录。
```

## 验收检查单

1. drama-pipeline 的 SKILL.md 被识别并触发（编排 SOP 生效，而不是普通聊天）；
2. 产物符合**两文件制**：`-script.md` 剧本交付稿（纯净）+ `-workbench.md` 工作后台；
3. 交付稿体例：汉语集名（第一集）、场景头 `1-1 地点 时间 内/外`、△ 动作行、对白 `角色名（情绪）：台词`；
4. **无「九问小传」混入交付稿**（它应出现在工作后台文件里）；
5. 机核与盲评由独立流程执行（不是同一个 agent 自说自话全包）；
6. 可选：用 Python 跑 `skills/drama-pipeline/scripts/reconcile.py <交付稿>` 应输出 purity PASS。

## 已知边界

- `marketplace.json` / `.claude-plugin/` 是 Claude Code 插件市场专用结构，ZCode 安装时忽略即可；
- `agents/` 四个团员定义是 Claude Code subagent 格式，ZCode 需按自己的子智能体格式转换（见安装指令第 3 步）；
- 语料库（Pattern Bank）不在包内：没有语料时流水线仍可跑（跳过检索），要完整体验请单独获取语料包并在指令中给出路径。
