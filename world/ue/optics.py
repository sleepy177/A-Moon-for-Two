"""Separate moving brass index and fixed stellar reticle, metres, south-facing."""
import bpy as b
from math import sin,cos,tau,pi
from pathlib import Path

b.ops.wm.read_factory_settings(use_empty=True)
palette=[]
for name,color,metal in [('Patina',(.018,.064,.076),.42),('BrushedBrass',(.56,.29,.07),.87),
                         ('MoonInlay',(.98,.76,.29),.2),('Enamel',(.02,.22,.29),.2)]:
    m=b.data.materials.new(name)
    m.use_nodes=True
    shader=m.node_tree.nodes['Principled BSDF']
    shader.inputs['Base Color'].default_value=(*color,1)
    shader.inputs['Metallic'].default_value=metal
    shader.inputs['Roughness'].default_value=.36
    if name=='MoonInlay':
        shader.inputs['Emission Color'].default_value=(*color,1)
        shader.inputs['Emission Strength'].default_value=1.5
    palette.append(m)

verts,faces,slots=[],[],[]
def face(indices,slot):
    faces.append(indices)
    slots.append(slot)

def lathe(profile,slot,n=96):
    start=len(verts)
    for r,y in profile:
        verts.extend((r*cos(tau*i/n),y,r*sin(tau*i/n)) for i in range(n))
    for j in range(len(profile)):
        a=start+j*n
        d=start+((j+1)%len(profile))*n
        for i in range(n):
            k=(i+1)%n
            face((a+i,a+k,d+k,d+i),slot)

def jewel(x,z,y,r,slot,tips=4):
    base=len(verts)
    verts.append((x,y-r*.32,z))
    for j in range(2*tips):
        a=pi*j/tips
        length=r*(.34 if j%2 else 1)
        verts.append((x+cos(a)*length,y,z+sin(a)*length))
    verts.append((x,y+r*.32,z))
    for j in range(2*tips):
        i,k=base+j+1,base+1+(j+1)%(2*tips)
        face((base,i,k),slot)
        face((base+2*tips+1,k,i),slot)

def export(label):
    mesh=b.data.meshes.new(label)
    mesh.from_pydata(verts,[],faces)
    assert not mesh.validate()
    for mat in palette:mesh.materials.append(mat)
    for poly,slot in zip(mesh.polygons,slots):poly.material_index=slot
    obj=b.data.objects.new(label,mesh)
    b.context.scene.collection.objects.link(obj)
    obj.select_set(True)
    b.context.view_layer.objects.active=obj
    b.ops.export_scene.fbx(filepath=str(Path(__file__).parent/'SourceArt/Garden'/(label+'.fbx')),
                           use_selection=True,bake_anim=False,mesh_smooth_type='FACE')
    obj.select_set(False)
    verts.clear();faces.clear();slots.clear()

lathe([(.005,0),(.29,0),(.32,.025),(.32,.13),(.21,.18),(.21,.44),(.005,.44)],0)
lathe([(.263,-.015),(.287,-.015),(.30,-.006),(.30,.016),(.263,.016)],1)
for x,z in [(-.117,-.049),(.006,.098),(.118,.016)]:
    jewel(x,z,-.009,.032,2)
for i in range(5):
    a=tau*i/5
    jewel(.49*sin(a),.49*cos(a),.014,.035,2 if i==0 else 1)
lathe([(.446,.016),(.52,.016),(.53,.025),(.53,.067),(.446,.067)],0)
export('StarPlate')
lathe([(.321,-.021),(.333,-.036),(.423,-.036),(.443,-.016),(.443,.072),(.321,.072)],1)
lathe([(.352,-.039),(.411,-.039),(.411,-.033),(.352,-.033)],3)
for i in range(60):
    a=tau*i/60
    jewel(.381*sin(a),.381*cos(a),-.04,.016 if i%3==0 else .008,1)
jewel(0,.381,-.066,.062,2)
export('OpticalRing')
