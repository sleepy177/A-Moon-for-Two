"""Author the Dawn Garden star fragment, in metres, viewed from -Y."""
from math import cos, radians, sin
from pathlib import Path

import bmesh
import bpy

OUT = Path(__file__).resolve().parent / "SourceArt/Garden/StarMote.fbx"
CORE, FACET, BRONZE, PATINA = range(4)
FINISHES = (
    ("MoteCore", (.98, .76, .29), .16, .12, 1.7),
    ("MoteFacet", (.49, .79, .85), .12, .19, .55),
    ("MoteBronze", (.33, .195, .055), .92, .39, 0),
    ("MotePatina", (.018, .064, .076), .50, .53, 0),
)


def finish(name, rgb, metallic, roughness, glow):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*rgb, 1)
    mat.use_nodes = True
    shader = mat.node_tree.nodes['Principled BSDF']
    shader.inputs['Base Color'].default_value = mat.diffuse_color
    shader.inputs['Metallic'].default_value = metallic
    shader.inputs['Roughness'].default_value = roughness
    if glow:
        shader.inputs['Emission Color'].default_value = mat.diffuse_color
        shader.inputs['Emission Strength'].default_value = glow
    return mat


def star(mesh):
    """Four elongated rays with a thin girdle and a cut crown on each face."""
    outline = [(0, .224), (.027, .083), (.052, .045), (.085, .024),
               (.162, 0), (.085, -.024), (.052, -.045), (.027, -.083),
               (0, -.198), (-.027, -.083), (-.052, -.045), (-.085, -.024),
               (-.162, 0), (-.085, .024), (-.052, .045), (-.027, .083)]
    shank = []
    for side in (-1, 1):
        rim = [mesh.verts.new((x, side*.006, .051+z)) for x, z in outline]
        shank.append(rim)
        crown = [mesh.verts.new((x*.77, side*(.027 if i%4 else .019), .051+z*.77))
                 for i, (x, z) in enumerate(outline)]
        apex = mesh.verts.new((0, side*.071, .051))
        for i in range(len(rim)):
            edge = mesh.faces.new((rim[i-1], rim[i], crown[i], crown[i-1]))
            edge.material_index = FACET
            face = mesh.faces.new((crown[i-1], crown[i], apex))
            face.material_index = CORE if i % 4 != 2 else FACET
    front, back = shank
    for i in range(len(front)):
        mesh.faces.new((front[i-1], back[i-1], back[i], front[i])).material_index = FACET


def crescent(mesh):
    """Paired tapered ribs, chased grooves and seven almond-shaped apertures."""
    # Radial fraction and half thickness of the cast section. Recessed flats
    # are real geometry on both faces of the bronze, including the tips.
    profile = [(0, .010), (.052, .017), (.115, .017), (.135, .014),
               (.180, .014), (.20, .017), (.245, .017), (.755, .017),
               (.80, .017), (.820, .014), (.865, .014), (.885, .017),
               (.948, .017), (1, .010)]
    shells = []
    apertures = set()
    for side in (-1, 1):
        rows = []
        for i in range(-48, 49):
            angle = radians(i*2.5)
            taper = 1 - .95*(i/48)**2
            panel = (i+6) % 12
            opening = sin(radians((panel-1)*18)) if abs(i) < 41 and 1 <= panel <= 11 else 0
            row = []
            for j, (across, depth) in enumerate(profile):
                if j in (6, 7):
                    across = .5 + (across-.5)*(.08+.92*opening)
                radius = .256 + .019*cos(angle) - .095*taper*across
                row.append(mesh.verts.new((radius*sin(angle), side*depth*(.24+.76*taper),
                                           -radius*cos(angle))))
            rows.append(row)
            if -41 <= i < 41 and 1 <= panel < 11:
                apertures.add(i+48)
        shells.append(rows)
        for i, row in enumerate(rows[:-1]):
            other = rows[i+1]
            for j in range(len(profile)-1):
                if j == 6 and i in apertures:
                    continue
                face = mesh.faces.new((row[j], row[j+1], other[j+1], other[j]))
                face.material_index = PATINA if j in (2,3,4,8,9,10) else BRONZE
    # Bridge each boundary back to its matching vertex on the reverse face.
    front, back = shells
    opposite = {v: w for a, b in zip(front, back) for v,w in zip(a,b)}
    for edge in list(mesh.edges):
        a, b = edge.verts
        if edge.is_boundary and a in opposite and b in opposite:
            mesh.faces.new((a, b, opposite[b], opposite[a])).material_index = BRONZE


def unwrap(mesh):
    """Use planar cuts for the carved faces and unfold each aperture wall."""
    uv = mesh.uv_layers.new(name="UVMap").data
    walls = {}
    for poly in mesh.polygons:
        corners = [(i, mesh.vertices[mesh.loops[i].vertex_index].co) for i in poly.loop_indices]
        front = [v for i,v in corners if v.y < 0]
        if not front or len(front)==len(corners):
            center = .25 if front else .75
            base = .39+.147*.94 if poly.material_index in {CORE,FACET} else .01+.275*.94
            for i,v in corners:
                uv[i].uv = (center + (.94 if front else -.94)*v.x, base + .94*v.z)
            continue
        # Side quads share one edge with the next segment of each border.
        a,b = [mesh.loops[i].vertex_index for i,v in corners if v.y < 0]
        walls.setdefault(a, {})[b] = corners
        walls.setdefault(b, {})[a] = corners
    x,y = .005,.82
    while walls:
        start = min(walls)
        here = start
        while walls.get(here):
            end,corners = walls[here].popitem()
            del walls[end][here]
            if not walls[here]:
                del walls[here]
            if not walls.get(end):
                walls.pop(end,None)
            a,b = mesh.vertices[here].co,mesh.vertices[end].co
            width=(a-b).length*.69
            if x+width > .995:
                x,y=.005,y+.035
            for i,v in corners:
                offset = 0 if (v.x,v.z)==(a.x,a.z) else width
                uv[i].uv = (x+offset,y+v.y*.69)
            x+=width
            here=end
        x+=.005
    assert all(0 < min(loop.uv) and max(loop.uv) < 1 for loop in uv)


bpy.ops.wm.read_factory_settings(use_empty=True)
bm = bmesh.new()
star(bm)
crescent(bm)
bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
mesh = bpy.data.meshes.new("StarMote")
bm.to_mesh(mesh)
bm.free()
assert not mesh.validate()
for args in FINISHES:
    mesh.materials.append(finish(*args))
obj = bpy.data.objects.new(mesh.name, mesh)
bpy.context.scene.collection.objects.link(obj)
obj.select_set(True)
bpy.context.view_layer.objects.active = obj
unwrap(mesh)
mesh.calc_loop_triangles()
assert all(tri.area > 1e-11 for tri in mesh.loop_triangles)
bpy.ops.export_scene.fbx(filepath=str(OUT), use_selection=True, bake_anim=False,
                         axis_forward='Y', axis_up='Z', mesh_smooth_type='FACE', use_triangles=True)
