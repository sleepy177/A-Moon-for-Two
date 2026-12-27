# A Moon for Two

Game project documentation and Blender automation for the character pipeline.

## Branches
- `main`: stable baseline; experimental work stays off this branch.
- `work/blender-pipeline`: isolated character pipeline and documentation.

## Current source of truth
Before any character work, read:
- `docs/characters/Character-Technical-Spec.md`
- the approved 17-file `A_Moon_for_Two_Modular_Assets_4K_PNG.zip`
- `Cedar.glb` and `Mint.glb` as unrigged 3D shape references
- `AM63-04.zip` / `Travelers.blend` as the editable full-body work master

The current first-chapter outfits are Cedar's shirt + deep-green vest + travel trousers + boots, and Mint's blouse + eucalyptus vest + charcoal shorts + khaki jacket tied at the waist + boots. The current base characters do not have a cape/shawl. Later chapter costumes remain separate assets.

## Actual AM63-04 status
The body cages, base weights and Blender FBX round-trip have passing logs. AM63-04 is not final art: face, neck/shoulders, hands, hair, garment tailoring, props, cloth/hair simulation, final UV/LOD and UE5 import remain incomplete. The current Mint lower-body outfit is still trousers and must be rebuilt to match the approved shorts + tied jacket reference.

## Automation
The read-only audit workflow uses Blender 4.3.2, matching the AM63-04 authoring version. It inventories source assets and inspects .blend and GLB metadata. A successful workflow run does not equal visual approval or UE5 validation.

## Safety
- Do not modify `main` for pipeline experiments.
- Preserve all source .blend, GLB, FBX and approved reference assets.
- Make edits on versioned copies; record hashes, Blender version, logs, renders and validation.
- Do not claim UE5 import validation unless performed in the actual UE5 project/editor.
