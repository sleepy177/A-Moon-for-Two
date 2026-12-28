"""Check the Dawn Garden flower paths with Blender -b --python-exit-code 1 -P Tests/branches.py.

Coordinates use Blender metres. The 1.76 m capsule covers both travelers.
Samples test static floor and clearance. UE movement still needs PIE verification.
"""
import ast
import sys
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


def surface_at(x,y):
    foot,normal,_,_=meadow.ray_cast((x,y,15),(0,0,-1),15)
    if 78<=y<=93:
        # A capsule spans the 2 cm gaps between the individual light-bridge planks.
        for offset in (0,.03,-.03):
            hit,up,_,_=skyway.ray_cast((x,y+offset,15),(0,0,-1),15)
            if hit is not None:
                if foot is None or hit.z>foot.z:
                    return Vector((x,y,hit.z)),up
                break
    return foot,normal


def check_walk(label, route):
    length = 0
    steepest = 0
    bridge_step = 0
    closest = (float('inf'), '', None)
    previous = None
    for x, y in samples(route):
        foot, normal = surface_at(x,y)
        assert dist((x,y),relay) > .42+RADIUS+.05, ('relay collision',x,y)
        assert foot is not None and normal.z > .72, ('unsafe floor', x, y, normal)
        if previous is not None:
            delta = foot - previous
            length += delta.length
            if 78<=y<=93:
                # The last bridge meets the meadow at a discrete step.
                bridge_step = max(bridge_step, abs(delta.z))
            else:
                steepest = max(steepest, abs(delta.z) / delta.xy.length)
        previous = foot
        # The taller body has 32 cm hemispheres and 112 cm of cylindrical core.
        for height in range(32, 145, 8):
            point = foot + Vector((0, 0, height / 100))
            for name, tree in blockers.items():
                gap = tree.find_nearest(point, min(closest[0], 3))[3]
                if gap is not None and gap < closest[0]:
                    closest = (gap, name, point)
    assert bridge_step < .05, ('bridge lip',bridge_step)
    if bridge_step: print('Maximum deck step %.1f cm' % (bridge_step * 100))
    assert steepest < .95, ('grade', steepest)
    assert closest[0] > RADIUS + .08, ('blocked', closest)
    print('%s %.2f m, max grade %.1f%%, nearest axis clearance %.3f m to %s at %s'
          % (label, length, 100 * steepest, *closest))


def paired_loop(label, route):
    assert route[0]==route[-1]
    # Two lanes offset by 45 cm, with corners cut back so each stays on the route.
    points = [Vector(p) for p in route[:-1]]
    offsets = []
    for i, point in enumerate(points):
        before = (point - points[i - 1]).normalized()
        after = (points[(i + 1) % len(points)] - point).normalized()
        offsets.append((before + after).orthogonal() * (.45 / (1 + before.dot(after))))
    for sign in (-1, 1):
        lane = [point + sign * offset for point, offset in zip(points, offsets)]
        check_walk(f'{label} lane {sign}', lane + lane[:1])


authoring = PROJECT.parent / 'tools/terrain.py'
if authoring.exists():
    paths = literal(authoring, 'paths')
    assert (ROAD, EAST, WEST) == (paths[2][2:7], paths[3], paths[4]), 'Review changed roads'
placements = literal(PROJECT / 'assemble.py', 'MOTE_POSITIONS')
bpy.ops.wm.read_factory_settings(use_empty=True)
meadow = load('Meadow')
beacon = load('Beacon')
skyway = load('Skyway')
rx,ry,_ = literal(PROJECT / 'assemble.py','RELAY_BASE')
relay=(rx/100,-ry/100)
blockers = {name: load(name) for name in ('Forest', 'Stone', 'MoonGate', 'DewTower', 'Orrery')}
check_pad('StarEast', EAST[2])
check_pad('StarWest', WEST[2])
east_loop = EAST + [ROAD[3], ROAD[2]]
west_loop = WEST + [ROAD[2], ROAD[1], ROAD[0]]
check_walk('East', east_loop)
check_walk('West', west_loop)
paired_loop('East', east_loop)
# Stay north of the flag and approach the stone gate head on when walking abreast.
paired_loop('West', [ROAD[0], (15, 15)] + west_loop[1:-1] + [(17, 16), ROAD[0]])


# Start beside the eyepiece, turn around the fixed dial, pass the relay on either
# side at the actual save anchors, then cross the fully extended light bridge.
for side in (-1,1):
    lane=[(11+side*1.1,48.3),(11+side*1.90,49.6),(11+side*1.90,52.6),
          (15+side*.6,56),(21+side*.95,59.8),(21+side*.95,61),
          (21+side*.95,62.3),(27+side*.5,69),(30+side*.5,75),(30+side*.5,94)]
    check_walk(f'Relay to sail {side}',lane)

# Optional path stream from the compiled production compass in Tests/Flow.cpp.
if '--' in sys.argv:
    paths = {}
    for row in Path(sys.argv[-1]).read_text().splitlines():
        if row.startswith('guide '):
            _, traveler, caller, x, y = row.split()
            paths.setdefault((traveler,caller), []).append((float(x),float(y)))
    assert len(paths)==4
    for key, path in paths.items():
        assert path[0][1]==48.3 and path[-1][1]>93.4
        check_walk('Compass ' + str(key), path)
