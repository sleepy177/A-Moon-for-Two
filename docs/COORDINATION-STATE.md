## 2026-12-30 执行覆盖

现行入口：[共享总控](https://chatgpt.com/space/page_fb1132ce75448191a96cce507fcaf1fa) 与 [AMFT-MASTER](https://drive.google.com/open?id=1ehKsB7GM2lQmtCTqg0V_o_bEbIcgAlEg)。下方旧岗位、任务表及交接记录仅为历史证据，不是执行指令。Codex 为唯一正式 UE5.9 工程主力，Zoou 并行场景与合规资产，Instant 仅协调。暂停人物、服装、道具、肤色、骨骼制作；优先第一章正式场景，复用合规资产。环境参考仅采用 [ACTIVE R2](https://drive.google.com/file/d/1r1-UNe8hJJx3dm-lgTIWKLxonKcHtH1W/view)。启动仅阅读 AGENTS.md、共享总控及任务相关细则，不重复读取历史全文。未经原生验证不得宣称通过。

---

## 现行开发架构
Codex GPT-6.3 Astra Persistent 为唯一主力工程开发窗口；Zoou（Dot）动态调度子代理并行其他任务；Instant 仅负责文档、协调及证据审查。旧五窗口固定分工及固定额度比例废止。保留历史交付证据，不作为当前分配。

# 美术规范
以本分支 AGENTS.md 最新强制美术基线为准；冲突旧条款废止。

# Coordination State — 2026-12-27

Canonical GPT coordination page: https://chatgpt.com/space/page_fb1132ce75448191a96cce507fcaf1fa

## Synchronization
GPT uses the canonical ChatGPT Space page. Codex uses this repository's `AGENTS.md`, this file, Master document, technical spec and task-specific evidence. These surfaces do not auto-sync. Deliberately mirror new decisions/status/hand-offs. Library attachments do not automatically appear in Codex Cloud.

## User output rule
Do not generate, render, attach, embed or send images/screenshots/illustrations/mockups unless the user explicitly asks for image output. Default to text, code, Markdown, logs and project files. Internal QA renders remain internal unless requested.

## Project decisions
- Actual game production; first-chapter 5–10 minute release-quality vertical slice is the next milestone; final goal is a complete commercial game.
- Character authority: `docs/characters/Character-Technical-Spec.md` and approved references. Cedar 175 cm; Mint 165 cm; body, clothing, hair, props remain modular where specified.
- AM63-04.1 is an editable base/rig handoff, not final approved character art. Face, hands, hair, clothing, equipment and rig refinements plus UE validation remain subject to latest handoffs.
- AM63-04 authoring/CI currently uses Blender 4.3.2. Do not silently upgrade to Blender 5.3.
- Local Blender MCP + OpenAI Secure MCP Tunnel was cancelled 2026-12-27. Do not install/configure it or incur extra charges.

## Active tasks (verify latest shared page before acting)
| Task | Owner | Gate |
|---|---|---|
| AM63-04.1 | Astra Medium | Character refinement and art/UE validation |
| AL-ANIM01 | Astra Light | Rig adaptation and recorded acceptance |
| SH01 | Sol High | Real UE collision/camera/IK validation |
| AL01/AL02 | Astra Light | First-chapter integration and real UE validation |
| SM-QA01 | Sol Medium | Asset QA and evidence |
| UE-VERIFY | Coordinator / Sol Medium | Actual UE5 environment/build/import/runtime evidence |

## Blender pipeline and asset gap
- Read-only audit exists under `.github/workflows/blender-pipeline-audit.yml` and `tools/blender_pipeline/`, pinned to Blender 4.3.2.
- Existing GitHub pipeline is cloud/GitHub Actions, not local Blender control.
- Documented blocker: AM63-04 .blend, Cedar/Mint GLB, FBX and approved PNG ZIP binary inputs are not present in the repository checkout. Library attachments are not automatically available in Actions/Codex Cloud. Do not claim these assets are accessible until uploaded to an authorized repository/workflow location and verified.

## Branch safety
- `main` remains stable; do not modify without explicit authorization.
- Use assigned work branches; check current branch heads.
- Preserve original archives and models; no destructive replacement.
- Record commit, paths, test logs/artifacts, unverified checks and next owner.


Environment reference update (2026-12-27, shared index v140): read the 20-image chapter-specific index in `docs/ASSET-INDEX.md` before environment work; load only relevant originals. First chapter DawnGarden references take priority. Images are art references, not finished game assets. Codex Drive access remains independently unverified.


## Asset First — 2026-12-28
Use the reusable resource links in docs/ASSET-INDEX.md proactively for relevant tasks; download/import all suitable free commercially licensed assets as needed without per-item approval. Verify license, AI restrictions, compatibility and performance; record provenance. No paid purchases or unverified claims.


## Art direction precedence — 2026-12-28
All 24 scene reference images in docs/ASSET-INDEX.md are scene/layout/composition references only, not visual art style targets. Follow the previously locked Zelda and other approved game references and formal art specification for visual style, cinematic quality and performance. Do not copy reference-image rendering style or change narrative. Integrate the new chapter 1 observatory per script.

## AL01-OPTICS · Codex · baseline 724c241
In progress in world/ue/Source, Tests, SourceArt and assembly/config. Reuse the existing Dawn Garden and B05 handoff, keep V4 placement files and private originals untouched. Requires UE-VERIFY for actual build, optical camera, collision and dual-character traversal.

AL01-OPTICS handoff 88ac5f2 · 待验证. Codex updated world/ue, including Source, Tests, two independent optical FBXs, water texture, assembly and source-art.json. 16 DawnGarden-01 meshes verified against the earlier SHA256SUMS and 2 B05 fitting exports retained only in the private source bundle. All 21 inputs checked. Missing and altered input rejected. Blender 4.3.2 re-imported 20 FBXs (Tests/fbx-results.json). g++ C++20 Flow.cpp with UBSan passed. No native UE build, import or runtime evidence. UE-VERIFY / Sol Medium next, then AL01/AL02 for traversal. Space body, Drive connector and private V4 transfer unavailable. No visual match claimed.

## SH01-SAVE · Codex · baseline 921b6b6
In progress in world/ue/Source and Tests. First chapter checkpoint persistence and safe recovery for the current UE pair. Depends on AL01-OPTICS and native UE verification. No replacement of private SH01 sources.

SH01-SAVE · 待验证. Codex added UE SaveGame, automatic/manual slots, paired landing checks, bridge and optics restore under world/ue/Source. Tests/Checkpoint.cpp and Flow.cpp passed GCC UBSan. 39 sampled chapter states, both active characters, 2,808 single-bit mutations rejected. Tests/landings.py detected a slab seam at 350 cm, corrected to 315 cm; all 16 anchors passed offline Blender FBX checks. Next owner UE-VERIFY / Sol Medium for native build, automation and PIE per UE-HANDOFF.md. No native runtime evidence.

## AL01-BLOOM · Codex · baseline 155c1c0
In progress in world/ue. Optional Dawn Garden star fragments, joint persistence and route verification. SourceArt additions and gameplay consume the existing chapter FBXs and first-chapter interaction rules.

AL01-BLOOM · 待验证. Added two shared pickups, a custom crescent jewel, original chime, observatory display, subtitles and Cable Component hand links under world/ue. Z-up import copies are included in the private source bundle. C++ GCC UBSan tests passed 126 chapter snapshots including legacy migration and all four ending collection masks. Blender 4.3.2 sampled 16 checkpoint landings, two flower loops and four offset lanes. A corner at the western gate requires the wider turn described in UE-HANDOFF.md. UE-VERIFY / Sol Medium to test actual assets, input, physics, sound and saved state in engine.

## AL01-RELAY · Codex · baseline c81ede3
In progress in world/ue. Integrate the retired messenger at the northern pedestal and recover the recorded message on return. Depends on the observatory signal and existing traveler save format.

AL01-RELAY · 待验证. Added Messenger.fbx, RelayTransport.wav, UE actor, lens and repeatable subtitle interaction. Offline regression against imported meshes found narrow turns at the stone and dew tower. Adjusted compass bearings and checked four routes from the observatory through the signal to the sail. The largest observed light bridge step was 4 cm. Both C++ rule tests and the 22-file Blender reimport passed. UE-VERIFY / Sol Medium owns the editor build, native map and PIE tests. The online Space page returned its shell only. Working authority for this change was the repository mirror.
