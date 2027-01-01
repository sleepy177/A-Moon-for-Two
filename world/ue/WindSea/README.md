# 风之海 · 西白崖旧灯塔

沿用西部复原 V52 的 CH02 原始地形与原 1068.52、3752.14、43.67 米锚点。材质与根系数据来自 [白崖权重](https://drive.google.com/file/d/15a5DHnD8Nq7pKeuCpo_LwOaARarH9ORG/view)及[沿岸草甸](https://drive.google.com/file/d/1Fak2OHG1jyXAWNZNX1f_yeErcMu_8vlq/view)。复用工程 V4 的两种 CC0 植物原型，采用已校核的中档根部姿态。旧灯塔依据 STORY.md 风之海白崖段设计，562、3976 米为当前建议点位。灯室、灯塔门及踏步为外观与外部碰撞，内部通行、点灯谜题未接入。

在含 ArtSource/WindSea 的私有工程根目录执行以下离线核验。

    python WindSea/build_west.py --offline
    python WindSea/check_cell.py
    blender -b --factory-startup --disable-autoexec --python-exit-code 9 -P WindSea/contacts.py -- "$PWD"

重新制作时从干净副本依次运行 coast.py 和 export_cell.py，后者用上方 Blender 命令替换脚本名。WestAuthoring.blend 为可编辑原场景，单位米。WestChalk.fbx 为完整地形裁片，原港口及三维航行体不包含在内。不要与同一区域的旧地表重复加载。

原生接入使用现有 MoonGarden.uproject 中的 V4 原型库和地表贴图。先构建原 V4，再通过 UE 编辑器执行 WindSea/build_west.py，生成 /Game/MoonPort/WindSea/West/Maps/L_WindSea_West。该区域关卡使用宿主世界的光照、海面和流送，尚未接入自动切章。对应锚点下海平面为 -129.67 米。灯室 SignalStrength 初始为零，避免提前改变剧情。下一步在 UE5.9 核对露出位置、台阶双人通行、玻璃与金属材质、LOD 和分屏性能。
