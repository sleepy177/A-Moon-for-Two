# A Moon for Two — 角色建模技术规范
版本：2026-12-27（以 Library 当前版 Character-Technical-Spec.md 为准）

## 0. 最高优先级：正式造型依据
**正式造型唯一依据是用户批准的模块化资产包 `A_Moon_for_Two_Modular_Assets_4K_PNG.zip`，不是旧三视图、旧 PDF、旧服装文字描述，也不是旧 A5d 角色外观。**
- Library：`/A moon for two/Assets/A_Moon_for_Two_Modular_Assets_4K_PNG.zip`
- File ID：`libfile_bccaa8080e4c819187f6a11fef64e68b`
- 共 17 个 PNG 文件，解压约 39.5 MB；包括素体四视图、8 张独立 Tripo 视图、服装四视图、道具四视图。
- **所有角色整体造型、服装剪裁/层次、道具外观和四向结构，必须直接对照 ZIP 内图片。不得只看 README 文字。**
- 雪松、薄荷旧版独立 WebP/JPEG 三视图及旧 PDF 已废止，不得引用。
- Cedar.glb、Mint.glb 是用户指定的三维白模结构参考，必须与 PNG 包并用；PNG 是二维外观/服装/道具设计依据，GLB 是三维形体/结构补充参考。不得删除或覆盖 GLB。
  - Cedar.glb: `libfile_d0e09c378adc81919a21d75167cf094c`
  - Mint.glb: `libfile_cc041ba0b2c08191b2f809e3d072d9ab`
- PNG 包只有 2D 参考图，不包含可直接导入 UE5 的 3D 网格、骨骼、动画或 PBR 贴图集。不得将其登记为已完成 3D 资产。

## 1. 身高、比例和网格组织
- 雪松：目标身高 175 cm，约 7.4 头身，肩宽参考 43–45 cm；以素体四视图校准。
- 薄荷：目标身高 165 cm，约 7.3 头身，肩宽参考 36–38 cm；以素体四视图校准。
- 身体、头发、衬衫/上衣、背心、下装、鞋靴、腰间系衣（薄荷）和道具按换装、物理、交互需要拆分为独立网格/对象和材质槽；禁止用布尔合并破坏可编辑结构。
- 同一角色服装共享该角色主骨架；UE5 可采用 `SetLeaderPoseComponent` 同步动画。道具通过 Skeleton Socket 挂载。
- 不能把所有东西做成单一网格；也不要求每颗装饰扣都独立建模。凡需要开合、拆卸、拿取、碰撞或单独运动的部件必须独立。

## 2. 正式服装：不得混入已废弃设计
**雪松当前基础服装：** 以 `Cedar_Top_ShirtVest_4View_3840x2160.png` 和 `Cedar_Bottom_TrousersBoots_4View_3840x2160.png` 为准：衬衫+背心、长裤、靴子。道具另见 Cedar Props 图。
**薄荷当前基础服装：** 以 `Mint_Top_BlouseVest_4View_3840x2160.png` 和 `Mint_Bottom_ShortsJacketBoots_4View_3840x2160.png` 为准：衬衫+背心、短裤、腰间系卡其外套、靴子。道具另见 Mint Props 图。
- **披肩不是雪松或薄荷当前基础服装，不得制作或保留为当前角色默认服装。** Master 文档末尾出现的旧“披肩织纹与刺绣”补充属于早期描述，已被本模块化 4K 资产包和当前 Character-Technical-Spec 取代。
- 第二章“风之海驿站”的防风斗篷是后续章节单独资产/服装项目，不等于当前基础披肩；仅在该章节需要时另做，不得提前加到基础角色。
- 旧角色 PDF、旧披肩造型和与最新 PNG 不一致的旧服装文字一律废止。出现冲突时，以用户最新明确指令及批准 PNG 为准。

## 3. 道具外观与真实交互
道具外观以 PNG 包 `03_Props_4K` 对应四视图为准。以下是交互结构要求：
- 雪松：左胯斜挎包（背带从右肩到左胯并闭合，包盖独立）；右胯腰袋；左腕月石仪表盘（朝外上，右手可拨外环）；后腰水平卷轴，双皮环固定，右手可解扣并水平抽出实体卷轴，纸卷可从皮套端部抽出，且与斜挎带分离。
- 薄荷：中背胡桃木织构框及双线轴独立网格，双肩窄带固定，可解锁框架或取下独立线轴；右胯青绿斜挎包（背带从左肩到右胯闭合，包盖独立），可用右手掀盖或左手跨身取物；长辫独立骨链/适当物理绑定，前搭左肩并避让背部织构框。
- 包盖、铜扣、卷轴卡扣、线轴插销等需独立网格、轴心、骨骼或 Shape Key。制作 IK/动画接口，支持解扣→掀盖→抓握实体→抽出→归位。物品必须真实存在于容器内，取出后附着手部 Socket；禁止凭空生成、重复显示、穿模或仅播放假动作。
- 检查肩胛、袖口、衣物、背带、挂点与道具之间的穿模和运动干涉。
- 后续章节道具/服装：第二章理发工具（剪刀、梳子、扎发带）及防风斗篷；第四章骑行装；第九章城市定制服装及雪岛保暖外套/靴子。与当前基础服装分开管理。

## 4. PBR 风格与材质
- 风格：塞尔达式 Matte Stylized PBR；柔和漫反射、轻度三渲二阶梯高光、简洁手绘感织纹/皮纹/木纹；无黑描边、无塑料反光。皮肤暖色低油光、轻量 SSS。ORM：R=AO、G=Roughness、B=Metallic。
- 具体颜色、粗糙度、金属度和细节数值，必须以当前 Library 版本 Character-Technical-Spec.md 的材质表及 PNG 参考为准；旧材质参数废止。不得仅凭旧 A5d 贴图映射宣称当前 PBR 已验收。

## 5. Tripo、Blender 与 UE5
- Tripo Multi-View 输入：按角色分别上传 Front / Left / Right / Back 四张独立 2048×2048 PNG；不要把四向拼图当成单视图，不得拉伸比例。
- Blender/UE5 校准身高：雪松 175 cm、薄荷 165 cm。先校准素体，再分别制作服装与装备；服装按角色主骨架共享动画。
- GLB 作为三维形体参考，先在 Blender 检查比例、拓扑、连通组件、法线、UV、材质和变换；不能因为文件能打开就判定可用。
- 完成骨架层级、命名、rest pose、坐标、权重归一化、动画重定向、面部 Morph Targets、服装/头发物理、Sockets、碰撞和交互动画接口。
- UE5 验收需真实导入角色、骨架、Morph Targets、动画、材质、碰撞和道具交互；脚本执行成功或 FBX 导出成功不等于 UE5 验收通过。

## 6. 验收标准
- 正/左/右/背四向与批准 PNG 结构一致；身高和头身比达标。
- 面部、手部、头发、服装和装备达到正式角色质量；无低质量程序化拼装或灰模冒充精模。
- Idle、奔跑、攀爬、骑乘、风吹长辫等动作检查；肩胛、袖口、腰部、背带、织构框和道具无明显穿模。
- 验证全部可交互道具真实取放、开合、拆卸、归位。
- 遵守 MASTER 低配性能门禁：RX580 8GB / Ryzen 5 5500 / 16GB；1080p 中高 60 FPS 是待实测目标，不得虚报。

## 7. 资产参考文件清单（来自批准 PNG ZIP）
### 素体与 Tripo 单视图
- `01_BaseBodies_4K/Cedar_BaseBody_4View_3840x2160.png`
- `01_BaseBodies_4K/Mint_BaseBody_4View_3840x2160.png`
- `01_BaseBodies_4K/Tripo_SingleViews/`：Cedar 与 Mint 各 Front、Left、Right、Back 单视图，共 8 张 2048×2048 PNG。

### 服装
- `02_Outfits_4K/Cedar_Top_ShirtVest_4View_3840x2160.png`
- `02_Outfits_4K/Cedar_Bottom_TrousersBoots_4View_3840x2160.png`
- `02_Outfits_4K/Mint_Top_BlouseVest_4View_3840x2160.png`
- `02_Outfits_4K/Mint_Bottom_ShortsJacketBoots_4View_3840x2160.png`

### 道具
- `03_Props_4K/Cedar_Props_SatchelScrollGauge_4View_3840x2160.png`
- `03_Props_4K/Mint_Props_SatchelLoom_4View_3840x2160.png`

## 8. 执行规则
- 用户已批准整包 PNG 作为正式参考，不再要求逐张确认。
- 任何建模/修模任务开始前，先检查本规范、批准 PNG 包及 Cedar.glb/Mint.glb；不能只读历史摘要。
- 若文件或图像未实际读取，必须标记 BLOCKED，不得声称已对照参考。
- A5d 等旧角色资产只能作为可复用技术基线（骨架/动画/材质映射），其旧外观不具有造型优先权。
- 任何分支、自动化或审计报告均不得把旧披肩重新加入当前基础服装。
