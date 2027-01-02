<!-- Current entry: the latest shared project control page identified under “R4 定向读取入口” below, plus its current unique handoff. Read both once before task-specific documents; older Drive MASTER mirrors are historical. -->

## 首章正式接续（2027-01-02）
每次先核共享总控和唯一最新交接手册；较新经独立红队验证的正式源码优先于本仓库旧HEAD。截至本次同步，865c9724d9ff7374930ec91f0bce5bb89aaf9331d6470836b8c1657614320063 为 SOURCE/OFFLINE PASS；唯一最新精简 v70 `libfile_670ef5922ca88191b50ec80d0eaa44e4`，按总控 f94f2 完整恢复母索引及13卷依次应用 a31c、22f5、f51b、42dc6e、471480b、822565e、968779ec、be1d4be8、865c9724 九个已红的最终增量，验证全部855文件哈希。50株独立木根延伸V2 delta `libfile_146bfe2b1aa88191bd79d7a878c60ec7`，独立红 `libfile_0677fda7cfe88191b0445555ef982936`；五种原材质低模闭体，共1100三角，原173株/519 probes不变，50新增碰撞源探针；49+50共99株曾>5cm间隙源校正，UE原生未验，不宣称全树无视觉问题。树根贴地V1 `libfile_bc774d781d348191b92a4642d14c281b`、V2B `libfile_1a9253f67a448191869db01db3997030`，独立红 `libfile_4d5993d3f0648191bce04780875f0739`、`libfile_9d54e4b668208191abbaf405312e9b99`。49株安全按真实坡面分别校正；此前50株风险现以独立木根延伸解决，不整批下沉，未选择的≤5cm株源不动。星章挂点V2增量 `libfile_13466dccc3fc8191b5bae5e25ba35b68`，独立红 `libfile_f70d52f771708191878e8766b04e5519`；云C1候选默认关闭，不纳正式、不称启航。河床R1增量 `libfile_8cbb5834ea0881919935b5e5bfb8fd9c`，独立红 `libfile_669ea16619bc8191b1831abf67271ff1`；前代G3断桥 `libfile_76ea8779df588191a5ce023d12d9ed74`，独立红 `libfile_eb10e32acab48191b4e28700a2c617d3`。R1真实材质源红通过，非原生画质；不重复重做河床渐变/断桥。G1/G2、草叶法线和WL01小鸟候选不得直接纳正式。若有更新，以真实最新证据为准。2027-01-02 01:35用户明确不等待Codex，Zoou协调五个开发代理和一独立红队，现有单一整合岗保序，Codex正常额度恢复后仅在明确无冲突时补充实际任务，不作为前置。不混用旧F、旧K或历史增量。独立 work/garden-flow 候选须与当前正式源比较，不直接覆盖。正式 Windows 入口为 Build-And-Run.cmd → Start-FormalK.ps1 → Review-K.ps1；原 Grove/F 仅用于明确开发准备，不能作为正式K启动。2027-01-02 11:16 用户明确废止旧雪松/薄荷角色模型，等待其重新提供人物设计；旧模型（包括此前名为 FINAL 的原文件）仅作历史保留，严禁导入、修订、替代或批准。五开发代理全部优先第一章地图/场景，一独立红队；新参考未获明确批准不得恢复角色制作。角色 Final 尚缺；未具备新批准角色及真实 UE5.9 环境则标 HOLD，不旁路门禁、不称实机/画质/可玩或 Win64 已过。必要源无权限则明确 BLOCKED，不重做已验成果。

# R4 当前专项（2026-12-29）
Codex 本轮仅构建正式场景，禁止从零制作独立模型（含程序化树木）；允许地形生成、现有模块组合、材质、PCG、LOD、碰撞。优先复用 FirstLight V4 与 CC0 源包，主动寻找免费可商用且允许 AI 处理的资源。缺件登记，不阻塞。旧植物自建模规范暂停。旧衣装道具废止。2026-12-30 最新指令：暂停全部人物、衣装、道具、肤色及绑定制作，保留原资产与待修要求；恢复须用户明确授权。共享 MASTER 为现行入口，历史仅作证据。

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
