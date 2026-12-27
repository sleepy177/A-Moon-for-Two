# Blender Pipeline

Read-only validation tools for the A Moon for Two character pipeline.

## Runtime
- Blender version: **4.3.2**, matching the AM63-04 source authoring version.
- Workflow: Actions → Blender Read-only Asset Audit → select `work/blender-pipeline`.
- The workflow verifies the official Blender release checksum, then runs the read-only inventory.

## Audit coverage
- Inventories .blend, .fbx, .glb, .gltf, .obj, .abc and USD files.
- Inspects .blend object, mesh, armature, UV, material-slot, vertex-group and image metadata.
- Parses GLB container metadata: nodes, meshes, materials, skins, animations and accessors.
- Does not repair, export, delete or overwrite source assets.

## Current blocker
The repository currently contains documentation and scripts but not the binary AM63-04 source, GLB files, FBX files or approved PNG archive. Library attachments do not automatically appear in GitHub Actions. Until those binary inputs are available in the runner, the workflow correctly reports `NO_SOURCE_ASSETS`; it cannot modify or validate the production character master.

## Safety
- Preserve source files and hashes.
- Perform edits only on versioned copies.
- A passing audit does not equal visual approval, full animation QA or UE5 import validation.
