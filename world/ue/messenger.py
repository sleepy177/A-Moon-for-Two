"""Dawn Garden voice recorder. Blender 4.3.2, metres. The plinth rests at z=0."""
from math import cos, sin, tau, radians, hypot, sqrt
from pathlib import Path
import bmesh
import bpy
from mathutils import Vector

OUT = Path(__file__).resolve().parent / "SourceArt/Garden/Messenger.fbx"
LIGHT, GLASS, BRASS, OXIDE = range(4)
materials = [
    ("MoteCore", (.98,.76,.29), .16,.12,1.7),
    ("MoteFacet", (.49,.79,.85), .12,.19,.55),
    ("MoteBronze", (.33,.195,.055), .92,.39,0),
    ("MotePatina", (.018,.064,.076), .50,.53,0),
]
bpy.ops.wm.read_factory_settings(use_empty=True)
mesh = bmesh.new()
charts = []


def shell(profile, origin=(0,0,0), axis='Z', count=32, teeth=0, flute=0, path=None):
    """Turn an axial section, or transport it around the horn bend.
    Each entry gives distance, radius and the finish of the following band.
    """
    center = Vector(origin)
    u, v, w = {
        'Z': ((1,0,0),(0,1,0),(0,0,1)),
        'X': ((0,1,0),(0,0,1),(1,0,0)),
        '-Y': ((1,0,0),(0,0,1),(0,-1,0))
    }[axis]
    u, v, w = Vector(u), Vector(v), Vector(w)
    rows = []
    lengths = [0.]
    for j,(z,r,_) in enumerate(profile):
        if j:
            dz,dr = z-profile[j-1][0], r-profile[j-1][1]
            lengths.append(lengths[-1]+hypot(dz,dr))
        if path:
            p,v = path(z)
        else:
            p = center + z*w
        row = []
        if r:
            for i in range(count):
                a = tau*i/count
                scale = 1+flute*cos(8*a)
                if teeth and r>.085 and i%4 in (1,2):
                    scale += .13
                row.append(mesh.verts.new(p+r*scale*(cos(a)*u+sin(a)*v)))
        else:
            row = [mesh.verts.new(p)]*count
        rows.append(row)
    # Unroll the sweep; retain both coordinates at the longitudinal seam.
    width = tau*sum(r for z,r,m in profile)/len(profile)
    chart = []
    for j in range(len(rows)-1):
        for i in range(count):
            points = {}
            for k,t in [(j,i),(j,i+1),(j+1,i+1),(j+1,i)]:
                vert = rows[k][t%count]
                points[vert] = (width*(t if profile[k][1] else i+.5)/count,lengths[k])
            face = mesh.faces.new(list(points))
            face.material_index = profile[j][2]
            chart.append((face,points))
    charts.append((width,lengths[-1],chart))


# Weathered stepped foot with two deep recessed collars and a socketed base.
shell([(0,0,OXIDE),(0,.304,BRASS),(.018,.324,OXIDE),(.037,.324,BRASS),
       (.047,.305,BRASS),(.048,.282,OXIDE),(.058,.278,BRASS),
       (.07,.29,BRASS),(.081,.284,OXIDE),(.113,.235,BRASS),
       (.117,.228,OXIDE),(.119,.216,BRASS),(.124,.213,BRASS),
       (.137,.224,BRASS),(.145,.224,OXIDE),(.152,.209,OXIDE),(.152,0,OXIDE)],
      count=44)
for i in range(12):
    a=tau*i/12
    shell([(0,0,BRASS),(0,.013,BRASS),(.009,.012,OXIDE),(.012,.008,BRASS),(.012,0,BRASS)],
          (.297*cos(a),.297*sin(a),.046),count=6)

# Paired segmented stanchions carry the exposed grooved recording cylinder.
for side in (-1,1):
    shell([(.113,0,BRASS),(.113,.058,BRASS),(.162,.059,OXIDE),(.178,.046,BRASS),
           (.193,.048,BRASS),(.202,.041,OXIDE),(.285,.029,BRASS),(.294,.032,BRASS),
           (.308,.032,OXIDE),(.32,.029,BRASS),(.401,.044,OXIDE),(.438,.051,BRASS),
           (.47,.047,BRASS),(.512,.035,OXIDE),(.56,.031,BRASS),(.581,.047,BRASS),
           (.606,.052,OXIDE),(.608,0,BRASS)],(.207*side,0,0),count=16)
spool = [(-.269,0,BRASS),(-.269,.019,BRASS),(-.166,.019,BRASS),
         (-.166,.098,BRASS),(-.159,.108,OXIDE),(-.15,.108,BRASS),(-.144,.096,BRASS),
         (-.144,.075,BRASS)]
for i in range(24):
    x=-.143+i*.012
    spool.extend([(x,.075,OXIDE),(x+.003,.07,BRASS),(x+.008,.075,BRASS)])
spool.extend([(.144,.075,BRASS),(.144,.096,BRASS),(.15,.108,OXIDE),
              (.159,.108,BRASS),(.166,.098,BRASS),(.166,.019,BRASS),
              (.269,.019,BRASS),(.269,0,BRASS)])
shell(spool,(0,0,.39),'X',20)
for side in (-1,1):
    shell([(side*x,r,m) for x,r,m in [(.254,0,OXIDE),(.254,.094,BRASS),
          (.271,.094,BRASS),(.271,.076,OXIDE),(.269,.069,BRASS),
          (.269,.052,OXIDE),(.272,.048,OXIDE),(.273,.024,BRASS),(.28,.019,BRASS),
          (.281,0,BRASS)]],(0,0,.39),'X',count=56,teeth=14)
    for i in range(6):
        a=tau*i/6
        shell([(0,0,BRASS),(0,.008,BRASS),(.008*side,.007,BRASS),(.008*side,0,BRASS)],
              (.268*side,.06*cos(a),.39+.06*sin(a)),'X',6)

# Instrument housing, longitudinal chases and front-facing moonstone aperture.
shell([(.59,0,OXIDE),(.59,.247,BRASS),(.602,.267,BRASS),(.619,.264,OXIDE),
       (.628,.239,BRASS),(.638,.238,BRASS),(.655,.245,OXIDE),(.681,.214,BRASS),
       (.69,.209,OXIDE),(.701,.198,OXIDE),(.907,.198,BRASS),(.921,.214,OXIDE),
       (.931,.214,BRASS),(.947,.196,OXIDE),(.957,.154,BRASS),(.966,.14,BRASS),
       (.966,0,BRASS)],count=40)
for i in range(19):
    a=tau*(i+1)/20
    if cos(a)>.64:
        continue
    shell([(.686,0,BRASS),(.69,.012,BRASS),(.723,.008,BRASS),(.885,.008,BRASS),
           (.919,.012,BRASS),(.923,0,BRASS)],(.197*sin(a),-.197*cos(a),0),count=8)
shell([(.126,0,OXIDE),(.126,.141,OXIDE),(.216,.146,BRASS),(.23,.147,BRASS),
       (.243,.131,OXIDE),(.248,.127,BRASS),(.262,.136,BRASS),(.276,.136,BRASS),
       (.28,.128,OXIDE),(.281,.108,BRASS),(.287,.105,BRASS),(.291,.093,GLASS),
       (.299,.087,GLASS),(.31,.065,LIGHT),(.316,.036,LIGHT),(.316,0,LIGHT)],
      (0,0,.815),'-Y',count=40)
for i in range(24):
    a=tau*i/24
    size=.009 if i%6==0 else .005
    shell([(0,0,BRASS),(0,size,BRASS),(.006,size*.75,LIGHT if i%6==0 else BRASS),
           (.007,0,BRASS)],(.118*sin(a),-.279,.815+.118*cos(a)),'-Y',4)

# The tube turns through 76 degrees. The inner wall and rolled lip share an
# uninterrupted section from the aged acoustic throat to the scalloped rim.
bend=.135
angle=radians(76)
arc=bend*angle
def trumpet(t):
    a=min(t/bend,angle)
    extra=max(0,t-arc)
    return (Vector((0,.085-bend*(1-cos(a))-extra*sin(a),.99+bend*sin(a)+extra*cos(a))),
            Vector((0,cos(a),sin(a))))

shell([(.944,0,BRASS),(.944,.076,BRASS),(.97,.08,OXIDE),(.974,.066,BRASS),
       (.991,.063,BRASS),(.999,.047,BRASS),(.999,0,BRASS)],(0,.085,0),count=24)
horn=[(0,0,BRASS),(0,.046,BRASS)]
for i in range(1,9):
    horn.append((arc*i/8,.046+.014*(i/8)**2,OXIDE if i in (1,4) else BRASS))
horn.extend([(arc+.013,.067,BRASS),(arc+.022,.068,OXIDE),(arc+.026,.064,BRASS),
             (arc+.085,.08,BRASS),(arc+.135,.105,OXIDE),(arc+.174,.142,BRASS),
             (arc+.211,.192,BRASS),(arc+.238,.243,BRASS),(arc+.235,.257,BRASS),
             (arc+.245,.262,BRASS),(arc+.254,.251,BRASS),(arc+.247,.235,OXIDE),
             (arc+.218,.182,BRASS),(arc+.183,.133,BRASS),(arc+.141,.094,BRASS),
             (arc+.09,.069,OXIDE),(arc+.037,.054,OXIDE)])
for i in range(8,-1,-1):
    horn.append((.019+(arc-.019)*i/8,.035+.014*(i/8)**2,OXIDE))
horn.append((.019,0,OXIDE))
shell(horn,count=48,flute=.056,path=trumpet)

# Shelf pack the axial strips by height with gutters for mips.
bmesh.ops.recalc_face_normals(mesh,faces=list(mesh.faces))
assert all(e.is_manifold and e.is_contiguous for e in mesh.edges)
uv=mesh.loops.layers.uv.new("UVMap")
length=max(max(w for w,h,f in charts),sqrt(sum(w*h for w,h,f in charts)))
padding=.003*length
x=y=height=0
origins=[]
for w,h,chart in sorted(charts,key=lambda t:-t[1]):
    if x+w>length:
        x,y,height=0,y+height+padding,0
    origins.append((x,y,chart))
    x+=w+padding
    height=max(height,h)
extent=max(length,y+height)+2*padding
for x,y,chart in origins:
    for face,coords in chart:
        for loop in face.loops:
            u,v=coords[loop.vert]
            loop[uv].uv=((x+u+padding)/extent,(y+v+padding)/extent)
data=bpy.data.meshes.new("Messenger")
mesh.to_mesh(data)
mesh.free()
assert not data.validate()
for label,color,metal,rough,glow in materials:
    mat=bpy.data.materials.new(label)
    mat.diffuse_color=(*color,1)
    mat.use_nodes=True
    shader=mat.node_tree.nodes['Principled BSDF']
    shader.inputs['Base Color'].default_value=mat.diffuse_color
    shader.inputs['Metallic'].default_value=metal
    shader.inputs['Roughness'].default_value=rough
    if glow:
        shader.inputs['Emission Color'].default_value=mat.diffuse_color
        shader.inputs['Emission Strength'].default_value=glow
    data.materials.append(mat)
obj=bpy.data.objects.new("Messenger",data)
bpy.context.scene.collection.objects.link(obj)
obj.select_set(True)
bpy.context.view_layer.objects.active=obj
assert max(hypot(v.co.x,v.co.y) for v in data.vertices)<.5
bpy.ops.export_scene.fbx(filepath=str(OUT),use_selection=True,bake_anim=False,
                         axis_forward='Y',axis_up='Z',mesh_smooth_type='FACE',use_triangles=True)
