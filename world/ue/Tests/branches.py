"""Check the Dawn Garden flower paths with Blender -b --python-exit-code 1 -P Tests/branches.py.

Coordinates use Blender metres. The 1.76 m capsule covers both travelers.
Samples test static floor and clearance. UE movement still needs PIE verification.
"""
import ast
from math import ceil, dist
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree


PROJECT = Path(__file__).resolve().parents[1]
# Retain the path control points when packaging the UE project by itself.
ROAD = [(16, 13), (23, 18), (24, 24), (19, 32), (15, 38)]
EAST = [(24, 24), (34, 25), (40, 32), (35, 39), (23, 42), (15, 38)]
WEST = [(16, 13), (9, 19), (7, 25), (12, 30), (19, 32)]
RADIUS = .32
STRIDE = .10


def literal(path, name):
    for node in ast.parse(path.read_text()).body:
        if isinstance(node, ast.Assign) and getattr(node.targets[0], 'id', None) == name:
            return ast.literal_eval(node.value)
    raise ValueError(f'{name} missing from {path}')


def load(name):
    source = PROJECT / 'ImportArt/Garden' / (name + '.fbx')
    bpy.ops.import_scene.fbx(filepath=str(source))
    obj, = [mesh for mesh in bpy.context.selected_objects if mesh.type == 'MESH']
    return BVHTree.FromPolygons([obj.matrix_world @ v.co for v in obj.data.vertices],
                                [face.vertices[:] for face in obj.data.polygons])


def check_pad(name, pad):
    x, y, z = placements[name]
    assert (x / 100, -y / 100) == pad, (name, 'off route')
    origin = (*pad, 15)
    foot = meadow.ray_cast(origin, (0, 0, -1), 15)[0]
    surface = beacon.ray_cast(origin, (0, 0, -1), 15)[0]
    assert surface and foot and abs(surface.z - foot.z - .19) < .001, (name, foot, surface)
    assert 1.0 <= z / 100 - surface.z <= 1.02, (name, 'pickup height', z, surface)
    print(name, 'ground', round(foot.z, 3), 'pad', round(surface.z, 3), 'mote', z / 100)


def samples(route):
    for a, b in zip(route, route[1:]):
        steps = ceil(dist(a, b) / STRIDE)
        for i in range(steps):
            yield Vector(a).lerp(Vector(b), i / steps)
    yield Vector(route[-1])


def check_loop(label, route):
    length = 0
    steepest = 0
    closest = (float('inf'), '', None)
    previous = None
    assert route[0] == route[-1]
    for x, y in samples(route):
        foot, normal, _, _ = meadow.ray_cast((x, y, 15), (0, 0, -1), 15)
        assert foot is not None and normal.z > .72, ('unsafe floor', x, y, normal)
        if previous is not None:
            delta = foot - previous
            length += delta.length
            steepest = max(steepest, abs(delta.z) / delta.xy.length)
        previous = foot
        # The taller body has 32 cm hemispheres and 112 cm of cylindrical core.
        for height in range(32, 145, 8):
            point = foot + Vector((0, 0, height / 100))
            for name, tree in blockers.items():
                gap = tree.find_nearest(point, min(closest[0], 3))[3]
                if gap is not None and gap < closest[0]:
                    closest = (gap, name, point)
    assert steepest < .95, ('grade', steepest)
    assert closest[0] > RADIUS + .08, ('blocked', closest)
    print('%s %.2f m, max grade %.1f%%, nearest axis clearance %.3f m to %s at %s'
          % (label, length, 100 * steepest, *closest))


def paired_loop(label, route):
    # Two lanes offset by 45 cm, with corners cut back so each stays on the route.
    points = [Vector(p) for p in route[:-1]]
    offsets = []
    for i, point in enumerate(points):
        before = (point - points[i - 1]).normalized()
        after = (points[(i + 1) % len(points)] - point).normalized()
        offsets.append((before + after).orthogonal() * (.45 / (1 + before.dot(after))))
    for sign in (-1, 1):
        lane = [point + sign * offset for point, offset in zip(points, offsets)]
        check_loop(f'{label} lane {sign}', lane + lane[:1])


authoring = PROJECT.parent / 'tools/terrain.py'
if authoring.exists():
    paths = literal(authoring, 'paths')
    assert (ROAD, EAST, WEST) == (paths[2][2:7], paths[3], paths[4]), 'Review changed roads'
placements = literal(PROJECT / 'assemble.py', 'MOTE_POSITIONS')
bpy.ops.wm.read_factory_settings(use_empty=True)
meadow = load('Meadow')
beacon = load('Beacon')
blockers = {name: load(name) for name in ('Forest', 'Stone', 'MoonGate', 'DewTower', 'Orrery')}
check_pad('StarEast', EAST[2])
check_pad('StarWest', WEST[2])
east_loop = EAST + [ROAD[3], ROAD[2]]
west_loop = WEST + [ROAD[2], ROAD[1], ROAD[0]]
check_loop('East', east_loop)
check_loop('West', west_loop)
paired_loop('East', east_loop)
# Stay north of the flag and approach the stone gate head on when walking abreast.
paired_loop('West', [ROAD[0], (15, 15)] + west_loop[1:-1] + [(17, 16), ROAD[0]])
