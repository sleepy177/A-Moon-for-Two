# Blender Pipeline Bootstrap

This branch contains a read-only Blender audit bootstrap for A Moon for Two.

## First run
1. Open Actions → Blender Read-only Asset Audit.
2. Select Run workflow on branch work/blender-pipeline.
3. Download the blender-read-only-audit artifact.

The workflow downloads pinned Blender 4.5.18, verifies SHA-256 against the official Blender release checksum file, then runs Blender headlessly.

## Safety boundary
- No source asset is modified, repaired, exported, deleted, or overwritten.
- No character mesh is generated.
- The audit inventories supported 3D formats and inspects object, mesh, armature, UV, material-slot, vertex-group, and image metadata in .blend files.
- An empty inventory is reported as NO_SOURCE_ASSETS; it is not a successful character audit.

## Current limitation
The repository was empty at bootstrap. Upload/sync approved character source files and Character-Technical-Spec.md before detailed character validation or UE5 integration.
