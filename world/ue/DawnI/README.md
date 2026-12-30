# Dawn I · 曦光花园私有增量

基础为工作分支 140a4e1 的完整 Dawn H 私有源码包。向一份干净、已校验的 H 副本加入增量 ZIP 内同名目录，保留 H 入口及 SHA256SUMS。新文件见 SHA256SUMS-I。不要叠加其他外围地形。原生地图仍从通过原批准门槛的 F 生成。

    python -B dawn_i.py --offline
    .\Review-I.ps1 -UERoot E:\UE_5.9 -PrepareF

H 的 box 函数首次调用顺序问题已在 I 生成器中修复。评审图 /Game/MoonPort/DawnI/Maps/L_FirstLight_DawnI 使用合并的 DawnJoined，不替换原始地图。工程不包含 UE 编辑器、已生成的原生关卡或实机截图。未改变默认烹饪清单。

## 地形与测绘

SurveyI/Atlas.png 和 Compare.png 是正交数据投影。浅色边线是测量标记，角度图色标为度。ArtSource/DawnI/seams.csv 包含所有接口点，第一组 576 点为核心，随后 774 点为环与近域、337 点为南塘与近域。坐标使用米，东、北、上。gap 为源坐标距离；颜色为线性顶点色，不包含纹理和光照。after_shading 是导出前目标法线，after_geometric 是两侧面积加权法线夹角，焊成单点处不再有双侧法线。FBX 回读误差见 registration.json。核心接缝仍有陡角。外围山脊仍有矩形轮廓，不能按最终美术验收。原角色、道路、踏盘、河床与内域碰撞不变，外围地形仅远景。南塘为地形，未新增水面。

SurveyI/inventory.json 为全域排除体及轨迹距离检查，water 包含被隐藏的旧 Rill。活动水面以 contacts.json 五组 FL13 为准。外围草花复用 H 原 V4 的 01、02、03、04、10，沿用 CC0 来源记录，无新增外部模型。接地测试逐根检查，非整株碰撞。待复查材质拼接、远山与树冠交叉、坡面近景、分屏和自由探索。

## 水体

Hydraulics.npz 保留浮点源。Hydro.png 为 128×1024，像素 12.5 cm，东向范围 [-8,8]，北向 [82,-46] 逐行递减。RG 为归一化下游单位方向映射至 [0,1]，B 深度除 8，A 湿区岸距除 6。流向由平滑物理岸线估计，不是流速仿真。Focus.png 是深度 0.25、0.85、2.4 m 的周期折射通量，双线性前向累积，暂用于水面近似透射效果，不是独立水底投影。Interface.png 的 RG 为 16 位无偏振菲涅尔，1024 个余弦节点，折射率 1.333，误差为 PNG 节点量化误差。

Surface、Rapids 共享 MID，保留原法线、折射、瀑布与泡沫。双人局部解析波纹和单船 V 形尾迹由 DawnWake 以 30 Hz 更新。船需 DawnBoat 标签、原点在水线及真实速度。保留原落水救援，未改变涉水玩法，未实现持久高度场或船舶动力学。检查引擎材质编译、纹理线性采样、角色接触及两视口。RX580、DX11、1080p 使用 H 的 frames.py 测试，尚未实测。

## 再生成

以独立 H 副本为 P，使用 H 的 rebake.sh 生成 CACHE。WestV2 输入为原 G_registered_ringV2_OFF.npz。Blender 4.3.2 只做几何处理，使用现有工程导入器。

    python seams.py "$P" "$RING"
    blender -b --factory-startup --disable-autoexec --python-exit-code 9 -P export_ground.py -- "$P"
    blender -b --factory-startup --disable-autoexec --python-exit-code 9 -P sample.py -- "$P"
    python hydro.py "$P"
    python fringe.py "$P"
    python integrate.py "$P"
    python -B "$P/dawn_i.py" --offline
    python survey_i.py "$P" "$CACHE"
    blender -b --factory-startup --disable-autoexec --python-exit-code 9 -P contacts.py -- "$P"
    python -B shader_check.py "$P" > "$P/SurveyI/shaders.json"
