# Codex Cloud Blender environment

This repository uses a reproducible, headless Blender runtime for asset inspection and rendering.

## Supported runtime
- Blender 4.3.2 (pinned to match AM63-04 authoring).
- Linux x86_64.
- Python API: bpy and bmesh.
- Background rendering and file inspection.

## Setup in Codex Cloud
1. Open the Codex Cloud environment for this repository.
2. In the environment setup script field, use:
   `bash tools/blender_cloud/setup.sh`
3. Enable package-manager network access and allow `download.blender.org` if network is restricted.
4. Publish/republish the environment.
5. Start a new task and verify `blender --version`.

Official Cloud environments documentation:
https://learn.chatgpt.com/docs/environments/cloud-environments

## Important scope
This is a cloud-side Blender installation. It does not control the user's local Windows Blender.
It enables Blender's real Python API, BMesh, modifiers, file I/O and background rendering. It does not guarantee GUI/viewport interaction or Computer Use in every cloud task.
Do not install a local Blender MCP server and assume Codex Cloud can reach it. Local MCP availability and cloud networking are separate.

## First validation
Run:
```bash
bash tools/blender_cloud/audit_inputs.sh "$PWD" "$PWD/artifacts/blender-audit"
```

For an actual .blend file, open it non-destructively:
```bash
blender --background --factory-startup --python tools/blender_cloud/inspect_blend.py -- /absolute/path/to/Travelers.blend /absolute/path/to/output
```

The inspection script opens the source file read-only, records scene/object/mesh/armature/material/UV metadata, and optionally renders a preview. It must not save over the source.

## Production safety
- Never edit AM63-04 original files in place.
- Copy source assets to a versioned working directory first.
- Keep generated reports and renders under artifacts/.
- Commit only scripts, reports and approved outputs to `work/blender-pipeline`.
- Large binary production assets should be managed deliberately; do not accidentally commit extracted archives or caches.
