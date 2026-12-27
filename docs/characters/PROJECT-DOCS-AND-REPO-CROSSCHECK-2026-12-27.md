# 完整项目文档与 GitHub 仓库交叉校对
日期：2026-12-27
分支：`work/blender-pipeline`
本报告依据完整 Library 主文档、当前角色技术规范、整合版 PDF、批准的 17 文件 PNG ZIP，以及该分支全部 Git 跟踪文件生成。

## 1. 已完整读取的文档
- `A_Moon_for_Two_Master.md`：263,779 bytes，3,197 行；逐行读取。
- `Character-Technical-Spec.md`：完整读取。
- `A_Moon_for_Two_整合版_2026-12-27.pdf`：7,670,855 bytes，全文提取并核对角色规范、版本整合说明和叙事/玩法约束。
- `A_Moon_for_Two_Modular_Assets_4K_PNG.zip`：39,361,868 bytes；核对全部17个成员并查看素体、服装、道具八张四视图总览。
- `A-Moon-for-Two-A5d-Portable-UE5-Source-private.zip`：核对文件清单与116项 SHA256。
- Cedar v48 与 Mint v55 历史私有包：检查目录与用途，保留为历史研究，不作为当前造型基准。
- GitHub `work/blender-pipeline`：读取该分支全部 Git tree 与每个跟踪文件内容。

## 2. 当前造型事实（以批准资产包为准）
### 雪松
- 素体：175 cm。
- 当前基础服装：亚麻衬衫、深松绿背心、旅行长裤、棕色皮靴。
- 道具：左胯斜挎包、右胯腰袋、左腕月石仪、后腰双皮环固定的水平卷轴。

### 薄荷
- 素体：165 cm。
- 当前基础服装：衬衫、尤加利青绿背心、深炭灰短裤、腰间系卡其外套、系带中筒靴。
- 道具：右胯青绿斜挎包、中背胡桃木织构框与双淡薄荷蚕丝线轴；长辫前搭左肩。

### 明确排除
- 当前基础角色不穿披肩/斗篷。
- 旧版薄荷裙装、旧版角色剪影不属于当前基础造型。
- 第二章后续防风斗篷是独立章节服装，不得提前加到基础角色。
- Master 第3190行遗留的“披肩织纹与刺绣”来自旧补充段落，与后续已批准模块化资产包冲突；本分支技术规范已明确将其标为废止。Master 原文件尚未被改写，故其尾部仍保留该历史冲突文本。
- 整合 PDF 的版本说明明确指出旧披肩/裙装方案不再作为当前建模依据；其中“披肩穿衣”在布料防穿模段落属于通用碰撞描述，不是当前服装要求。

## 3. 参考资产包核对
ZIP 共17个文件：
- 2张角色素体四视图（3840×2160）。
- 8张 Tripo 独立正/左/右/背视图（每张2048×2048）。
- 4张服装四视图（3840×2160）。
- 2张道具四视图（3840×2160）。
- 1份 README。
README 明确服装为独立拆件四视图，道具包体展示真实内凹空腔；服装共享角色主骨架，道具由 Socket 挂载。PNG 是二维参考，不是已完成的3D模型/骨骼/贴图集。
Cedar.glb 与 Mint.glb 是用户指定的三维白模补充参考；必须与 PNG 并用，不能相互替代。

## 4. 历史技术资产 A5d
- ZIP SHA256 manifest：116 项；已复算，缺失0、哈希不匹配0。
- Cedar：SkeletalMesh FBX、38骨骼、7个动画FBX。
- Mint：SkeletalMesh FBX、41骨骼、7个动画FBX。
- 包内有材质映射、纹理、Morph Target 清单及 UE5 导入清单。
- 这些是可复用技术候选，不代表当前外观正确；真实 UE5 编辑器导入未执行，故不得标记 UE5 已验收。
- A3c/A5d 旧外观不得作为新版造型目标；只逐项复用经检查合格的骨架/动画/绑定等技术部分。

## 5. GitHub 仓库审计
仓库：`sleepy177/A-Moon-for-Two`
分支：
- `main`：仅仓库初始化 README，未被本次角色流水线改动。
- `work/blender-pipeline`：隔离开发分支。

当前分支文件：
- `.github/workflows/blender-pipeline-audit.yml`
- `tools/blender_pipeline/audit_assets.py`
- `tools/blender_pipeline/pipeline.yml`
- `tools/blender_pipeline/README.md`
- `docs/characters/Character-Technical-Spec.md`
- `docs/characters/A5d-asset-audit-2026-12-27.md`
- `docs/characters/A5d-visual-gap-review-2026-12-27.md`
- `README.md`

发现并已修正：
1. 根 README 原先仍称仓库是空仓库/没有流水线，现已改成准确状态。
2. GitHub 角色规范原先没有完整同步 Library 的 PBR 数值表，现已补齐。
3. 原 A5d visual gap review 含过时服装外观判断，现已标记为历史审查、撤销其造型指令效力。
4. 角色技术规范明确写入“当前基础角色无披肩”，并区分后续章节防风斗篷。
5. 明确 PNG ZIP 与 GLB 各自的参考职责，禁止把 A5d 旧外观当成最终造型。

## 6. 自动化现状与真实阻塞
- Blender 4.5.18 headless GitHub Actions 曾成功完成环境安装与只读脚本运行。
- 当时运行的审计结果为空资产清单（NO_SOURCE_ASSETS）；artifact 仅267 bytes。该成功只证明云端 Blender 可启动，不能证明角色资产已审计。
- 当前 GitHub 分支仍不含 PNG ZIP、Cedar.glb、Mint.glb、A5d/A3c .blend/FBX 源文件或 UE5 项目。Library 文件不会自动被 GitHub Actions 读取。
- 当前 workflow 只扫描仓库内的 3D 扩展名；它不会自动拉取 Library 私有文件，也不会从空仓库生成角色。
- 目前无法从已连接 GitHub 写入工具直接上传 39 MB PNG ZIP 或大型二进制 .blend/FBX；不能声称已把这些源资产接入仓库。

## 7. 下一步工作（输入文件可访问后）
1. 将批准的 PNG ZIP、Cedar.glb、Mint.glb 及选择的 A5d/A3c 可编辑源文件提供给云端工作目录。
2. Blender headless 对 GLB/.blend/FBX 做实际几何/拓扑/骨架/权重/UV/材质检查；先生成报告，不破坏性修改源资产。
3. 以素体四视图校准身体比例，再制作当前服装独立网格；不得复用旧披肩/裙装。
4. 为雪松与薄荷分别重建/精修真实道具结构、包体空腔、盖子/扣件/插销、轴心、Socket、碰撞和取放动画接口。
5. 迁移并验证合格骨架、Morph Targets、7个动作；真实 UE5 项目中导入和验收。
6. 每次输出 .blend、FBX、GLB、贴图、接口清单、日志和多角度预览，保留源文件与哈希，不覆盖母版。

## 8. 当前状态
- 文档完整读取：完成。
- PNG 包成员与关键四视图核对：完成。
- GitHub 全分支/文件校对：完成。
- 规范与 README 冲突修正：完成。
- Blender 云端启动验证：完成。
- 真实角色源资产云端接入：阻塞（GitHub 尚无二进制源文件）。
- 新版角色精修与 UE5 验收：未开始/未执行。
