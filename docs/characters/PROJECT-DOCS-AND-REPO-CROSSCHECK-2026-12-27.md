# 项目文档与 GitHub 仓库交叉校对（修订）
日期：2026-12-27
分支：`work/blender-pipeline`

## 已读取与核对
- Library 主文档 `A_Moon_for_Two_Master.md`：完整读取后清理旧角色规范页与旧角色补充段落。
- Library 角色技术规范：已同步为当前执行版。
- 2026-12-27 整合版 PDF：全文提取；其旧角色附录不再作为依据。
- 模块化 4K PNG ZIP：17个成员，包含两人素体四视图、8张独立 Tripo 视图、4张服装四视图、2张道具四视图及 README；已查看八张主要设计总览。
- Cedar.glb / Mint.glb：实际解析 glTF 2.0 JSON chunk。
- AM63-04.zip：实际读取归档、README、Rig.json、QA 日志与工作预览。
- GitHub 分支全部 tracked files 已逐一读取。

## 当前设计结论
- Cedar：175 cm；亚麻衬衫、深松绿背心、旅行长裤、棕色靴；左胯斜挎包、右胯腰袋、左腕月石仪、后腰卷轴。
- Mint：165 cm；衬衫、尤加利青绿背心、深炭灰短裤、腰间系卡其外套、系带中筒靴；右胯青绿包、中背木织构框与双线轴；长辫前搭左肩。
- 当前第一章基础角色没有披肩/斗篷；第二章斗篷等后续服装独立管理。

## 已清理的文档冲突
1. Library `A_Moon_for_Two_Master.md`：删除旧版独立角色建模规范页、旧三视图附录及尾部旧角色设计补充；将薄荷当前服装更新为短裤与腰间系外套；保留主线剧本和后续章节叙事内容。
2. Library `Character-Technical-Spec.md`：同步当前正式服装、PBR参数、交互结构及 AM63-04 实际技术状态。
3. GitHub `Character-Technical-Spec.md`：同步相同执行版。
4. GitHub README：修正当前母版、工作流版本和服装状态。
5. A5d 审计记录：降级为历史技术参考，不再称为当前母版。
6. 新增 `AM63-04-current-master-audit-2026-12-27.md`，记录当前母版实际检查与阻塞。

## AM63-04 实际检查
- Blender 4.3.2 创建的 `Travelers.blend` 是当前可编辑全身母版。
- 两人各 7,316 顶点 / 7,314 四边面；净高 175/165 cm；Cedar 31骨，Mint 34骨；两人有 Blink.L、Blink.R、Smile。
- 随包 QA 日志显示身体拓扑、基础权重及 Blender 内 FBX round-trip 通过。
- Outfit QA 只覆盖静止和单一屈肘检查，不能证明完整动作无穿模。
- 关键外观阻塞：当前 Mint 仍穿长裤；批准设计要求短裤和腰间系卡其外套。该母版不是最终美术成品。
- Cedar.glb / Mint.glb 各为1 mesh、2 nodes、0 materials、无 skin/armature/animation；只能作为未绑定几何参考。

## GitHub 自动化
- 审计工作流现已固定 Blender 4.3.2，与 AM63-04 创建版本一致。
- 只读脚本增加 GLB 元数据检查。
- GitHub 仓库当前不含 AM63-04 .blend、GLB、FBX 或 PNG ZIP 二进制源文件；Library 附件不会自动进入 Actions 工作目录。
- 因此目前无法在 GitHub Actions 中实际打开/修改 AM63-04。不能声称角色修模已执行。

## 状态
- 文档清理与规范同步：完成。
- 参考图与 GLB 元数据检查：完成。
- AM63-04 QA日志和预览核对：完成。
- Blender 生产母版几何修整：阻塞，尚未执行。
- Mint短裤/腰系外套修正：待执行。
- UE5真实导入与目标硬件验收：未执行。
