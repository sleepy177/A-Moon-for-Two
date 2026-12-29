## R2 最新规范入口（2026-12-28）
完整规范通过已授权私有共享目录获取。每次启动/恢复/创建子代理先核验 AGENTS、ART-SPEC、GAMEPLAY、DEVELOPMENT 版本与实际 HEAD；记录读取路径、版本/哈希、时间、任务ID。不可访问标 BLOCKED，不用旧冲突规范。R2 增补昼夜天气云海边界水体、HUD菜单、八项候选技能动作特效音效环境反馈、双人战斗验收。候选技能须核对剧本，不擅自改变正式设定。

## 现行开发架构
Codex GPT-6.3 Astra Persistent 为唯一主力工程开发窗口；Zoou（Dot）动态调度子代理并行其他任务；Instant 仅负责文档、协调及证据审查。旧五窗口固定分工及固定额度比例废止。保留历史交付证据，不作为当前分配。

# 最新强制美术基线
吉卜力动画电影的手绘色彩、自然生命力、光影与幻想氛围为画面标准；塞尔达旷野之息/王国之泪为三维模型、道具、材质精度及实时渲染标准，达到相近效果即交付，不再追求照片级写实或电影特写级微观细节。天空之城参考浮岛云海、幽灵公主参考森林、哈尔参考浪漫建筑、千与千寻参考夜景。保持原创设计。
地形自然侵蚀与起伏，草花覆盖裸坡、道路岩岸自然过渡，桥石错缝苔藓，植被疏密变化、风场波动及局部交互；云海有体积与空气透视，昼夜连续，夜间可辨；水清浅深色渐变、流向反射波纹泡沫与必要物理交互，远景可用动画。建筑有可信结构和风化，不机械排列。角色保持批准三视图、比例、模块化服装道具、骨骼与动作；简洁五官发束、柔和皮肤、合理衣褶，无毛孔逐根毛发要求。道具轮廓清晰、结构可信，木石金属布皮材质可辨，适量磨损，交互物保握持/碰撞/动画接口。生物轮廓及动作自然；技能特效明确蓄力释放结束、形状方向时序可读，禁止满屏光污染；UI简洁，保原战斗机制及动态血条规范。风格化PBR、手绘纹理、柔和阴影、自然环境光，非强制描边。主角2–4K、普通角色1–2K、关键道具1–2K必要时4K、普通道具512–2K、建筑共享2–4K、植被共享512–2K，按屏幕占比调整，非硬下限。Asset First、Native First、合法复用、LOD/实例化/流送；不强制Nanite或光追，保低配门禁。实际UE正常游戏与剧情机位验收，达标停止精修，推进正式本体；不以灰模/生成图冒充成品。旧写实电影级画质要求、过度精度要求撤销；史诗构图与性能目标保留。现有剧本、玩法、角色参考、地图及物理安全门禁不变。

# A Moon for Two — Codex entry point

Before every task, read these files in order:
1. `docs/COORDINATION-STATE.md` — current status, active tasks, branch rules and latest handoffs.
2. `docs/ASSET-INDEX.md` — inventory of project files and their verified Codex availability.
3. `docs/A_Moon_for_Two_Master.md` — story, world, gameplay and broad production intent.
4. `docs/characters/Character-Technical-Spec.md` — authoritative character, PBR, rig, modularity and acceptance requirements.
5. The task-specific audit/spec referenced by the active task.

Canonical cross-window source: [A Moon for Two · 跨窗口开发同步](https://chatgpt.com/space/page_fb1132ce75448191a96cce507fcaf1fa). It is a ChatGPT Library/Space page and is not automatically injected into Codex. Use the repository documents as the Codex-visible mirror; if the page has a newer task/status, reconcile it into `docs/COORDINATION-STATE.md` before editing.

## Hard constraints
- Build the actual commercial game, not throwaway demos or unrelated prototypes.
- Preserve `main`; do not modify it unless explicitly authorized. Work only on the assigned isolated branch and paths.
- Never overwrite or delete source assets. Keep originals and create versioned working copies.
- Do not use greybox, procedural primitive assemblies, or generated images as substitutes for approved production character sculpts.
- **Image rule:** Do not generate, render, attach, embed, or send images/screenshots/illustrations unless the user explicitly asks for an image or image output. Default to text, code, Markdown, logs, and actual project files. A necessary automated render for internal validation must remain internal and must not be sent to the user unless requested.
- Character design is governed by `docs/characters/Character-Technical-Spec.md`, approved current references, and the latest user direction. Cedar and Mint clothing, hair, equipment and interactive prop parts must remain modular where required.
- Blender authoring version for AM63-04 assets is 4.3.2 unless a compatibility test explicitly approves a newer version. The user's separately installed Blender 5.3 is not permission to upgrade source assets or CI.
- Blender remote MCP / Secure MCP Tunnel was cancelled by the user on 2026-12-27. Do not install, configure, invoke, or incur costs for it. No API top-up, VPS, paid tunnel, or paid service without explicit approval.
- Codex web tasks run in cloud workspaces; do not claim access to the user's local Windows files or local Blender GUI. Use repository assets and cloud workflows only when the required binary inputs are actually present.
- Do not claim an audit/build/import/render/UE5 test passed without actual logs and artifacts. Offline validation is not UE5 validation.
- Keep work scoped, report exact commit, files changed, tests run, failures, unverified items and next owner.
- Do not use the user's ChatGPT five-hour or weekly quota as a substitute for Codex execution.

## Active branch
Current Blender pipeline work branch: `work/blender-pipeline`. Environment work branch: `work/world-environment`. Check live branch heads before relying on these names or SHAs.

- Project binary assets are staged in the private Google Drive folder: https://drive.google.com/drive/folders/1HgLv5FQXkgB30CoTkeEo6lYzlC1O84wC. Use the Google Drive connector only if it is available and authorized in the current Codex environment. A folder URL does not grant access. Never change sharing to public; if the connector is unavailable, report the access blocker and continue only with verified repository assets.


Environment reference update (2026-12-27, shared index v140): read the 20-image chapter-specific index in `docs/ASSET-INDEX.md` before environment work; load only relevant originals. First chapter DawnGarden references take priority. Images are art references, not finished game assets. Codex Drive access remains independently unverified.


## Asset First — 2026-12-28
Use the reusable resource links in docs/ASSET-INDEX.md proactively for relevant tasks; download/import all suitable free commercially licensed assets as needed without per-item approval. Verify license, AI restrictions, compatibility and performance; record provenance. No paid purchases or unverified claims.


## Art direction precedence — 2026-12-28
All 24 scene reference images in docs/ASSET-INDEX.md are scene/layout/composition references only, not visual art style targets. Follow the previously locked Zelda and other approved game references and formal art specification for visual style, cinematic quality and performance. Do not copy reference-image rendering style or change narrative. Integrate the new chapter 1 observatory per script.


## AM-ENV-DRAGONVALLEY V1.0 (2026-12-29)
Before environment work, read the authorized shared development master and its AM-ENV-DRAGONVALLEY section. Apply stylized natural terrain, layered vistas, vegetation, water, lighting and safe cooperative traversal to the existing game; preserve approved story, art baseline and low-spec gates. Codex owns final integration; Zoou supplies isolated increments. Reuse licensed assets, verify actual engine results, and do not replace the game with a demo. If the private specification is inaccessible, mark BLOCKED rather than inventing requirements.
