# 曦光花园 Dawn H ｜ UE 5.9 原生验收待做

使用独立私有工程 MoonGarden-DawnH。公开库只有增量脚本。不要对公开库上级旧工程运行 H，也不要向已装配的 F 再叠 C、E 或 G1。原始 G421 和 F 未改。F 清单 SHA256 为 c8f3eabe81f4a91f1707328a32be451028adcb68473bc66c21534cffbcee7f4c。H 使用 G2 的 Source 和本次布置。原角色批准、音频和打包流程保持原状。

## 实际新增与复用

|范围|输入、许可和处理|交付状态|
|---|---|---|
|入口、花谷、溪边、月门、塔路、帆台引道|既有 FirstLight V4 CC0 Flowers、Plant_1、Plant_2，沿用原材质。原包未逐件标作者，外发前核原 licenses。|新增 1358 花、244 林下、59 水边，避让实物、双席轨迹和互动区。树木、树冠、原有草甸沿用 F。|
|全路及两条支路|[Poly Haven Rock Moss Set 01](https://polyhaven.com/a/rock_moss_set_01)，Kless Gyzen，CC0。复用 V4 18–20 的 LOD1 几何、UV、材质。|323 个旧位置换为 295 处自然石，26 处避开设施，2 处错缝。仅 H 关闭旧 Paving 显示和碰撞，保留演员、触发、踏盘、桥面和承重地形。原版 F 不变。石上脚步音随实际承重面，待原生核对。|
|草甸|[Quaternius Stylized Nature MegaKit](https://quaternius.com/packs/stylizednaturemegakit.html) Standard，CC0，见 Inputs/License_Standard.txt。|复算 G2 三组 69108 簇、每组三级 LOD，复用 MoonDawn 色板。H 草静态，原 V5 风场不改。|
|塔脚|[Quaternius Medieval Village MegaKit](https://quaternius.com/packs/medievalvillagemegakit.html)，CC0，原件及来源见 TowerGrowth/CC0。|复核 G2 的 33 簇藤蔓和透明遮罩。|
|外围|项目 WestV2 原数据，内部使用。|过渡环、近域、南塘地形 238478 三角，内 576 点、外 774 点。仅远景，无可行走碰撞。池面、岸线、村庄联通待做。|
|训练、落月、断桥、塔、观星仪、信使、光桥及帆台|保留 F 已有真实分件、交互与黎明溪水。|脚本路线可到帆台。落月独立地貌、出口实航、双方自由探索、美术与原生碰撞仍待验收。|

本次未引入新的第三方包。CC0 允许商业使用和修改。源哈希在 Understory.json、ArtSource/DawnGround/Transfer/catalog.json、ArtSource/WestV2/registration.json。V4 原岩需核近景材质及远端减面，现有草需原生 UV、透明及色差检查。R2 仅构图参考；银镜集市仅布局参考；记录仪不定章；旧矩形砖可回退但不在 H 显示。禁止叠放旧宏观岩组与 G1。

## 运行

在私有工程根执行。先核对 SHA256SUMS。UE 工程需要原项目批准的 FINAL 输入及 Windows UE5.9。保留准入校验。

```powershell
python -B dawn_h.py --offline
.\Review-Dawn.ps1 -UERoot 'E:\UE_5.9' -PrepareF
```

若已完成同一副本 F 的原生冷验，去掉 -PrepareF。H 导入拒绝旧目标，失败时回到独立干净副本，避免部分导入。-LaunchOnly 重开已验证的 H。入口保留原默认地图，显式打开 /Game/MoonPort/DawnH/Maps/L_FirstLight_DawnH。H 仅供评审，未加入烹饪发布列表。

DX11、1080p、无硬件光追。记录驱动、硬件与双视口设置。每段热身后用控制台 csvprofile start 和 csvprofile stop，入口、桥头、花谷、塔前、信使、光桥各走一次，双人分离后回看。保存 stat unit、stat gpu、stat streaming、stat scenerendering、内存峰值和切换卡顿。用 python frames.py <CSV文件> 汇总 FrameTime 毫秒列。F 与 H 同机位 F9 截图，分别记录导航、双席走跑搬运、回档、坡地、支路、踏盘边缘和加载。运行 Saved/NativeDelivery 的回执只证明编辑器重开检查。RX580 60FPS 未测。

## 复现

Blender 4.3.2 仅用于 FBX 几何查询及转换，不输出游戏图片。Linux 使用 Python 3.12、NumPy、SciPy、Shapely 2、g++。从本目录执行，路径参数为绝对路径。F 为原私有 F 包解压目录，Trace 来自原 G2 包，输出须为新目录。

```bash
bash rebake.sh "$PROJECT" "$G2/Trace" "$CACHE"
bash routes.sh "$PROJECT" "$F" "$QA"
```

horizon.py 接受 WestV2 环 NPZ、WorldMapContract.json 及无 WestV2 输出的副本。survey.py 接受宏观包目录、CACHE、QA/all.csv、工程目录和输出图。图为离线测绘，宏观图不含近域补片，坐标以米计。第一章原点东 1080.39、南 6169.28、高 32.55。保留环球邻接设计，未实现跨缝流送。路线测试覆盖脚本主线和同步登塔，未覆盖全部支路自由移动。
