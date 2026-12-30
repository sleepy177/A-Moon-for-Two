# Dawn J · 第一章增量

从完整 Dawn I 的独立副本恢复。先验证原 H、I 包，再把私有 MoonGarden-DawnJ-Delta.zip 解至 MoonGarden.uproject 同级。SHA256SUMS-J 覆盖本次替换和新增文件。保留原件，勿将 H/I 的旧校验表用于更新后的同名文件。公共仓只放代码，私包含工程数据，ToolsDawnJ 是工具副本。

- 离线复核用 `python -B dawn_j.py --offline`。有 shaderc 时执行 `python -B ToolsDawnJ/check_j.py .`。坐标按东、北、上米，UE 为 X、-Y、Z 厘米。
- UE 5.9 Windows 源工程入口为 `.\Review-J.ps1 -UERoot E:\UE_5.9 -PrepareF`，使用原 F 导入链，在新目录生成 /Game/MoonPort/DawnJ/Maps/L_FirstLight_DawnJ。保留原生回执门禁。复跑用 -LaunchOnly。此包不含已保存的 UE 关卡、原生运行或性能回执。
- 地形为 Inside 41480 面与 Wide 356374 面。后者保留远景无碰撞。SurveyJ 的 Full、Ortho、Oblique、Change 均为网格测绘。Profiles 覆盖 576 点，Residual 仅列几何法线差超 5°，Review 另列 1m 转折超 20° 或曲率差超 0.35 rad/m 的 16 点。footprint 跟踪旧模型下方高程变化，混合水体包含隐藏的 SourceArt/Garden/Rill.fbx。188 个变化样本与 20 个界外点需检查旧碰撞。contacts 单列当前 FL13。contact_delta 保留训练台边缘 12 次同位置偏差。不能据此确认全部模型接地、镜头或关卡美术通过。
- FirstLight 既有 CC0 草、短草、花、地被五项复用，fringe.json 共 2734 株，沿用 V4 来源许可。FL14 与地表材质继承原工程，未引入第三方新资产。双人支线沿用星屑收集条件，分站东西花圃 2 秒后在露珠塔前会合。支线进度仅本局，不改变主线存档。
- Hydro、Focus、Interface 保留 I 数据。活动水域双缓冲约 2 MiB，90 Hz 上限每帧六步，按行屏蔽区域外计算，激活时仍派发整张小网格。船只保留固定登船状态，Chaos 力只作用于启用模拟的船体。救援沿用原规则。优先原生验证模块加载、材质引脚、浅滩可涉水范围、移动船体与旧碰撞，再做 1080p DX11 GPU/CPU 录制、双人连续 5–10 分钟实测。尚无 UE、RX580 或实玩验收。
