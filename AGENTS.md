# A Moon for Two — Codex entry point

Before every task, read these files in order:
1. `docs/COORDINATION-STATE.md` — current status, active tasks, branch rules and latest handoffs.
2. `docs/ASSET-INDEX.md` — inventory of project files and their verified Codex availability.
3. `docs/A_Moon_for_Two_Master.md` — story, world, gameplay and broad production intent.
4. `docs/characters/Character-Technical-Spec.md` — authoritative character, PBR, rig, modularity and acceptance requirements.
5. The task-specific audit/spec referenced by the active task.

Canonical cross-window source: [A Moon for Two · 跨窗口开发同步](https://chatgpt.com/space/page_fb1132ce75448191a96cce507fcaf1fa). It is a ChatGPT Library/Space page and is not automatically injected into Codex. Use the repository documents as the Codex-visible mirror; if the page has a newer task/status, reconcile it into `docs/COORDINATION-STATE.md` before editing.

## Hard constraints
- Build the actual commercial game, not throwaway demos or unrelated prototypes.
- Preserve `main`; do not modify it unless explicitly authorized. Work only on the assigned isolated branch and paths.
- Never overwrite or delete source assets. Keep originals and create versioned working copies.
- Do not use greybox, procedural primitive assemblies, or generated images as substitutes for approved production character sculpts.
- **Image rule:** Do not generate, render, attach, embed, or send images/screenshots/illustrations unless the user explicitly asks for an image or image output. Default to text, code, Markdown, logs, and actual project files. A necessary automated render for internal validation must remain internal and must not be sent to the user unless requested.
- Character design is governed by `docs/characters/Character-Technical-Spec.md`, approved current references, and the latest user direction. Cedar and Mint clothing, hair, equipment and interactive prop parts must remain modular where required.
- Blender authoring version for AM63-04 assets is 4.3.2 unless a compatibility test explicitly approves a newer version. The user's separately installed Blender 5.3 is not permission to upgrade source assets or CI.
- Blender remote MCP / Secure MCP Tunnel was cancelled by the user on 2026-12-27. Do not install, configure, invoke, or incur costs for it. No API top-up, VPS, paid tunnel, or paid service without explicit approval.
- Codex web tasks run in cloud workspaces; do not claim access to the user's local Windows files or local Blender GUI. Use repository assets and cloud workflows only when the required binary inputs are actually present.
- Do not claim an audit/build/import/render/UE5 test passed without actual logs and artifacts. Offline validation is not UE5 validation.
- Keep work scoped, report exact commit, files changed, tests run, failures, unverified items and next owner.
- Do not use the user's ChatGPT five-hour or weekly quota as a substitute for Codex execution.

## Active branch
Current Blender pipeline work branch: `work/blender-pipeline`. Environment work branch: `work/world-environment`. Check live branch heads before relying on these names or SHAs.

- Project binary assets are staged in the private Google Drive folder: https://drive.google.com/drive/folders/1HgLv5FQXkgB30CoTkeEo6lYzlC1O84wC. Use the Google Drive connector only if it is available and authorized in the current Codex environment. A folder URL does not grant access. Never change sharing to public; if the connector is unavailable, report the access blocker and continue only with verified repository assets.


Environment reference update (2026-12-27, shared index v140): read the 20-image chapter-specific index in `docs/ASSET-INDEX.md` before environment work; load only relevant originals. First chapter DawnGarden references take priority. Images are art references, not finished game assets. Codex Drive access remains independently unverified.


## Asset First — 2026-12-28
Use the reusable resource links in docs/ASSET-INDEX.md proactively for relevant tasks; download/import all suitable free commercially licensed assets as needed without per-item approval. Verify license, AI restrictions, compatibility and performance; record provenance. No paid purchases or unverified claims.


## Art direction precedence — 2026-12-28
All 24 scene reference images in docs/ASSET-INDEX.md are scene/layout/composition references only, not visual art style targets. Follow the previously locked Zelda and other approved game references and formal art specification for visual style, cinematic quality and performance. Do not copy reference-image rendering style or change narrative. Integrate the new chapter 1 observatory per script.
