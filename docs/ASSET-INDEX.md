# ACTIVE R2 环境参考优先级（2026-12-30）
现行环境参考：[ACTIVE R2](https://drive.google.com/file/d/1r1-UNe8hJJx3dm-lgTIWKLxonKcHtH1W/view)。下文旧场景图片索引仅作历史证据；旧赤海门不得用于制作。其他资产索引仍按实际许可及验收状态使用。

## AMFT-OPEN-TOOLS V1.0（2026-12-29）
优先评估离线工具：FastNoise2 https://github.com/Auburn/FastNoise2 （确定性高度图、生态遮罩、云海密度；先用UE原生PCG，确有收益才引入）；Material Maker https://github.com/RodZill4/material-maker （生成岩石、植被、织物等PBR贴图，导出后导入UE）；meshoptimizer https://github.com/zeux/meshoptimizer （离线网格/LOD/glTF优化，保护蒙皮、Morph、UV、材质及碰撞）。原生PCG https://dev.epicgames.com/documentation/en-us/unreal-engine/procedural-content-generation-overview-for-unreal-engine ；Niagara https://dev.epicgames.com/documentation/en-us/unreal-engine/overview-of-niagara-effects-for-unreal-engine 。Effekseer https://github.com/effekseer/Effekseer 仅特效参考，Recast https://github.com/recastnavigation/recastnavigation 仅原生导航参考；Jolt、Terrain3D、Voxel Tools、ozz-animation、The Forge 不作为新增运行时依赖。保留Chaos、Landscape、原生导航、动画、RHI。先审计现有资产与工具，锁定版本/许可证及第三方资产条款，免费且兼容才复用；在隔离副本验证导入、视觉、联机与RX580性能，不覆盖原件、不强制Nanite、不新增付费依赖，不宣称未实测收益。Codex负责整合，Zoou可并行离线资产。

# 美术规范
以本分支 AGENTS.md 最新强制美术基线为准；冲突旧条款废止。

# A Moon for Two — Shared Asset Index

Updated: 2026-12-27
Purpose: single Codex-visible inventory of project files currently held in ChatGPT Library and their synchronization status.

## Access rule
This index is metadata, not a copy of the binary files. ChatGPT Library attachments do NOT automatically exist in Codex Cloud. A file is Codex-accessible only after it is committed to this repository, attached to a Codex task, or made available through an explicitly supported cloud input. Do not claim access based on this list alone.

## Authoritative character source candidates (verify before use)
| Library filename | Type | Size | Intended role | Sync status |
|---|---:|---:|---|---|
| 01_AM63-04_Work_Master.zip | ZIP | 19,611,230 B | AM63-04 editable work master | Library only; not yet staged |
| AM63-04.zip | ZIP | 19,611,230 B | Earlier/same-size AM63-04 archive; compare SHA-256 before treating as duplicate | Library only; not yet staged |
| AM2-character-source-handoff.zip | ZIP | 39,666,293 B | Character source handoff | Library only; not yet staged |
| Cedar.glb | GLB | 3,788,228 B | Cedar model reference | Library only; not yet staged |
| Mint.glb | GLB | 3,778,708 B | Mint model reference | Library only; not yet staged |
| Cedar_three_view.png | PNG | 558,319 B | Cedar approved view reference | Library only; not yet staged |
| Mint_three_view.png | PNG | 534,194 B | Mint approved view reference | Library only; not yet staged |
| Cedar_Zelda_Turnaround_4K_3840x2160.webp | WEBP | 77,282 B | Cedar turnaround reference | Library only; not yet staged |
| Mint_Zelda_Turnaround_4K_3840x2160.webp | WEBP | 72,514 B | Mint turnaround reference | Library only; not yet staged |
| Cedar_Zelda_Front_2048x2048.webp | WEBP | 58,990 B | Cedar front view | Library only; not yet staged |
| Cedar_Zelda_Side_2048x2048.webp | WEBP | 42,076 B | Cedar side view | Library only; not yet staged |
| Cedar_Zelda_Back_2048x2048.webp | WEBP | 53,154 B | Cedar back view | Library only; not yet staged |
| Mint_Zelda_Front_2048x2048.webp | WEBP | 56,470 B | Mint front view | Library only; not yet staged |
| Mint_Zelda_Side_2048x2048.webp | WEBP | 44,676 B | Mint side view | Library only; not yet staged |
| Mint_Zelda_Back_2048x2048.webp | WEBP | 51,802 B | Mint back view | Library only; not yet staged |
| 02_Body_4View_References.zip | ZIP | 7,746,560 B | Body reference set | Library only; not yet staged |
| 03_Outfit_4View_References.zip | ZIP | 15,430,210 B | Outfit reference set | Library only; not yet staged |
| 04_Props_and_Tripo_SingleViews.zip | ZIP | 16,168,414 B | Props and equipment references | Library only; not yet staged |
| 05_GLbs_and_Project_Docs.zip | ZIP | 2,241,175 B | GLB and project docs pack | Library only; not yet staged |

## Additional project packages
| Library filename | Type | Size | Sync status |
|---|---:|---:|---|
| A_Moon_for_Two_Codex_Upload_Pack.zip | ZIP | 66,802,462 B | Library only; inspect manifest before upload |
| A-Moon-for-Two-UE5-M1-Codex-01-Core-Geometry-Preparation.zip | ZIP | 121,422,907 B | Library only; not yet staged |
| A-Moon-for-Two-UE5-M1-Codex-02-Textures-Authoring.zip | ZIP | 140,195,965 B | Library only; not yet staged |
| A-Moon-for-Two-UE5-M1-Codex-03-Character.zip | ZIP | 82,248,513 B | Library only; not yet staged |
| A-Moon-for-Two-A5d-Portable-UE5-Source-private(1).zip | ZIP | 82,247,949 B | Library only; compare with M1-03 before use |
| A-Moon-for-Two-UE5-M1-Authoring-01-private(1).zip | ZIP | 28,970,731 B | Library only; inspect before upload |
| A-Moon-for-Two-UE5-M1-Textures-02-private(1).zip | ZIP | 32,839,848 B | Library only; inspect before upload |
| A-Moon-for-Two-UE5-M1-Textures-01-private(1).zip | ZIP | 78,384,080 B | Library only; inspect before upload |
| A-Moon-for-Two-UE5-M1-Preparation-01-private(1).zip | ZIP | 36,074,738 B | Library only; inspect before upload |
| A-Moon-for-Two-UE5-M1-Geometry-03-private(1).zip | ZIP | 21,347,111 B | Library only; inspect before upload |
| A-Moon-for-Two-UE5-M1-Geometry-02-private(1).zip | ZIP | 30,548,196 B | Library only; inspect before upload |
| A-Moon-for-Two-UE5-M1-Geometry-01-private(1).zip | ZIP | 32,455,177 B | Library only; inspect before upload |
| A-Moon-for-Two-UE5-M1-Core-01-private(1).zip | ZIP | 864,845 B | Library only; inspect before upload |
| A-Moon-for-Two-UE5-M1-Restore-private(1).json | JSON | 130,422 B | Library only; inspect before upload |
| A_Moon_for_Two_整合版_2026-12-27_清理修订.pdf | PDF | 302,869 B | Library only; verify against Markdown source |
| A_Moon_for_Two_Master.md | MD | 248,729 B | Library only; GitHub Master is the Codex working mirror |
| A Moon for Two — 最新剧本与角色设计 2026-12-27.pdf | PDF | 6,064,948 B | Library only; authoritative content must be mirrored as text/spec |

## Environment and level packages
| Library filename | Type | Size | Sync status |
|---|---:|---:|---|
| MoonEnv_UE5_Source_Integration_Delta.zip | ZIP | 65,323,979 B | Library only; not yet staged |
| MoonEnv_Claude_v1.zip | ZIP | 67,002,053 B | Library only; compare against Delta before selecting |
| MoonEnv_Expansion_v2_Builder.zip | ZIP | 9,241 B | Library only; inspect |
| Moon-AL01.zip | ZIP | 20,133 B | Library only; not yet staged |
| Moon-AL02.zip | ZIP | 12,835 B | Library only; not yet staged |
| Moon-SH01.zip | ZIP | 19,899 B | Library only; not yet staged |
| README_CN.md | MD | 2,517 B | Library only; check against repository docs |

## Synchronization policy
1. Keep `main` stable. Use assigned work branches only.
2. Never upload every archive blindly. First inspect archive contents, compare duplicate candidates by SHA-256, select authoritative versions, and preserve all originals.
3. Upload only required source inputs to a dedicated path such as `project_assets/source/` on the assigned branch. Keep large binary files out of Git history if the repository has no approved LFS/artifact-storage route; do not silently introduce paid storage.
4. For each staged asset record: original filename, selected version, SHA-256, byte size, destination path, commit SHA, and consuming task.
5. Keep obsolete/duplicate candidates marked as such; do not delete Library originals without explicit user approval.
6. Codex tasks must verify file existence and hash before processing. A manifest row alone is not proof of availability.

## Current blocker
The available GitHub write integration can create/update text files, but no supported binary upload path has been verified in this workflow. Consequently the files listed above remain Library-only until a supported, no-extra-cost binary transfer route is established. Do not claim full asset synchronization yet.

## Verified Google Drive staging area (2026-12-27)
Folder: https://drive.google.com/drive/folders/1HgLv5FQXkgB30CoTkeEo6lYzlC1O84wC
Codex must use the connected Google Drive app/connector to read this folder. A URL alone does not grant access. If Drive is not connected in the Codex environment, report that blocker; do not claim these binaries are available in the cloud workspace.

### Uploaded / already present in the folder
- `01_AM63-04_Work_Master.zip` — existing in Drive.
- `02_Body_4View_References.zip` — existing in Drive.
- `03_Outfit_4View_References.zip` — existing in Drive.
- `04_Props_and_Tripo_SingleViews.zip` — existing in Drive.
- `05_GLbs_and_Project_Docs.zip` — existing in Drive.
- `UE5-M1-Recovery/` — existing folder containing A5d portable UE5 source, M1 authoring, texture, preparation, geometry, core and restore packages.
- `Cedar.glb`, `Mint.glb` — uploaded.
- `Cedar_three_view.png`, `Mint_three_view.png` — uploaded.
- Cedar/Mint 4K turnaround WEBP and front/side/back WEBP references — uploaded.
- `Character-Technical-Spec.md` — uploaded.
- `A-Moon-for-Two-A3c-Character-Source-Private.zip` — uploaded.
- `Moon-Cedar-A13-OriginalFace-PBR-FinalR2-Private.zip` — uploaded.
- `Moon-Mint-A15-OriginalFace-TrueGroom-MotionFinal-Private.zip` — uploaded.
- `A-Moon-for-Two-Professional-Cedar-Mint-v21-Natural-private.zip` — uploaded.
- `A Moon for Two — 最新剧本与角色设计 2026-12-27.pdf` — uploaded.
- `A_Moon_for_Two_整合版_2026-12-27_清理修订.pdf` — uploaded.
- `AM63-04.zip` — uploaded as a separate preserved source candidate; do not assume duplicate without hash comparison.

### Transfer status
These items are verified present in the connected Google Drive folder. They are not Git repository blobs. Codex Cloud visibility is conditional on the Google Drive connector being connected and authorized in that Codex environment. Do not change Drive sharing to public. Do not upload all historical Library files blindly: the Library contains hundreds of versions and approximately 13.4 GB of project-named files, including duplicates, superseded checkpoints and rejected/blocked studies. Continue only after deduplication and selecting authoritative inputs; do not incur paid storage.


## Environment art references — 2026-12-27 (shared index v140)
20 new Drive originals; read only relevant chapter images. First chapter: DawnGarden Overview and BridgeMoon. Use for composition, terrain, lighting, architecture and atmosphere; not finished 3D assets. Preserve locked character and performance requirements. Drive access must be authorized and verified independently.
- [Bonus_SkyWhale.jpg](https://drive.google.com/file/d/1iQ90ZJ3Pd8ayRTihixzy6UKU-9uq04WV/view?usp=drivesdk)
- [Ch01_DawnGarden_BridgeMoon.jpg](https://drive.google.com/file/d/1vDixa4MIqWdhazhTqlKsloUcoVKc42dM/view?usp=drivesdk)
- [Ch01_DawnGarden_Overview.jpg](https://drive.google.com/file/d/1Vp01VD5dKQFVdfWKB_Sn6Pm9SooBsIE0/view?usp=drivesdk)
- 已废止：Ch02_CrimsonSeaGate.jpg；使用 ACTIVE R2。
- [Ch02_WhiteCliffsLighthouse.jpg](https://drive.google.com/file/d/10BpupBjIsmmhqWkz9l4urG137IX45JxR/view?usp=drivesdk)
- [Ch03_SilentIsland.jpg](https://drive.google.com/file/d/1gom7bka2VhnuUUb_PAg_lS5LQfptGEaw/view?usp=drivesdk)
- [Ch04_AmazonFloodedForest.jpg](https://drive.google.com/file/d/1o-lKze6KAg8JN3SN7gZ-WBcl_SZvig4i/view?usp=drivesdk)
- [Ch04_BaobabDryForest.jpg](https://drive.google.com/file/d/1HIwFEjTIf4M0q5Mdjce-2P_9_dH7lYPd/view?usp=drivesdk)
- [Ch04_InkScrollGallery.jpg](https://drive.google.com/file/d/1mPg3bU0iMCN9vB8G639_xANajiHUw4Bg/view?usp=drivesdk)
- [Ch05_BureaucracyHall.jpg](https://drive.google.com/file/d/1D9AWNmseAe-fqWg3Zrhd8yrvoXsKTuKM/view?usp=drivesdk)
- [Ch05_FoldedSkyCity.jpg](https://drive.google.com/file/d/1dVolgzr7uQuOgkevAmSCeDYSHzFowtsU/view?usp=drivesdk)
- [Ch06_SilverMirrorBazaar.jpg](https://drive.google.com/file/d/1zrKP9tO3m9a_iAJN6533M7Y8VXDVPjT1/view?usp=drivesdk)
- [Ch07_FrozenClockTower.jpg](https://drive.google.com/file/d/1K3TQJt2wFpXTPCfE5C7VBDa1uNDdaPpH/view?usp=drivesdk)
- [Ch07_GeothermalValley.jpg](https://drive.google.com/file/d/1sawfLxFnFbpCquZHExbUZx2dM17Nvqri/view?usp=drivesdk)
- [Ch08_ArchiveCity.jpg](https://drive.google.com/file/d/1yJ8kQpmehZq82f2onZaTGfNN46s0rgKi/view?usp=drivesdk)
- [Ch09_SeedsInBlizzard.jpg](https://drive.google.com/file/d/1gNzGRz5fKniF52hYNC7GTwFvfESPbEOw/view?usp=drivesdk)
- [Ch09_SeedVaultInterior.jpg](https://drive.google.com/file/d/1_P5hcwpMllIaLjs5FrtGGAXxtsz1NMt_/view?usp=drivesdk)
- [Ch10_MoonfallSummit.jpg](https://drive.google.com/file/d/1elORfZhtE3hc1Mkad-59ZMQxxT2yKj8u/view?usp=drivesdk)
- [Env_YosemiteValley.jpg](https://drive.google.com/file/d/1Yh4YPRJ4Rdhb13UzPCujyhenkJ299imZ/view?usp=drivesdk)
- [Memorial_TinMasksCorridor.jpg](https://drive.google.com/file/d/1PC31c-6rxQd5U-uOwPA91U_Sq_2TPeSx/view?usp=drivesdk)


## 免费可复用资源索引（2026-12-28）
Asset First：所有开发岗位及 Codex 在相关任务中主动检索、下载、导入并复用符合授权、风格、性能及兼容性要求的资产；不必逐项等待用户确认。禁止付费、未经授权的再分发、禁止AI处理的素材及无关批量导入。逐项记录来源、许可、版本、署名、修改及导入验证；未验证不得称已调用。优先第一章，按需读取，避免重复下载。
- 环境：[Stylized Nature Pack](https://www.fab.com/listings/b066de06-73b8-4fbe-b30c-468f5bcf7575)、[Stylized Forest Sample](https://www.fab.com/listings/3c1a31b6-e523-4a0f-97d0-26b0db69b6bc)、[Quaternius](https://quaternius.com/)、[Poly Haven Models](https://polyhaven.com/models)、[Sketchfab](https://sketchfab.com/)、[Kenney](https://kenney.nl/assets)、[Fab 免费 UE 素材](https://www.fab.com/search/channels/unreal-engine?is_free=1)
- 材质：[ambientCG](https://ambientcg.com/)、[Poly Haven Textures](https://polyhaven.com/textures)、[HDRI](https://polyhaven.com/hdris)、[CGBookcase](https://www.cgbookcase.com/)、[TextureCan](https://www.texturecan.com/)
- 动画：[Mixamo](https://www.mixamo.com/)、[CMU Motion Capture](http://mocap.cs.cmu.edu/)、[UE Game Animation Sample](https://dev.epicgames.com/documentation/en-us/unreal-engine/game-animation-sample-project-in-unreal-engine)、[Control Rig](https://dev.epicgames.com/documentation/en-us/unreal-engine/control-rig-in-unreal-engine)、[Lyra](https://dev.epicgames.com/documentation/en-us/unreal-engine/lyra-sample-game-in-unreal-engine)
- 环境技术：[UE Water](https://dev.epicgames.com/documentation/en-us/unreal-engine/water-system-in-unreal-engine)、[Niagara](https://dev.epicgames.com/documentation/en-us/unreal-engine/creating-visual-effects-in-niagara-for-unreal-engine)、[Fab 免费水体](https://www.fab.com/search/channels/unreal-engine?is_free=1&q=water)、[PCG](https://dev.epicgames.com/documentation/en-us/unreal-engine/procedural-content-generation-framework-in-unreal-engine)、[Sky Atmosphere](https://dev.epicgames.com/documentation/en-us/unreal-engine/sky-atmosphere-component-in-unreal-engine)
- 音频：[Sonniss](https://sonniss.com/gameaudiogdc/)、[Freesound](https://freesound.org/)、[OpenGameArt](https://opengameart.org/)、[Incompetech](https://incompetech.com/music/)、[Pixabay](https://pixabay.com/sound-effects/)
以上为候选来源，具体链接、免费状态、商业许可和 UE5.9 兼容性需执行时核实；不替换锁定角色设计。


## 场景参考补充（2026-12-28）
- [Ch04_ForestNoMonsters.jpg](https://drive.google.com/file/d/1B9kax_wfr7TP5FgSoKmR0M25w3ngdwi5/view?usp=drivesdk)
- [Ch01_DewTowerObservatory.jpg](https://drive.google.com/file/d/1OyRU24mutwZf1_7vf4r3VrjmY2bILjtR/view?usp=drivesdk)
- [Ch02_TransparentBridge.jpg](https://drive.google.com/file/d/1-z0C2UhGAdUvzh56lDjfHwkdVBP-dBmT/view?usp=drivesdk)
- [Ch03_OldManFerry.jpg](https://drive.google.com/file/d/16mgsNkDmKXNu81jwhrSLAhAGVNsmFurw/view?usp=drivesdk)
全部24张场景参考图仅用于场景内容、地貌、建筑布局、构图和叙事空间参考，不作为视觉美术风格标准。视觉美术继续以此前锁定的塞尔达等游戏参考及正式美术规范为准，保持统一风格、史诗电影级表现及性能门禁；不得照搬参考图画风或擅自修改剧情。第一章新增观测站按剧本整合。


### 2026-12-28 Asset First access and license verification (current)
- Private Codex Upload Drive folder was listable by the owner's authorized connector: 50 files and 1 subfolder, including AM63-04, the two structure-reference GLBs, reference ZIPs and previous recovery files. This does not prove the separate Codex workspace can download them. B05 editable source and the newest private game checkout remain unlocated; do not replace them with outdated or placeholder models.
- Prefer verified existing compliant project assets, then free CC0 source assets: [Poly Haven license](https://polyhaven.com/license), [ambientCG license](https://docs.ambientcg.com/license/). Fetch only what the current actual game task needs; record legal source, file/version/hash, license and import/test result.
- Both linked Fab listings (Stylized Nature Pack and FREE Stylized Forest Sample) currently show `Allows usage with AI: No` on their official listing pages. Exclude them from automated agent asset processing; retain links solely for human evaluation. For every other source inspect the exact asset's current commercial license, AI restrictions, format, access and compatibility. Free does not automatically mean unrestricted. No unapproved purchases or public upload of private project assets.


## Combat/UI/VFX V2
2026-12-28 V2 强制制作基线：AMFT-Combat-UI-VFX-Spec-v2.md https://drive.google.com/file/d/1l0WiI8BY77b4v3BvtjNvuXGm94AEzQAk/view 。完整定义8项技能、合击、颜色/形状/时序/范围/动作/音效/物理、生命100与动态血条216×10、体力环、HUD坐标、菜单、敌人、Boss、网络及验收。数值为可调初版，原剧本优先，第一章真实可玩优先。


## 2026-12-30 文明档案记录仪（Civilization Archive Recorder）
用户确认：大型固定交互叙事地标，非手持道具。原始 [FBX](https://drive.google.com/file/d/1ogTc93dpj8C0eQlXfgqLn90XyBHLXLmL/view) 保留；优先复用、重拓扑、组件拆分、烘焙及LOD，不重复建模。建议LOD0 10–20万、LOD1 4–8万、LOD2 1–2.5万、LOD3 2000–5000三角面，按尺寸及RX580实测调整；主要4K、次要2K。基座、主体、机械、晶体及记录结构按实际模型拆分，简化碰撞，地形自然衔接。双人激活、档案展示、机械联动及光效为建议交互，须按剧本验证。原始模型未获UE5.9导入及视觉验收；不解除其他道具制作冻结。
