<!-- Current entry: the latest shared project control page identified under “R4 定向读取入口” below, plus its current unique handoff. Read both once before task-specific documents; older Drive MASTER mirrors are historical. -->

## 首章正式接续（2027-01-02）
每次先核共享总控和唯一最新交接手册；经独立红队通过的正式源码优先于旧仓库 HEAD。截至本次同步，v73 `09dc87716f3434b2b138e27a03c7cbe1ac07d8f66b3246da452b3c2aeb4a6daa` 为 SOURCE/OFFLINE PASS，861 文件。最新精简交接标题 AMFT-CH01-Handoff-v73-09dc8771.md；通过已授权的共享总控及私有项目目录获取 v72 完整七卷救援索引、全部原始资源与 v73 精确增量（不得更改分享权限）。恢复 v72 861 文件，按清单验证全部 SHA，再应用 v73 增量；冷恢复与回滚均为 861 文件，验证所有清单及 186/80 源/交付依赖。旧 Library 链非必需；旧 v70 及历史增量仅留证据，不作为当前执行入口。保留 v70 独立原根/延伸校正；v71 圆形台座/塔藤首版，v72 门体石边柔化与藤蔓源色，v73 上半塔身环绕藤蔓几何均独立通过其范围内源/离线审核。真实 UE5.9/原生材质视觉、RX580 性能、正式角色及 Win64 交付仍 HOLD。云C1、草叶法线、WL01小鸟候选不直接纳正式；不重复重做已审核的河床/断桥及其他功能。统一单整合岗，五开发代理加一独立红队，不等待 Codex，额度按实际授权；先核剧本和最新交接，无冲突后推进其他章节。正式 Windows 入口 Build-And-Run.cmd → Start-FormalK.ps1 → Review-K.ps1；原 Grove/F 仅明确开发准备，不混用历史源。旧雪松/薄荷模型及其旧衣装、骨架、权重均废止，不导入不复用。仅使用最新用户已批准的 Cedar.fbx/Mint.fbx 原始参考与可用源，实际 UV、皮肤/贴图、重拓扑/LOD、绑定、动画及原生验证尚未通过；正式角色门禁仍 STOP。草地在保留当前材质、地形、分布、道路、美术与交互基线下，按最新交接的同路线实测诊断优先修复最重两项（双人脚步延迟复位与叶片光照/风）；原生和帧时间未实测不得宣称。必要资产或证据无权访问则标 BLOCKED，不重造或猜测。

# R4 当前专项（2026-12-29）
Codex 本轮仅构建正式场景，禁止从零制作独立模型（含程序化树木）；允许地形生成、现有模块组合、材质、PCG、LOD、碰撞。优先复用 FirstLight V4 与 CC0 源包，主动寻找免费可商用且允许 AI 处理的资源。缺件登记，不阻塞。旧植物自建模规范暂停。旧衣装道具废止。角色须按上述最新批准的原始源与新正式门禁执行；旧模型及历史衣装不得复用，不因原始源批准而宣称 FINAL。共享 MASTER 为现行入口，历史仅作证据。

## 开源工具选型
按需读取 docs/ASSET-INDEX.md 的 AMFT-OPEN-TOOLS V1.0；优先离线资产工具，不替换UE原生系统。

## AMFT-PCG-TERRAIN V1.0
环境任务按需读取正式规范 https://drive.google.com/file/d/1b-Y3QwNx68JpVont9FjVSZK2YNuockky/view 。确定性PCG、编辑器预生成、运行时流送；保护正式地形与剧情地标。共享MASTER已读同版不重复读取摘要。

## AMFT-WORLD-LOOP V1.0 — 2026-12-29
世界观为球形星球，局部平面物理；章节为同一世界的地理区域，统一云海连接，支持连续环球航行返回原地。禁止真实球体网格、径向重力及重建合格资产。采用周期坐标或区域邻接映射，保持地图与航向自洽；跨缝原子同步帆船、乘员、速度、镜头、网络、存档；双人分离独立流送，防重复实体及任务奖励。近云局部动态雾、中云分层网格、远云贴图、世界底部低成本云层材质，仅建可见大陆底部。复用现有地图，兼容World Partition/Level Streaming、HLOD、实例化及剔除，按航向预加载。取消世界外缘空气墙及显性传送，保留局部碰撞、救援和剧情门禁。按首章最新接续分工，由单一整合岗接受独立红审的增量，避免并发覆盖；先核HEAD与剧本，增量实现区域索引、循环坐标、云海、航行、存档及联机；第一章真实可玩优先。验收环球往返、高速跨缝、双人分离重连、存档、任务不重复、无镜头跳变及低配帧时间/显存/加载峰值。未实测不宣称性能提升。原剧本、美术、战斗及性能门禁保留；旧独立地图与外部硬边界要求废止。详见共享MASTER；不重复读取同版。


# R4 定向读取入口（2026-12-29）
每次恢复仅先读本 AGENTS.md、核对 HEAD，并查看共享总控最新 MASTER 状态一次：https://chatgpt.com/space/page_fb1132ce75448191a96cce507fcaf1fa 。正式规范目录：https://drive.google.com/drive/folders/1AqS6EpReNJ7pRVj7Fq4QAuskqvYL76qv 。按任务只读相关章节：ART-SPEC.md（吉卜力画面、塞尔达精度）、DEVELOPMENT.md（工程/角色/性能）、GAMEPLAY.md（基础玩法；战斗/UI只按已核实的 V2 https://drive.google.com/file/d/1l0WiI8BY77b4v3BvtjNvuXGm94AEzQAk/view ，旧版不作为执行入口）、STORY.md（剧情）、环境专项 AM-ENV-DRAGONVALLEY V1.0（共享总控同名章节或 Drive 文件 https://drive.google.com/open?id=1g9N6SJdpick2ZIy5oYhq6J2ynOjs6wMK，二选一）。剧情锁定时间优先，不强制昼夜循环。旧写实精度要求废止，史诗构图、低配和物理安全门禁保留。
仅在任务需要时读取仓库 docs/COORDINATION-STATE.md、docs/ASSET-INDEX.md、docs/A_Moon_for_Two_Master.md、docs/characters/Character-Technical-Spec.md（历史技术基线，外观先核最新批准参考）或专项记录；它们是工作镜像/历史证据，不覆盖最新正式规范。已有相同版本不重复读取；子代理只接收相关段落、版本和验收条件。不可访问必要规范则标 BLOCKED，不猜测。保留正式剧本、玩法、角色参考及原始资产。

## Mandatory rules
- Actual commercial game production; no throwaway demos.
- Keep `main` stable; use assigned work branches. Preserve originals; no destructive overwrites.
- Do not generate, render, attach, embed, or send images, screenshots, illustrations, or visual mockups unless the user explicitly asks for image output. Default to text, code, Markdown, logs and project files. Internal QA renders stay internal unless requested.
- No greybox, procedural primitive assembly, or generated images as substitutes for approved production character sculpts.
- Follow `docs/characters/Character-Technical-Spec.md` and approved references for Cedar/Mint and modular clothing, hair, props.
- AM63-04 authoring/CI is pinned to Blender 4.3.2 unless compatibility is explicitly tested. User's local Blender 5.3 does not authorize upgrading source assets/CI.
- Local Blender MCP + OpenAI Secure MCP Tunnel was cancelled 2026-12-27. Do not install/configure it or incur API, VPS, tunnel, Business or other costs without explicit approval.
- Codex Cloud cannot be assumed to access the user's local Windows files/GUI. Do not claim it can.
- Never claim tests/builds/imports/UE5 validation without real logs/artifacts. Offline checks are not UE5 validation.
- Report commit, changed paths, actual tests, failures, unverified items and next owner.

- Project binary assets are staged in the private Google Drive folder: https://drive.google.com/drive/folders/1HgLv5FQXkgB30CoTkeEo6lYzlC1O84wC. Use the Google Drive connector only if it is available and authorized in the current Codex environment. A folder URL does not grant access. Never change sharing to public; if the connector is unavailable, report the access blocker and continue only with verified repository assets.


Environment references: ACTIVE R2 https://drive.google.com/file/d/1r1-UNe8hJJx3dm-lgTIWKLxonKcHtH1W/view supersedes old chapter images, especially the rejected Crimson Sea gate. Read the current chapter-specific index in `docs/ASSET-INDEX.md` only for non-conflicting asset evidence; load only relevant originals. First chapter DawnGarden references take priority. Images are art references, not finished game assets. Codex Drive access remains independently unverified.


## Art direction precedence — 2026-12-28
All current scene reference images in docs/ASSET-INDEX.md are scene/layout/composition references only, not visual art style targets. Follow Ghibli animation-film art direction and Zelda BOTW/TOTK modeling/rendering precision, cinematic composition and low-spec performance. Do not copy reference-image rendering style or change narrative. Integrate the new chapter 1 observatory per script.


## AM-ENV-DRAGONVALLEY V1.0 (2026-12-29)
Before environment work, read AM-ENV-DRAGONVALLEY once from either authorized source listed above. Apply stylized natural terrain, layered vistas, vegetation, water, lighting and safe cooperative traversal to the existing game; preserve approved story, art baseline and low-spec gates. Follow the current chapter-one assignment above; a single integrator accepts independently reviewed isolated increments. Reuse licensed assets, verify actual engine results, and do not replace the game with a demo. If the private specification is inaccessible, mark BLOCKED rather than inventing requirements.
