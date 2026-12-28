# AL01-OPTICS · UE-VERIFY

Use the isolated MoonGarden source bundle for this revision. Git excludes the 16 retained DawnGarden-01 environment FBXs and both private B05 traveler exports. The bundle includes these inputs and source-art.json. Do not run the old world/build.sh for Unreal. Original terrain, V4 placement files and character sources are preserved.

1. Extract to a new directory. Run `python verify_inputs.py` before opening. A bare checkout without staged FBXs must fail this gate. Build MoonGardenEditor with the UE5.9 toolchain. On Linux run `"$UE_ROOT/Engine/Build/BatchFiles/Linux/Build.sh" MoonGardenEditor Linux Development -Project="$PWD/MoonGarden.uproject" -WaitMutex`.
2. Open MoonGarden.uproject at Entry. On an empty project run assemble.py via Execute Python Script. The script expects the UE FBX importer to respect FbxImportUI, X east and −Y north. If Interchange changes these settings or naming, stop and verify axes, material assignment, animation and morph import before proceeding. Do not reuse a partially assembled project. The editor must create the native assets and map.
3. Open /Game/MoonPort/Maps/L_FirstLight_GroveV5 before PIE. Check the traveler Blueprint, both skeletal bodies and stride sequences, mesh and capsule fit, walkable surface, rescue, bridge timing, shadowing and HUD font coverage. WASD, mouse, Space jump, F step up, Tab switch, E interact. After both tower visits, Cedar uses the eyepiece south of the orrery. Tab gives Mint control of the exterior dial. Match the inlay count to unlock the north signal. Verify that the camera is unobstructed and both players reach the sail. This is local possession switching, not network co-op.
4. ASSET-LAYER.md remains a separate optional V4 copy workflow. No V4 import is implied. Do not use it on the runtime level.

Source-only evidence in Tests. Flow.cpp exercises the actual chapter rules with no Unreal runtime. check_fbx.py uses Blender 4.3.2 to re-import the source meshes. The animated first frame differs from rest-pose stature. B05 fitting colors and stride are interim. No release-quality character, artwork, collision, water physics, native asset, game build or performance acceptance yet.

## SH01-SAVE · Dawn Garden

F5 writes a manual checkpoint, F9 loads it. F8 restores the separate automatic slot updated at objective changes, optical adjustments and completed bridges. Each slot keeps its latest checkpoint. Load places both travelers on milestone anchors, not arbitrary last-frame positions. The active traveler, locked/unlocked states, partial bridge progress (rounded down to 1/255), ring and story progression are recorded. Camera inspection exits on restore. Includes no cross-chapter inventory or online synchronization.

Offline reproduction from world/ue with private inputs staged:

```sh
set -e
python verify_inputs.py
for t in Flow Checkpoint; do
  g++ -std=c++20 -Wall -Wextra -Werror -fsanitize=undefined -fno-sanitize-recover=all Tests/$t.cpp -o /tmp/$t
  /tmp/$t > /tmp/$t.log
done
blender -b --python-exit-code 1 -P Tests/landings.py -- /tmp/Checkpoint.log
```

UE-VERIFY must run Automation Test MoonGarden.Dawn.CheckpointRoundTrip, then test F5, F8 and F9 across a process restart in an isolated save profile. Verify simultaneous anchors and forced obstruction, invalid slot feedback, switch from the eyepiece, water recovery with partner at the fallback, and both bridge collision states after rolling back. The Blender BVH checks center support and sampled clearance against selected static mesh geometry only. Engine capsule sweeps, SaveGame disk persistence and input bindings remain unverified.

## AL01-BLOOM · Flower beds

The private bundle carries original FBXs in SourceArt and Z-up import copies in ImportArt. The editor consumes the latter. stage_meshes.py converts retained scenery with Blender 4.3.2. export_travelers.py makes both private ImportArt/Travelers copies from the verified B05 file. source-art.json locks this delivery's bytes. A new export requires validating the changed files and updating the inventory.

Run Tests/check_fbx.py and Tests/branches.py in Blender with --background --python-exit-code 1 -P. The two side loops start beyond MoonGate. Clear the arch before turning west. When walking abreast, the western test goes through (15,15) metres and returns via (17,16) to avoid the post and stone. Validation uses the original meadow and listed blocking meshes. Repeat on any replacement scenery in PIE.

J saves, K loads the manual slot and L loads the automatic slot alongside the earlier function keys. Either traveler can take either fragment on foot. Check that the chime spatializes, that each appears once on its side of the observatory, and that loading a previous slot returns the correct items. Pre-collection format v1 loads with empty beds in the inventory. Confirm completion with zero, either or both fragments. In PIE test the Cable Component plugin, hand attachments, cooperation paused on leaving the bridge, camera steering and dialogue timing.

## AL01-RELAY · Northern signal

The assembled map uses the original northern pad, a separate bronze messenger with independent collision, a pulsing lens, and a mechanical transport effect. Calibrate the dial, approach the signal and press E. Return within 2.65 metres after the subtitle sequence to replay it before boarding. Check the idle, calling and recalled states on a save reload. The script lines use timed subtitles. Voice recording remains open.

The release contains 25 retained source assets and 22 aligned FBX import copies with recorded hashes. For the actual compass paths use the Flow.log output above with this invocation.

```sh
blender -b --python-exit-code 1 -P Tests/branches.py -- /tmp/Flow.log
```

The test samples static surfaces on the open bridge. Confirm both traveler paths, a 4 cm bridge lip, capsule contacts with the messenger and pillar, lantern visibility, Chinese text and two audio cues in UE. The original V4 files still require separate authorized transfer.
