## 程序化植物生产
AMFT-PROC-PLANTS V1.0（2026-12-29）：视频作为全游戏程序化植物建模及森林优化技术参考，不作为美术风格参考。先复用合格树木资产；缺失树种采用 Blender Geometry Nodes/Python 离线生成曲线树干、渐细递归分枝、参数化叶形与树冠，稳定种子生成少量高质量变体，统一UV/PBR、风动权重、碰撞及LOD。近景完整枝叶，中景简化枝叶及实例化，远景烘焙 impostor/billboard；剔除不可见内部叶片，保护轮廓，避免透明过绘及LOD跳变。首批按生态需要选树、灌木、草花、蕨类及藤蔓；剧情古树人工精修。导入UE5.9后由现有AMFT-PCG-TERRAIN负责分布与双人流送，禁止逐树Actor及每帧重建。先在曦光花园正式地图副本验证接地、风动、碰撞、导航、跨区确定性、帧时间、显存及加载峰值，再跨大陆复用。视频帧率不作为本项目实测；保持吉卜力画面、塞尔达精度、RX580性能门禁。Codex整合，Zoou可并行离线资产。

## 开源工具选型
按需读取 docs/ASSET-INDEX.md 的 AMFT-OPEN-TOOLS V1.0；优先离线资产工具，不替换UE原生系统。

## AMFT-PCG-TERRAIN V1.0
环境任务按需读取正式规范 https://drive.google.com/file/d/1b-Y3QwNx68JpVont9FjVSZK2YNuockky/view 。确定性PCG、编辑器预生成、运行时流送；保护正式地形与剧情地标。共享MASTER已读同版不重复读取摘要。

## AMFT-WORLD-LOOP V1.0 — 2026-12-29
世界观为球形星球，局部平面物理；章节为同一世界的地理区域，统一云海连接，支持连续环球航行返回原地。禁止真实球体网格、径向重力及重建合格资产。采用周期坐标或区域邻接映射，保持地图与航向自洽；跨缝原子同步帆船、乘员、速度、镜头、网络、存档；双人分离独立流送，防重复实体及任务奖励。近云局部动态雾、中云分层网格、远云贴图、世界底部低成本云层材质，仅建可见大陆底部。复用现有地图，兼容World Partition/Level Streaming、HLOD、实例化及剔除，按航向预加载。取消世界外缘空气墙及显性传送，保留局部碰撞、救援和剧情门禁。Codex独占正式工程，Zoou并行资产及QA；先核HEAD与剧本，增量实现区域索引、循环坐标、云海、航行、存档及联机；第一章真实可玩优先。验收环球往返、高速跨缝、双人分离重连、存档、任务不重复、无镜头跳变及低配帧时间/显存/加载峰值。未实测不宣称性能提升。原剧本、美术、战斗及性能门禁保留；旧独立地图与外部硬边界要求废止。详见共享MASTER；不重复读取同版。


## 现行开发架构
Codex GPT-6.3 Astra Persistent 为唯一主力工程开发窗口；Zoou（Dot）动态调度子代理并行其他任务；Instant 仅负责文档、协调及证据审查。旧五窗口固定分工及固定额度比例废止。保留历史交付证据，不作为当前分配。

# R3 定向读取入口（2026-12-29）
每次恢复仅先读本 AGENTS.md、核对 HEAD，并查看共享总控最新 MASTER 状态一次：https://chatgpt.com/space/page_fb1132ce75448191a96cce507fcaf1fa 。正式规范目录：https://drive.google.com/drive/folders/1AqS6EpReNJ7pRVj7Fq4QAuskqvYL76qv 。按任务只读相关章节：ART-SPEC.md（吉卜力画面、塞尔达精度）、DEVELOPMENT.md（工程/角色/性能）、GAMEPLAY.md（基础玩法；战斗/UI只按已核实的 V2 https://drive.google.com/file/d/1l0WiI8BY77b4v3BvtjNvuXGm94AEzQAk/view ，旧版不作为执行入口）、STORY.md（剧情）、环境专项 AM-ENV-DRAGONVALLEY V1.0（共享总控同名章节或 Drive 文件 https://drive.google.com/open?id=1g9N6SJdpick2ZIy5oYhq6J2ynOjs6wMK，二选一）。剧情锁定时间优先，不强制昼夜循环。旧写实精度要求废止，史诗构图、低配和物理安全门禁保留。
仅在任务需要时读取仓库 docs/COORDINATION-STATE.md、docs/ASSET-INDEX.md、docs/A_Moon_for_Two_Master.md、docs/characters/Character-Technical-Spec.md（历史技术基线，外观先核最新批准参考）或专项记录；它们是工作镜像/历史证据，不覆盖最新正式规范。已有相同版本不重复读取；子代理只接收相关段落、版本和验收条件。不可访问必要规范则标 BLOCKED，不猜测。保留正式剧本、玩法、角色参考及原始资产。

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


Environment references: read the current chapter-specific index in `docs/ASSET-INDEX.md` before environment work; load only relevant originals. First chapter DawnGarden references take priority. Images are art references, not finished game assets. Codex Drive access remains independently unverified.


## Asset First — 2026-12-28
Use the reusable resource links in docs/ASSET-INDEX.md proactively for relevant tasks; download/import all suitable free commercially licensed assets as needed without per-item approval. Verify license, AI restrictions, compatibility and performance; record provenance. No paid purchases or unverified claims.


## Art direction precedence — 2026-12-28
All current scene reference images in docs/ASSET-INDEX.md are scene/layout/composition references only, not visual art style targets. Follow Ghibli animation-film art direction and Zelda BOTW/TOTK modeling/rendering precision, cinematic composition and low-spec performance. Do not copy reference-image rendering style or change narrative. Integrate the new chapter 1 observatory per script.


## AM-ENV-DRAGONVALLEY V1.0 (2026-12-29)
Before environment work, read AM-ENV-DRAGONVALLEY once from either authorized source listed above. Apply stylized natural terrain, layered vistas, vegetation, water, lighting and safe cooperative traversal to the existing game; preserve approved story, art baseline and low-spec gates. Codex owns final integration; Zoou supplies isolated increments. Reuse licensed assets, verify actual engine results, and do not replace the game with a demo. If the private specification is inaccessible, mark BLOCKED rather than inventing requirements.
