# 曦光花园 Dawn K

从 13c0785 独立接续。私有完整包解压至短路径，例如 D:\GardenK。不要覆盖旧项目。根目录的 DAWN-K.md 和 SHA256SUMS-K 是本次入口。H、I、J 旧文档与校验表只供追溯。源工程含游戏资源与生成输入，Windows 需自行安装 UE 5.9、对应的 Visual Studio C++ 工具链及 Windows SDK。未附引擎、编译缓存、已生成的关卡或可执行游戏。

## Windows 原生复核

在含 MoonGarden.uproject 的目录打开 PowerShell，按实际引擎目录运行。

```powershell
.\Review-K.ps1 -UERoot 'E:\UE_5.9' -PrepareF
```

首次构建会准备原始 F 艺术图与导入回执，生成 /Game/MoonPort/DawnK/Maps/L_FirstLight_DawnK，保存后重开校验，再启动 1080p DX11。重放使用 -LaunchOnly。若首次导入失败，保留 Saved/NativeDelivery 日志和现场，再从全新解压目录复查。不要在生产工程覆盖历史二进制资产。

截图时在 UE 编辑器打开 K 关卡，等待着色器编译完成，在主透视视口启用游戏视图。通过编辑器 Execute Python Script 运行 ToolsDawnK/capture_k.py。脚本按 views.json 的米制机位创建临时相机，目标输出 Saved/GardenReview 下的 2560×1440 PNG。编辑器机位需另与真实双人游戏摄像机逐一对照。原生截图入口在本次 Linux 环境未运行。

## 工程变化

- channel.py、river_fbx.py、rays.py、shoreline.py 同步修改河床、主水面、急流及泡沫。保持桥下南北各 5 米、瀑布口和横向 6 米以外地形。1281 行实际水陆交界表用于 K 的涉水和救援。旧 Rill 在 K 关闭可见性及过时的直河碰撞，由 Inside 三角面承担地形碰撞。GardenMode.cpp 仅按关卡选择判定，原 DawnFlow、FL13 原始头文件保留。FL14 清单仅更新其引用的 GardenMode.cpp 校验与父版本记录，原清单单独保留。船仍为静态登船。
- ArtSource/DawnK 含重烘的 Hydro、Focus、Interface、Wet 和实际深度。Source/DawnWaves/BakedDepth.inl 与 K 的 128×1024 双缓冲匹配。原 I、J 目录保留作来源，复玩原分支应使用该分支自己的完整包。当前包的 GPU 深度针对 K。保留双人接触和船尾迹接口。bed_k.py 和 optics_k.py 使用水深、流向、三层折射通量、菲涅尔和局部波场。原瀑布片及水雾仍需加强。
- 旧远景高程通过边缘渐变烘入 Wide，K 隐藏三组原远山。CloudBank 复用低地三角面，采用不透明顶点色和缓慢顶点起伏。只做了远景云层，近处体积雾未完成。低频生态分区、坡度、树冠和路线约束用于地被、花群、碎石及水岸。新草复用 FL7 根部风场、共享材质、三档 LOD 及距离剔除。12 片月门藤蔓由 FL16 实际墙面射线筛选。三株松树沿 Z 调整约 2.4–4.5 厘米，原碰撞体随实例移动，未改碰撞形状。
- 未启动人物、服装或音频制作。未改主线、配对机制及存档格式。未要求 Nanite、Lumen 或硬件光追。

## 证据与限制

SurveyK 内含路线、接触、独立 HLSL 及输入校验结果。脚本化的 12 组主线、80 组双人登塔和 14776 组救援输入通过。水陆射线 131072 点中 51928 点有水，判定与岸线表一致。近地模型检查按顶点跨越地表判断，不证明任意三角面无穿插。独立 shaderc 编译不覆盖 UE 材质图、模块编译和 RHI。真实 UE 关卡、镜头碰撞、性能和双人实玩未验收。下轮由场景整合在 Windows 检查桥面与隐藏旧碰撞、浅滩救援、原训练台边缘、风场载入、远景边缘及 RX580 双人帧时间。目标仍为 1080p 60 FPS。

Blender 4.3.0 Cycles 环境源场景采用真实工程 FBX、GLB、地形顶点色、贴图、HISM 变换及光向。材质、空气透视、裁剪和水面用 Cycles 节点近似。无角色、HUD、动态剧情、运行时尾迹或 UE 体积效果。首轮输出 1280×720，4 samples，原生降噪。松树最终微调在批次启动后，图中三株沿用旧高度。鸟瞰只展示现有西部板块，远景仍能看到板块截止。密集草花、旗帜遮塔、河岸陡坡、水下可读性和塔藤密度仍需实机调整。

## 来源与重建

- 第一章原授权素材、剧情地标及水体来自私有 H 完整包与 I/J 变更，保留来源清单和原输入。没有新增外部模型或音乐。不要公开转发含游戏素材的工程。
- FirstLight V4 复用层按原记录为 CC0，见 ArtSource/V4/HANDOFF.md 和 FirstLight_Instances.json。原始逐项证明在旧地图来源包 licenses 目录，当前转运目录未含全部原件。Quaternius Stylized Nature MegaKit Standard、塔藤与船沿用 CC0，见 DawnGround/Inputs/License_Standard.txt、TowerGrowth/CC0 和 SailFL14/License-author.txt。
- Poly Haven modular_fort_01 与 ambientCG Ground037 为 CC0，见 BridgeArch/CC0_Fort_Provenance.json、CreekV4/Material-Provenance.json。高程衍生自原 V5 的 Copernicus DEM，见 ArtSource/V5/CopernicusLicense.txt 和 Dolomites_RidgeSource.json。produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.
- 仅维护者重新烘焙时，从完整且未修改的 J 副本根目录运行 bash /path/to/DawnK/rebuild.sh /fresh/scratch。需要 Blender 4.3.2、Python、NumPy、SciPy、Matplotlib、g++ 和 libshaderc。普通复核直接使用已烘焙包。Cycles 离线复现可在安装 bpy 4.3.0 的 Python 3.11 环境，从工程根目录运行 python ToolsDawnK/render.py K 18426537 1280 输出目录。基线用 J 18。二者均读取真实源数据。
