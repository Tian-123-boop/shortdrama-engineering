# UPGRADE-TO-C.md — 从 B 方案（交接段）升级为 C 方案（总调度技能）

> 本文件是预留的升级说明。B 方案下本目录只有 INDEX.md + 本文件，不会被系统加载为技能。
> 执行以下步骤后，`film-pack-router` 将成为第 10 个可调用技能——全链路请求（"帮我从零做一支短片"）会由它主动编排 9 个成员技能接力。

## 升级步骤（约 10 分钟）

1. **新建 SKILL.md**：在本目录新建 `SKILL.md`，frontmatter 参考：
   ```yaml
   ---
   name: film-pack-router
   description: |
     影视创作整合包（9 技能）的总调度：当用户的请求覆盖多个生产环节
     （如"从故事到分镜""从剧本到成片""做个短剧项目"），或不确定该用哪个技能、
     需要按生产链编排接力时调用。
     不适用于：已明确聚焦单一环节的请求（直接路由到对应成员技能）。
     关键 trigger 词：全链路、从零到成片、完整短片/短剧项目、多环节、
     先写剧本再分镜、整个项目做下来。
   tags: [影视, 整合包, 总调度, 全链路]
   related_skills: [story-craft, hero-journey-screenplay, screenwriting-tools,
     character-crafting, blocking-staging, word-to-image-storyboard,
     shot-script-generator, film-language-grammar, blink-editing-advisor]
   ---
   ```
2. **正文**：把 `INDEX.md` 的「生产链路图」「交接协议」「最小交接物清单」三节粘贴为正文主体，并加一段执行流程：
   - 判定用户请求覆盖哪些环节 → 按链路图排顺序 → 逐环节调用成员技能（或提示用户切换）→ 每次交接按最小交接物清单核对。
3. **验证**：新会话中确认技能清单出现 `film-pack-router`；用一句全链路请求（"帮我从零做一支 60 秒短剧"）实测接力。
4. **可选**：如需 darwin 进化，按成员技能的 test-prompts.json 格式补一份总调度的测试集。

## 回退

删除本目录的 SKILL.md 即回到 B 方案；各成员技能的交接段不依赖 C 方案存在，无需改动。
