"""Apply the First Light V4 reusable layer to an isolated UE editor map copy."""
from collections import Counter, defaultdict
from itertools import permutations, product
import json
import math
import os
from pathlib import Path
import struct
import sys

WORLD_SIGN = (1, -1, 1)
WORLD_BASIS = tuple(enumerate(WORLD_SIGN))
IDENTITY = ((1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1))
COUNTS = {"VerifiedCC0_Rocks": 110, "VerifiedCC0_Trees": 150,
          "VerifiedCC0_Understory": 350, "VerifiedCC0_ScenicLandmarks": 7}
COLLIDERS = {"VerifiedCC0_Rocks", "VerifiedCC0_Trees"}
SCENIC = "VerifiedCC0_ScenicLandmarks"
OLD = {"Forest", "Stone", "Wildflowers", "PaleSpines"}
BASE = "/Game/MoonPort/Rebuild01"
MAP = BASE + "/Maps/L_FirstLight_GroveV5_AssetLayer"
DEST = BASE + "/FirstLightV4_Imported"
TAG = "MoonGarden_ReusableAssetLayer_v4"
FAR = "FirstLight_DistantRetained"
MESH_FILE = "FirstLight_StaticMeshes.glb"
EPS = 0.002


def require(ok, message):
    if not ok:
        raise RuntimeError(message)


def glb_signatures(path):
    with path.open("rb") as stream:
        magic, version, size, length, kind = struct.unpack("<4sIIII", stream.read(20))
        require(magic == b"glTF" and version == 2 and kind == 0x4E4F534A
                and 20 + length <= size, "Invalid GLB header")
        doc = json.loads(stream.read(length))
        stream.seek(0, 2)
        require(stream.tell() == size, "Truncated GLB")
    nodes, meshes, accessors = (doc[k] for k in ("nodes", "meshes", "accessors"))
    require(sorted(n["mesh"] for n in nodes) == list(range(len(meshes)))
            and all(set(n) <= {"mesh", "name"} for n in nodes),
            "Expected one identity source node per GLB mesh")
    result = {}
    for node in nodes:
        name, primitives = node["name"], meshes[node["mesh"]]["primitives"]
        require(name not in result and all(p.get("mode", 4) == 4 for p in primitives),
                "Mesh names must be unique and triangulated")
        boxes = [accessors[p["attributes"]["POSITION"]] for p in primitives]
        lo = [min(a["min"][j] for a in boxes) for j in range(3)]
        hi = [max(a["max"][j] for a in boxes) for j in range(3)]
        # Blender's Y-up glTF exporter stores (x, z, -y) in metres.
        bbox = ((lo[0], -hi[2], lo[1]), (hi[0], -lo[2], hi[1]))
        triangles = sum(accessors[p["indices"]]["count"] for p in primitives) // 3
        result[name] = (bbox, triangles, len({p["material"] for p in primitives}))
    require(all("bufferView" in image and "uri" not in image for image in doc.get("images", []))
            and all("uri" not in buffer for buffer in doc.get("buffers", [])),
            "External GLB resources are not accepted")
    return result


def close(a, b, tolerance=EPS):
    return len(a) == len(b) and all(abs(x-y) <= tolerance for x, y in zip(a, b))


def affine(matrix):
    return (len(matrix) == 4 and all(len(row) == 4 and all(math.isfinite(v) for v in row)
                                     for row in matrix) and close(matrix[3], IDENTITY[3], 1e-8))


def pose(matrix, imported_basis):
    """C W B^-1, with C the map convention and B the measured local mesh basis."""
    linear = [tuple(WORLD_SIGN[r] * matrix[r][axis] * sign for axis, sign in imported_basis)
              for r in range(3)]
    translation = tuple(WORLD_SIGN[r] * matrix[r][3] * 100 for r in range(3))
    columns = tuple(zip(*linear))
    scales = tuple(math.hypot(*axis) for axis in columns)
    require(min(scales) > 1e-5, "Degenerate instance scale")
    unit = [tuple(v/s for v in axis) for axis, s in zip(columns, scales)]
    x, y, z = unit
    require(close((x[1]*y[2]-x[2]*y[1], x[2]*y[0]-x[0]*y[2],
                   x[0]*y[1]-x[1]*y[0]), z, 1e-5),
            "Unsupported reflection or shear")
    return translation, unit, scales


def load_inputs(folder):
    doc = json.loads((folder / "FirstLight_Instances.json").read_text(encoding="utf-8"))
    meshes = glb_signatures(folder / MESH_FILE)
    far = glb_signatures(folder / (FAR + ".glb"))
    require(len(meshes) == doc["asset_count"] == 21 and set(meshes) == set(doc["assets"]),
            "The 21 originals must match the transfer GLB")
    require(set(far) == {"PaleSpines_DistantRetained"}, "Missing separately retained far-only skyline")
    require(len(doc["instances"]) == doc["instance_count"] == sum(COUNTS.values())
            and Counter(i["group"] for i in doc["instances"]) == COUNTS,
            "V4 requires all four groups and 617 placements")
    require(len({i["name"] for i in doc["instances"]}) == sum(COUNTS.values()),
            "Duplicate placement names")
    items = defaultdict(list)
    for name, (bbox, triangles, slots) in meshes.items():
        expected = doc["assets"][name]["signature"]
        require(triangles == expected["triangles"] and slots == expected["materials"]
                and all(close(got, source, 1e-5) for got, source in zip(bbox, expected["bbox_m"])),
                "Manifest does not describe mesh " + name)
    for item in doc["instances"]:
        name, matrix = item["asset"], item["blender_world_m"]
        require(name in meshes and affine(matrix), "Invalid placement: " + item["name"])
        location, unit, scale = pose(matrix, WORLD_BASIS)
        candidate = item["ue_convention_candidate"]["matrix_row_major_cm"]
        require(affine(candidate) and close(location, [r[3] for r in candidate[:3]])
                and all(close(tuple(v*s for v in axis), col, 1e-5)
                        for axis, s, col in zip(unit, scale, zip(*(r[:3] for r in candidate[:3])))),
                "Recorded candidate conflicts with Blender placement: " + item["name"])
        items[name].append(item)
    require(set(items) == set(meshes) and all(len({i["group"] for i in group}) == 1
            for group in items.values()), "Inconsistent mesh use across groups")
    return items, meshes, next(iter(far.values()))


def converted_bounds(bounds, basis):
    lo, hi = bounds
    return (tuple(100*(lo[i] if sign > 0 else -hi[i]) for i, sign in basis),
            tuple(100*(hi[i] if sign > 0 else -lo[i]) for i, sign in basis))


def calibrate(source_bounds, actual_bounds):
    matches = []
    for indexes in permutations(range(3)):
        parity = (-1)**sum(indexes[i] > indexes[j] for i in range(3) for j in range(i+1, 3))
        for signs in product((-1, 1), repeat=3):
            if parity * math.prod(signs) != -1:
                continue
            basis = tuple(zip(indexes, signs))
            if all(all(close(a, b, 1.0) for a, b in zip(converted_bounds(source_bounds[n], basis), bounds))
                   for n, bounds in actual_bounds.items()):
                matches.append(basis)
    require(len(matches) == 1,
            "Importer basis not uniquely confirmed; inspect import units and asymmetric meshes")
    return matches[0]


def ground_point(item, bounds):
    lo, hi = bounds
    p = ((lo[0]+hi[0])*0.5, (lo[1]+hi[1])*0.5, lo[2], 1)
    return tuple(100 * sign * sum(a*b for a, b in zip(row, p))
                 for sign, row in zip(WORLD_SIGN, item["blender_world_m"]))


def native(folder, inputs):
    import unreal as u

    items, signatures, far = inputs
    world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
    require(world is not None and world.get_path_name().split(".")[0] == MAP,
            "Open the separate V4 authoring map copy at " + MAP + " first")
    actor_api = u.get_editor_subsystem(u.EditorActorSubsystem)
    original = actor_api.get_all_level_actors()
    expected = OLD | {"Meadow", "Paving", "Bridge", "MoonGate", "DewTower",
                      "Orrery", "Sail", "Beacon"}
    counts = Counter(a.get_actor_label() for a in original)
    require(all(counts[label] == 1 for label in expected), "Missing or ambiguous original map landmarks")
    require(not any(a.get_actor_label().startswith(("Reuse_", "FLV4_")) or
                    {TAG, "MoonGarden_ReusableAssetLayer_v1"}.intersection(map(str, a.tags))
                    for a in original), "An asset layer already exists; use a clean copy")
    labels = {a.get_actor_label(): a for a in original}
    require(all(labels[label].get_level().get_path_name().split(".")[0] == MAP for label in expected),
            "Required actors belong to another level; keep shared sublevels untouched")
    old_components = [(labels[label], labels[label].get_component_by_class(u.StaticMeshComponent))
                      for label in sorted(OLD)]
    require(all(comp is not None and len(a.get_components_by_class(u.StaticMeshComponent)) == 1
                for a, comp in old_components), "Expected the original standalone scenery actors")
    ignores = [a for a in original if a != labels["Meadow"]]
    count = 0
    for name, group in items.items():
        for item in group:
            if item["group"] == SCENIC:
                continue
            x, y, z = ground_point(item, signatures[name][0])
            hit = u.SystemLibrary.line_trace_single_new(
                world, u.Vector(x, y, z+500), u.Vector(x, y, z-500),
                u.TraceTypeQuery.TRACE_TYPE_QUERY1, True, ignores, u.DrawDebugTrace.NONE, True)
            require(hit is not None and hit.blocking_hit and hit.hit_actor == labels["Meadow"]
                    and abs(hit.impact_point.z-z) <= 8.0,
                    "Actual Meadow does not match V4 ground point " + item["name"])
            count += 1
    require(count == 610, "Unexpected ground proof count")
    if os.environ.get("MOON_GARDEN_V4_APPLY") != "1":
        u.log("First Light V4: inputs and 610 Meadow traces pass; no editor changes. "
              "Set MOON_GARDEN_V4_APPLY=1 to import/place on this copy.")
        return

    asset_api = u.EditorAssetLibrary
    require(not asset_api.does_directory_exist(DEST), "V4 import folder already exists; never overwrite")
    tools = u.AssetToolsHelpers.get_asset_tools()

    def import_meshes(filename, subfolder):
        task = u.AssetImportTask()
        task.filename = str(folder / filename)
        task.destination_path = DEST + "/" + subfolder
        task.automated = True
        task.async_ = False
        task.replace_existing = False
        task.save = False
        tools.import_asset_tasks([task])
        return [o for o in task.get_objects() if isinstance(o, u.StaticMesh)]

    imported = import_meshes(MESH_FILE, "Prototypes")
    skyline = import_meshes(FAR + ".glb", "Skyline")
    by_name = {m.get_name(): m for m in imported}
    require(len(imported) == len(by_name) == 21 and set(by_name) == set(signatures)
            and len(skyline) == 1,
            "Import must keep 21 exact prototype names and a separate skyline; check Interchange settings")
    by_name[FAR] = skyline[0]
    require(all(m.get_path_name().startswith(DEST + "/") for m in by_name.values()),
            "Import references an asset outside the isolated destination")
    signatures = dict(signatures, **{FAR: far})
    actual = {}
    for name, mesh in by_name.items():
        _, tris, slots = signatures[name]
        require(mesh.get_num_triangles(0) == tris and mesh.get_num_sections(0) == slots
                and all(mesh.get_material(i) is not None for i in range(slots)),
                "Native mesh or material sections differ: " + name)
        box = mesh.get_bounding_box()
        actual[name] = ((box.min.x, box.min.y, box.min.z), (box.max.x, box.max.y, box.max.z))
    basis = calibrate({n: s[0] for n, s in signatures.items()}, actual)
    mesh_editor = u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
    for name, group in items.items():
        if group[0]["group"] in COLLIDERS:
            mesh = by_name[name]
            if mesh_editor.get_simple_collision_count(mesh) < 1:
                mesh_editor.add_simple_collisions(mesh, u.ScriptCollisionShapeType.NDOP10_Z)
            require(mesh_editor.get_simple_collision_count(mesh) > 0,
                    "Missing simple collision: " + name)

    batches = {name: [(i["name"], pose(i["blender_world_m"], basis)) for i in group]
               for name, group in items.items()}
    batches[FAR] = [(FAR, pose(IDENTITY, basis))]
    subobjects = u.get_engine_subsystem(u.SubobjectDataSubsystem)
    funcs = u.SubobjectDataBlueprintFunctionLibrary
    made, changed = [], []
    try:
        with u.ScopedEditorTransaction("Apply exact First Light V4 reusable assets"):
            for name, batch in sorted(batches.items()):
                actor = actor_api.spawn_actor_from_class(u.StaticMeshActor, u.Vector(0, 0, 0))
                require(actor is not None, "Could not spawn V4 actor: " + name)
                made.append(actor)
                require(actor.get_level().get_path_name().split(".")[0] == MAP,
                        "The current editor sublevel is not the isolated map")
                actor.set_actor_label("FLV4_" + name)
                actor.set_editor_property("tags", [u.Name(TAG)])
                root = actor.get_component_by_class(u.StaticMeshComponent)
                handles = subobjects.k2_gather_subobject_data_for_instance(actor)
                assoc = lambda handle: funcs.get_associated_object(funcs.get_data(handle))
                root_handle = next((h for h in handles if assoc(h) == root), None)
                require(root_handle is not None, "No valid HISM parent: " + name)
                handle, reason = subobjects.add_new_subobject(u.AddNewSubobjectParams(
                    parent_handle=root_handle, new_class=u.HierarchicalInstancedStaticMeshComponent,
                    conform_transform_to_parent=True))
                comp = assoc(handle)
                require(isinstance(comp, u.HierarchicalInstancedStaticMeshComponent)
                        and comp.get_owner() == actor, "HISM creation failed: " + str(reason))
                comp.set_mobility(u.ComponentMobility.STATIC)
                comp.set_static_mesh(by_name[name])
                keep_collision = name in items and items[name][0]["group"] in COLLIDERS
                comp.set_collision_profile_name("BlockAll" if keep_collision else "NoCollision")
                transforms = [u.Transform(location=u.Vector(*p), scale=u.Vector(*s),
                                           rotation=u.MathLibrary.make_rotation_from_axes(
                                               *(u.Vector(*a) for a in axes)))
                              for _, (p, axes, s) in batch]
                indices = comp.add_instances(transforms, True, True, keep_collision)
                require(len(indices) == comp.get_instance_count() == len(batch)
                        and len(set(indices)) == len(indices), "Incomplete instance batch: " + name)
                for index, (label, (p, axes, scales)) in zip(indices, batch):
                    value = comp.get_instance_transform(index, True)
                    require(value is not None, "Missing placed instance: " + label)
                    for k, probe in enumerate(((0, 0, 0), (100, 0, 0), (0, 100, 0), (0, 0, 100))):
                        v = u.MathLibrary.transform_location(value, u.Vector(*probe))
                        expected_point = p if not k else tuple(
                            x+100*a*scales[k-1] for x, a in zip(p, axes[k-1]))
                        require(close((v.x, v.y, v.z), expected_point, 0.05),
                                "Native transform mismatch: " + label)
            # A new skyline is present before making the old combined near/far
            # mesh invisible. Other geometry and gameplay actors stay untouched.
            for actor, component in old_components:
                changed.append((actor, component, component.get_editor_property("visible"),
                                actor.get_actor_enable_collision()))
                component.set_visibility(False, False)
                actor.set_actor_enable_collision(False)
    except Exception:
        for actor, comp, visible, collision in reversed(changed):
            comp.set_visibility(visible, False)
            actor.set_actor_enable_collision(collision)
        for actor in reversed(made):
            actor_api.destroy_actor(actor)
        raise
    u.log("First Light V4: 617 instances and far-only skyline placed; not saved. "
          "Review materials, collisions, HISM persistence after reopen, and runtime before acceptance.")


if __name__ == "__main__":
    configured = os.environ.get("MOON_GARDEN_V4_DIR")
    if configured:
        folder = Path(configured).resolve()
        native(folder, load_inputs(folder))
    elif len(sys.argv) == 2:
        batches, _, _ = load_inputs(Path(sys.argv[1]))
        print(f"OFFLINE: {len(batches)} prototypes, {sum(map(len, batches.values()))} placements + skyline")
    else:
        raise SystemExit("Set MOON_GARDEN_V4_DIR in Unreal or pass the extracted directory to Python.")
