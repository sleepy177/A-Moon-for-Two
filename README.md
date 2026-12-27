# A Moon for Two

This repository contains the game project documentation and the Blender automation bootstrap.

## Branches
- `main`: protected-by-process stable baseline; do not use for experimental pipeline work.
- `work/blender-pipeline`: isolated Blender automation and character asset validation.

## Character source-of-truth
Read `docs/characters/Character-Technical-Spec.md` before any character task. It reconciles the complete 2026-12-27 project documentation with the approved modular 4K PNG reference package and Cedar.glb / Mint.glb. Do not revive deprecated outfit designs. Current base characters do **not** wear a cape/shawl; the later chapter wind cape is a separate future costume.

## Current automation status
The Blender 4.5.18 headless GitHub Actions workflow is a read-only audit bootstrap. It has successfully run, but the repository does not yet contain the binary character source files or approved image archive. A successful environment check is not a character audit or a completed model.

## Safety
- Never modify `main` for pipeline experiments.
- Never overwrite source .blend, GLB, FBX, or approved reference assets.
- Keep all edits non-destructive and record input hashes, output hashes, Blender version, logs, and validation results.
- Do not claim UE5 import validation unless performed in the actual UE5 project/editor.
