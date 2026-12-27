"""Native UE5 replacement authoring layer for ENV-GARDEN-01.
Run on a separately saved COPY of L_FirstLight_GroveV5, named
L_FirstLight_GroveV5_AssetLayer, after importing selected CC0 meshes.
Never run on the original map. No downloads or generated geometry.
Set MOON_GARDEN_ASSETS to a local JSON manifest (mesh paths, source, license).
Source geometry uses metres (east X / north Y); UE imported axes are X,-Y.
"""
import json, os, math
from pathlib import Path
import unreal as u

HERE = Path(__file__).resolve().parent
PLAN = json.loads((HERE / "asset_layer_layout.json").read_text())
MAP_NAME = "L_FirstLight_GroveV5_AssetLayer"
OLD = {"Forest", "Stone", "Wildflowers"}
TAG = "MoonGarden_ReusableAssetLayer_v1"

def fail(message):
    raise RuntimeError(message)

def main():
    config_path = os.environ.get("MOON_GARDEN_ASSETS")
    if not config_path:
        fail("Set MOON_GARDEN_ASSETS to the local approved asset manifest")
    manifest = json.loads(Path(config_path).read_text())
    editor = u.get_editor_subsystem(u.UnrealEditorSubsystem)
    world = editor.get_editor_world()
    if world.get_name() != MAP_NAME:
        fail("Open a separate map copy named " + MAP_NAME)
    actors = u.get_editor_subsystem(u.EditorActorSubsystem)
    mesh_editor = u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
    original = actors.get_all_level_actors()
    labels = {a.get_actor_label(): a for a in original}
    if not OLD.issubset(labels) or "Meadow" not in labels:
        fail("Expected original geometry labels; preserve the source scene")
    if any(TAG in [str(t) for t in a.tags] for a in original):
        fail("Layer already exists; do not duplicate")
    loaded = {}
    for cat in ("tree", "rock", "flower"):
        items = manifest.get(cat, [])
        if not items:
            fail("No approved imported meshes for " + cat)
        loaded[cat] = []
        for item in items:
            if item.get("license") != "CC0" or not item.get("source"):
                fail("CC0 provenance required")
            mesh = u.EditorAssetLibrary.load_asset(item["mesh"])
            if not isinstance(mesh, u.StaticMesh):
                fail("Missing imported StaticMesh: " + item["mesh"])
            if cat != "flower" and mesh_editor.get_simple_collision_count(mesh) < 1:
                fail("Set suitable simple collision for " + item["mesh"])
            if cat == "tree" and mesh_editor.get_lod_count(mesh) < 2:
                fail("Tree requires LODs: " + item["mesh"])
            bounds = mesh.get_bounding_box()
            size = bounds.max - bounds.min
            if min(size.x, size.y, size.z) <= 0:
                fail("Invalid mesh bounds")
            loaded[cat].append((mesh, bounds, size))
    # Trace the imported Meadow only, not temporary replacement or obsolete assets.
    ignores = [a for a in original if a != labels["Meadow"]]
    validated = []
    for i, p in enumerate(PLAN["points"]):
        x,y,z = 100*p["x"], -100*p["y"], 100*p["z"]
        start, end = u.Vector(x,y,z+3000), u.Vector(x,y,z-3000)
        hit = u.SystemLibrary.line_trace_single_new(world, start, end,
            u.TraceTypeQuery.TRACE_TYPE_QUERY1, True, ignores,
            u.DrawDebugTrace.NONE, True)
        if hit is None:
            fail("Terrain ray missed Meadow at point " + str(i))
        floor = hit.get_editor_property("impact_point").z
        if abs(floor-z)>80:
            fail("Terrain/axis mismatch at point " + str(i))
        validated.append(floor)
    made = []
    hidden = []
    try:
        with u.ScopedEditorTransaction("Assemble approved reusable scene assets"):
            for i,p in enumerate(PLAN["points"]):
                cat = p["category"]
                mesh,bounds,size = loaded[cat][i % len(loaded[cat])]
                # Fit full rotated bounding circle, not just a tree trunk.
                max_r = 100*p["radius"]
                target_h = 100*p.get("height", 1)
                scale = min(2*max_r/math.hypot(size.x,size.y),target_h/size.z)
                angle = math.radians(p["yaw"])
                cx = (bounds.min.x+bounds.max.x)*.5*scale
                cy = (bounds.min.y+bounds.max.y)*.5*scale
                loc = u.Vector(100*p["x"]-(cx*math.cos(angle)-cy*math.sin(angle)),
                               -100*p["y"]-(cx*math.sin(angle)+cy*math.cos(angle)),
                               validated[i]-bounds.min.z*scale-2)
                actor = actors.spawn_actor_from_object(mesh,loc,u.Rotator(yaw=p["yaw"]))
                if actor is None:
                    fail("Asset spawn failed at " + str(i))
                made.append(actor)
                actor.set_actor_label("Reuse_"+cat+"_"+str(i).zfill(3))
                actor.set_editor_property("tags", [u.Name(TAG)])
                actor.set_actor_scale3d(u.Vector(scale,scale,scale))
                actor.set_actor_enable_collision(cat != "flower")
            # Hide obsolete geometry only AFTER every replacement exists.
            for label in OLD:
                a=labels[label]
                hidden.append(a)
                a.set_actor_hidden_in_game(True)
                a.set_is_temporarily_hidden_in_editor(True)
                a.set_actor_enable_collision(False)
    except Exception:
        for a in made:
            actors.destroy_actor(a)
        # Original visibility/collision should be restored through Undo if a
        # failure occurred while changing the source layer; reload unsaved copy.
        for a in hidden:
            a.set_actor_hidden_in_game(False)
            a.set_is_temporarily_hidden_in_editor(False)
            a.set_actor_enable_collision(True)
        raise
    u.log("Placed "+str(len(made))+" verified-ground reusable mesh actors. "
          "Review scale, materials, collision and frame cost before saving; "
          "do not treat authoring actors as final optimized instances.")

if __name__ == "__main__":
    if os.environ.get("MOON_GARDEN_V4_DIR"):
        from runpy import run_path
        run_path(str(HERE / "asset_layer_v4.py"), run_name="__main__")
    else:
        main()
