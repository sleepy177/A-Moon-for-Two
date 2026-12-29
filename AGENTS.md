## AMFT-PCG-TERRAIN V1.0
AMFT-PCG-TERRAIN V1.0（2026-12-29）正式执行：全大陆共享UE5.9原生PCG/Landscape Grass生态管线，编辑器预生成、运行时按需流送；按高度、坡度、湿度、地表材质、生态遮罩、道路/水体距离选择草花、乔灌木、蕨类、苔藓、岩石，采用多尺度噪声、群落采样、间距竞争、疏密及尺寸色差，禁止均匀撒点。稳定区域ID+种子+配置版本保证复现，跨流送边界无重复或断层。保护已有地形、手工资产、剧情地标、机关、出生点、道路、碰撞及安全落点；支持排除遮罩、人工覆盖、单区重生成、回滚。地形高度图/侵蚀/样条辅助仅用于缺失区域，不重建合格源。Asset First，使用合格授权模型而非程序几何冒充精模。近景完整模型与必要交互，中景ISM/HISM及LOD，远景简模/公告板，超远地表颜色贴图；统一材质风场，草花无独立Actor/无必要物理，按双人位置流送，兼容全球循环坐标。Codex先核HEAD及资产，P01审计→P02生态配置→P03地形遮罩→P04生成→P05避让→P06曦光花园正式地图副本→P07性能→P08跨大陆复用；Zoou并行资产/QA，禁止独立演示。验收确定性、接地、通行、碰撞、联机、存档、跨区、帧时间/显存/内存/Draw Call/生成及加载峰值；实际UE验证前不宣称通过。吉卜力美术、塞尔达精度、原剧本及低配门禁不变。 

## AMFT-WORLD-LOOP V1.0 — 2026-12-29
世界观为球形星球，局部平面物理；章节为同一世界的地理区域，统一云海连接，支持连续环球航行返回原地。禁止真实球体网格、径向重力及重建合格资产。采用周期坐标或区域邻接映射，保持地图与航向自洽；跨缝原子同步帆船、乘员、速度、镜头、网络、存档；双人分离独立流送，防重复实体及任务奖励。近云局部动态雾、中云分层网格、远云贴图、世界底部低成本云层材质，仅建可见大陆底部。复用现有地图，兼容World Partition/Level Streaming、HLOD、实例化及剔除，按航向预加载。取消世界外缘空气墙及显性传送，保留局部碰撞、救援和剧情门禁。Codex独占正式工程，Zoou并行资产及QA；先核HEAD与剧本，增量实现区域索引、循环坐标、云海、航行、存档及联机；第一章真实可玩优先。验收环球往返、高速跨缝、双人分离重连、存档、任务不重复、无镜头跳变及低配帧时间/显存/加载峰值。未实测不宣称性能提升。原剧本、美术、战斗及性能门禁保留；旧独立地图与外部硬边界要求废止。详见共享MASTER；不重复读取同版。

## R2 最新规范入口（2026-12-28）
完整规范通过已授权私有共享目录获取。每次启动/恢复/创建子代理按下方 R3 定向读取规则核验实际 HEAD 与相关规范版本；记录读取路径、版本/哈希、时间、任务ID。不可访问标 BLOCKED，不用旧冲突规范。R2 增补昼夜天气云海边界水体、HUD菜单、八项候选技能动作特效音效环境反馈、双人战斗验收。候选技能须核对剧本，不擅自改变正式设定。

## 现行开发架构
Codex GPT-6.3 Astra Persistent 为唯一主力工程开发窗口；Zoou（Dot）动态调度子代理并行其他任务；Instant 仅负责文档、协调及证据审查。旧五窗口固定分工及固定额度比例废止。保留历史交付证据，不作为当前分配。

# R3 定向读取入口（2026-12-29）
每次恢复仅先读本 AGENTS.md、核对 HEAD，并查看共享总控最新 MASTER 状态一次：https://chatgpt.com/space/page_fb1132ce75448191a96cce507fcaf1fa 。正式规范目录：https://drive.google.com/drive/folders/1AqS6EpReNJ7pRVj7Fq4QAuskqvYL76qv 。按任务只读相关章节：ART-SPEC.md（吉卜力画面、塞尔达精度）、DEVELOPMENT.md（工程/角色/性能）、GAMEPLAY.md（战斗/UI）、STORY.md（剧情）、环境专项 AM-ENV-DRAGONVALLEY V1.0（共享总控同名章节或 Drive 文件 https://drive.google.com/open?id=1g9N6SJdpick2ZIy5oYhq6J2ynOjs6wMK，二选一）。剧情锁定时间优先，不强制昼夜循环。旧写实精度要求废止，史诗构图、低配和物理安全门禁保留。
仅在任务需要时读取仓库 docs/COORDINATION-STATE.md、docs/ASSET-INDEX.md、docs/A_Moon_for_Two_Master.md、docs/characters/Character-Technical-Spec.md 或专项记录；它们是工作镜像/历史证据，不覆盖最新正式规范。已有相同版本不重复读取；子代理只接收相关段落、版本和验收条件。不可访问必要规范则标 BLOCKED，不猜测。保留正式剧本、玩法、角色参考及原始资产。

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
Before environment work, read AM-ENV-DRAGONVALLEY once from either authorized source listed above. Apply stylized natural terrain, layered vistas, vegetation, water, lighting and safe cooperative traversal to the existing game; preserve approved story, art baseline and low-spec gates. Codex owns final integration; Zoou supplies isolated increments. Reuse licensed assets, verify actual engine results, and do not replace the game with a demo. If the private specification is inaccessible, mark BLOCKED rather than inventing requirements.
