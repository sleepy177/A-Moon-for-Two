## 2026-12-30 执行覆盖

现行入口：[共享总控](https://chatgpt.com/space/page_fb1132ce75448191a96cce507fcaf1fa) 与 [AMFT-MASTER](https://drive.google.com/open?id=1ehKsB7GM2lQmtCTqg0V_o_bEbIcgAlEg)。下方旧岗位、任务表及交接记录仅为历史证据，不是执行指令。Codex 为唯一正式 UE5.9 工程主力，Zoou 并行场景与合规资产，Instant 仅协调。暂停人物、服装、道具、肤色、骨骼制作；优先第一章正式场景，复用合规资产。环境参考仅采用 [ACTIVE R2](https://drive.google.com/file/d/1r1-UNe8hJJx3dm-lgTIWKLxonKcHtH1W/view)。启动仅阅读 AGENTS.md、共享总控及任务相关细则，不重复读取历史全文。未经原生验证不得宣称通过。

---

## 现行开发架构
Codex GPT-6.3 Astra Persistent 为唯一主力工程开发窗口；Zoou（Dot）动态调度子代理并行其他任务；Instant 仅负责文档、协调及证据审查。旧五窗口固定分工及固定额度比例废止。保留历史交付证据，不作为当前分配。

# 美术规范
以本分支 AGENTS.md 最新强制美术基线为准；冲突旧条款废止。

# Coordination State — 2026-12-27

This file is the Codex-visible operational mirror of the ChatGPT shared page. Update it when tasks, ownership, decisions, or handoffs change. Do not copy the full historical page into this file.

Canonical shared page: https://chatgpt.com/space/page_fb1132ce75448191a96cce507fcaf1fa

## Synchronization contract
- ChatGPT/GPT reads and updates the canonical shared page.
- Codex reads this repository's `AGENTS.md`, this file, the Master document, and the authoritative character technical spec.
- The shared page is not automatically synchronized into Codex. Changes made in either surface must be deliberately mirrored into the other.
- At task start, compare this file's date/status with the shared page's latest MASTER/task entries. If the page is newer, update this file before implementation; if GitHub contains newer verified evidence, report and mirror it back to the shared page.
- Do not assume Codex can access ChatGPT Library attachments from a page link. Required binary assets must be committed to an authorized repository path or otherwise explicitly made available to the cloud environment.

## User-wide output rule
- Do not generate, render, attach, embed, or send images, screenshots, illustrations, or visual mockups unless the user explicitly asks for an image or image output.
- Default deliverables are text, source code, Markdown, logs, and actual project files.
- Internal renders may be used only when necessary for internal QA; do not send them to the user unless explicitly requested.

## Current project decisions
- Goal: first-chapter 5–10 minute release-quality vertical slice as the next milestone; final scope remains a complete commercial game.
- Actual game production only. No unrelated demo/prototype work.
- Character authority: `docs/characters/Character-Technical-Spec.md` plus approved current references. Cedar 175 cm; Mint 165 cm. Preserve modular body, clothing, hair, props and interactive sub-parts.
- AM63-04.1 is an editable base/rig handoff, not final approved production character art. Current known remaining art work includes shoulder/neck, face, hands, hair, clothing and equipment refinement; Mint's current base outfit mismatch (long trousers vs approved shorts + tied khaki jacket) remains unresolved unless a newer verified handoff supersedes it.
- AM63-04 source authoring/CI currently targets Blender 4.3.2. Do not silently upgrade to Blender 5.3; user's local Blender 5.3 is a separate installation and no local GUI control is available to Codex Cloud.

## Active work from shared MASTER (verify against newest page entry before starting)
| Task | Owner | Status / gate |
|---|---|---|
| AM63-04 / AM63-04.1 | Astra Medium | Continue full character base refinement, face/hair/clothing/equipment and rig; preserve approved base; pending art and UE validation |
| AL-ANIM01 | Astra Light | Adapt idle/walk/run/start-stop/turn/jump-land to rig interface; receipt/acceptance must be recorded |
| SH01 | Sol High | Offline candidate exists; merge/compile and real UE collision/camera/IK validation still required |
| AL01/AL02 | Astra Light | First-chapter level/story integration; real UE validation required |
| SM-QA01 | Sol Medium | Asset QA, import/material/collision checks, candidate assembly and test evidence |
| UE-VERIFY | Coordinator / Sol Medium | Confirm actual UE5 environment; never report verified without build/import/runtime evidence |

## Blender automation already present on this branch
- `.github/workflows/blender-pipeline-audit.yml`
- `tools/blender_pipeline/audit_assets.py`
- `tools/blender_pipeline/pipeline.yml`
- `tools/blender_pipeline/README.md`
- The workflow is read-only and pins Blender 4.3.2.
- It can inventory and inspect assets that are present in the checked-out repository.
- Current documented blocker: the repository does not contain the AM63-04 .blend, Cedar/Mint GLB, FBX or approved PNG archive binary inputs. ChatGPT Library attachments do not automatically appear in GitHub Actions. Until those files are securely placed in the repo/workflow input location, the audit can return NO_SOURCE_ASSETS and cannot validate or modify the production character master.
- Existing pipeline is a cloud/GitHub workflow, not a local Blender MCP connection.

## Cancelled / prohibited route
On 2026-12-27 the user cancelled the proposed local Blender MCP + OpenAI Secure MCP Tunnel route. Do not configure it, do not install its client/add-on as part of this project, and do not incur API, tunnel, VPS, Business-plan or other additional charges. No Tunnel cleanup action is recorded here; the user may remove the already-created empty Tunnel manually if desired.

## Branch and asset safety
- `main` is stable and must not be changed without explicit authorization.
- Use `work/blender-pipeline` for Blender pipeline work and `work/world-environment` for environment work, after checking current branch heads.
- Keep each task isolated. Preserve source archives and original GLB/BLEND files. No destructive replacement without explicit approval.
- Required evidence: exact commit SHA, changed paths, actual commands, test logs, artifacts, failed/unverified checks, next owner.


Environment reference update (2026-12-27, shared index v140): read the 20-image chapter-specific index in `docs/ASSET-INDEX.md` before environment work; load only relevant originals. First chapter DawnGarden references take priority. Images are art references, not finished game assets. Codex Drive access remains independently unverified.


## Asset First — 2026-12-28
Use the reusable resource links in docs/ASSET-INDEX.md proactively for relevant tasks; download/import all suitable free commercially licensed assets as needed without per-item approval. Verify license, AI restrictions, compatibility and performance; record provenance. No paid purchases or unverified claims.


## Art direction precedence — 2026-12-28
All 24 scene reference images in docs/ASSET-INDEX.md are scene/layout/composition references only, not visual art style targets. Follow the previously locked Zelda and other approved game references and formal art specification for visual style, cinematic quality and performance. Do not copy reference-image rendering style or change narrative. Integrate the new chapter 1 observatory per script.
