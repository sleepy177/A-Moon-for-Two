"""Blender 4.3 authoring pass. All coordinates in metres."""
import bpy as b, sys, random, json
from pathlib import Path
from math import sin,cos,pi,hypot
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).parent))
from terrain import OUT, paths, height, road, rise
b.ops.wm.read_factory_settings(use_empty=True)
random.seed(412)
R=random.uniform
choice=random.choice
groups={}
colliders=[]
palette=dict(grass='97af57',lime='b5bf61',fern='708c40',moss='546d39',earth='b89a66',road='d2b78b',ivory='ead7b1',rock='82796e',ash='ada08a',shade='5b5960',cliff='baa995',snow='eee7dc',peak='918d97',pine='164447',spruce='286052',leaf='468052',tip='799c55',gold='f2ae3e',larch='cd722e',wood='634332',cedar='975939',bronze='af6b39',brass='f6bd54',verdigris='347b76',blue='17446a',water='308da1',spray='bde5db',petal='fff5cd',violet='9d79d6',rose='e35c78',light='fff3ac',glow='74fff8')
mats={}
for key,col in palette.items():
    m=b.data.materials.new(key)
    m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF')
    rgb=[(int(col[i:i+2],16)/255)**2.2 for i in (0,2,4)]+[1]
    m.diffuse_color=rgb
    p.inputs['Base Color'].default_value=rgb
    p.inputs['Metallic'].default_value=.68 if key in ('bronze','brass') else 0
    p.inputs['Roughness'].default_value=.23 if key in ('water','brass') else .81
    if key in ('light','glow'):
        p.inputs['Emission Color'].default_value=rgb
        p.inputs['Emission Strength'].default_value=3
    mats[key]=m

def add(col,v,f):
    points,faces,colors=groups.setdefault(group,([],[],[]))
    off=len(points)
    points.extend(v)
    faces.extend(tuple(i+off for i in face) for face in f)
    colors.extend([col]*len(f))

def rings(col,rows,cap=True):
    n=len(rows[0])
    fs=[]
    for i in range(len(rows)-1):
        for j in range(n):
            a=i*n+j
            c=i*n+(j+1)%n
            fs.append((a,c,c+n,a+n))
    if cap:fs.extend([tuple(reversed(range(n))),tuple(range((len(rows)-1)*n,len(rows)*n))])
    add(col,[p for row in rows for p in row],fs)

def column(x,y,z,r,top,h,col,n=12):
    rings(col,[[(x+a*cos(2*pi*i/n),y+a*sin(2*pi*i/n),k) for i in range(n)] for k,a in [(z,r),(z+h,top)]])

def beam(a,c,r,col,n=6):
    d=(Vector(c)-Vector(a)).normalized()
    u=d.orthogonal().normalized()*r
    v=d.cross(u)
    rings(col,[[Vector(p)+u*cos(2*pi*i/n)+v*sin(2*pi*i/n) for i in range(n)] for p in (a,c)])

def box(x,y,z,w,d,h,col,t=0):
    rings(col,[[(x+i*w*cos(t)-j*d*sin(t),y+j*d*cos(t)+i*w*sin(t),z+k*h) for i,j in [(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)]] for k in (0,1)])

def crag(x,y,z,w,d,h,col,high=False):
    n=9 if high else 6
    tilt=R(-.45,.45)*w
    rays=[(cos(2*pi*i/n)*R(.72,1.23),sin(2*pi*i/n)*R(.8,1.2)) for i in range(n)]
    rows=[]
    levels=[(0,1.35),(.34,.86),(.58,.56),(.64,.47),(.86,.38),(.97,.3),(1,.18)] if high else [(0,.88),(.54,1),(.94,.63)]
    for t,s in levels:
        rows.append([(x+tilt*t+u*w*s*R(.87,1.13),y+v*d*s,z+h*(t+R(-.04,.04))) for u,v in rays])
    rings(col,rows)

def hoop(x,y,z,r,t,col,tube=.055):
    pts=[(x+r*cos(a)*cos(t),y+r*cos(a)*sin(t),z+r*sin(a)) for a in [i*pi/24 for i in range(49)]]
    for p,q in zip(pts,pts[1:]):beam(p,q,tube,col)

def orb(x,y,z,r,col):
    rings(col,[[(x+r*cos(i*pi/10)*sin(j*pi/12),y+r*sin(i*pi/10)*sin(j*pi/12),z-r*cos(j*pi/12)) for i in range(20)] for j in range(1,12)])

group='Meadow'
data=json.loads((OUT/'game/terrain.json').read_text())
v,f,c=groups.setdefault(group,([],[],[]))
for j,row in enumerate(data['z']):
    y=j-48
    for i,z in enumerate(row):
        x=i-64
        a=len(v)
        v.append((x,y,z))
        if i and j:
            dist=road(x-.5,y-.5)
            col='earth' if dist<1.35 else 'ash' if abs(x-.5)<5 or 80<y<91 else 'grass' if sin(x*.32)+sin(y*.26)>.2 else 'fern'
            f.extend([(a-130,a-129,a),(a-130,a,a-1)])
            c.extend([col,col])

group='Paving'
for route in paths:
    for (x,y),(u,v) in zip(route,route[1:]):
        length=hypot(u-x,v-y)
        for i in range(int(length/.73)):
            t=(i+.5)*.73/length
            a=x+t*(u-x)
            d=y+t*(v-y)
            if abs(a)<6 or 78<d<92:continue
            box(a,d,height(a,d)-.052,R(.62,1.18),R(.42,.65),.085,choice(['road','ash','road']),R(-.4,.4))

group='PaleSpines'
for rank in range(3):
    for i in range(55):
        a=R(-2,2)
        radius=152+rank*63
        x=radius*sin(a)
        y=radius*cos(a)+32
        h=(45+rank*23+27*sin(a*7)+R(-14,26))
        crag(x,y,-13,R(14,38),R(17,31),h,choice(['peak','cliff','ash']),True)
        for k in range(3):
            crag(x+R(-12,12),y-13,-8,R(4,12),11,h*R(.69,1.06),choice(['peak','cliff','ash']),True)
for i in range(85):
    y=R(-44,110)
    x=choice([-1,1])*R(53,67)
    crag(x,y,-5,R(5,12),R(4,13),R(12,36),'rock',True)
group='Stone'
for i in range(670):
    x,y=R(-47,47),R(-36,77)
    r=R(.25,2.1)
    if road(x,y)<r+2.1 or abs(x)<5:continue
    crag(x,y,height(x,y)-r*.38,r,r*.8,r*R(.65,1.55),choice(['ash','shade','rock']))
    if r>.54:colliders.append((x,y,r))
group='Forest'
for i in range(810):
    x,y=R(-51,51),R(-39,109)
    if road(x,y)<4.7 or abs(x)<6 or 77<y<94 or (abs(x-11)<9 and 43<y<61):continue
    if sin(x*.36+y*.08)+cos(y*.29)<-.42:continue
    z=height(x,y)
    h=R(2.1,9.5)
    golden=R(0,1)<.12
    column(x,y,z-.4,.032*h,.009*h,h,'wood',6)
    for j in range(6):
        w=h*(.216-.024*j)*R(.84,1.1)
        k=z+h*(.14+.122*j)
        col=choice(['gold','larch']) if golden else (['pine','pine','spruce','spruce','leaf','tip'][j])
        rings(col,[[(x+cos(a)*w*s,y+sin(a)*w*s,k+h*t+R(-.045,.045)*h*s) for a in (n*pi/5+j for n in range(10))] for t,s in [(0,.5),(.037,1),(.21,.37),(.33,.015)]])
    colliders.append((x,y,.032*h))

group='Wildflowers'
for i in range(3500):
    x,y=R(-30,41),R(-35,75)
    if abs(x)<5.6 or road(x,y)<1.55:continue
    flower=choice(['petal','violet','gold','rose','petal'])
    for j in range(5):
        a,d=x+R(-.72,.72),y+R(-.72,.72)
        z=height(a,d)-.07
        h=R(.21,.56)
        for k in range(3):
            t=R(0,6.28)
            add(choice(['lime','moss','tip']),[(a-.05,d,z),(a+.05,d+.04,z),(a+.19*cos(t),d+.19*sin(t),z+h*.93)],[(0,1,2)])
        if j<2:
            column(a,d,z,.014,.009,h,'moss',3)
            column(a,d,z+h-.035,.025,.091,.052,flower,6)

group='Rill'
for y in range(-48,79):
    z=rise(y)-5.4+min(0,y+3)*.11
    box(0,y,z-1,8,1.1,1,'water')
    for j in range(3):box(R(-3,3),y+R(-.45,.45),z+.02,R(.2,1.4),.06,.014,'spray')
for i in range(37):
    x=R(-3,3)
    beam((x,30,-1.77),(x,28,-6),R(.06,.23),choice(['water','spray']))
    beam((x,79,4.5),(x,81,-10),.14,'spray')
group='Bridge'
for side in (-1,1):
    for i in range(6):
        box(side*(2.45+.7*i),0,-.53,.687,3.8,.61,'ash')
    for y in (-1.76,1.76):
        for i in range(4):
            x=side*(2.5+i*1.1)
            box(x,y,0,.36,.33,.82,'rock')
            box(x,y,.82,.44,.42,.13,'ivory')
        beam((side*2.5,y,.61),(side*5.8,y,.61),.086,'bronze')
group='Repair'
for i in range(6):box(-1.75+i*.7,0,-.38,.69,3.8,.455,'ivory')
group='Moon'
orb(0,0,1.55,.59,'light')
hoop(0,0,1.55,.9,.4,'brass',.028)
group='Skyway'
for i in range(19):box(30,78.5+.75*i,9.48,4,.73,.28,'glow')
group='Beacon'
for x,y in [(-16,-17),(12,-14),(15,38),(21,61),(30,94),(40,32),(7,25)]:
    z=height(x,y)
    column(x,y,z-.14,.7,.65,.29,'bronze')
    column(x,y,z+.15,.54,.54,.04,'glow')
for x,y in [(-20,-23),(18,-19),(19,15),(20,37),(24,59),(33,74)]:
    z=height(x,y)
    column(x,y,z-.24,.115,.072,4.8,'wood')
    beam((x-.3,y,z+4.34),(x+1.65,y,z+4.34),.05,'brass')
    for i in range(12):
        u=x+.18+i*.11
        box(u,y+.1*sin(i*.39),z+2+.12*abs(i-6),.115,.055,2.32-.12*abs(i-6),'blue')
    hoop(x+.78,y-.1,z+3.47,.344,0,'brass',.035)
    orb(x+.78,y-.11,z+3.47,.122,'light')
    colliders.append((x,y,.12))
group='MoonGate'
for x,y,z in [(16,13,rise(13)),(30,76,rise(76))]:
    for side in (-1,1):
        for i in range(8):box(x+side*2.54,y,z-.42+i*.56,1.03,1.45,.54,choice(['cliff','ash','ivory']))
        box(x+side*2.54,y,z+4.03,1.27,1.77,.32,'bronze')
        colliders.append((x+side*2.54,y,.8))
    for i in range(15):
        a=(i+.5)*pi/15
        box(x+2.55*cos(a),y,z+4.32+2.55*sin(a),1.03,1.36,.53,'ivory')
        # Rotate the masonry block around the arch centre line.
        for j in range(-8,0):
            px,py,pz=groups[group][0][j]
            dx=px-x-2.55*cos(a)
            dz=pz-z-4.32-2.55*sin(a)-.265
            groups[group][0][j]=(x+(2.55+dx)*cos(a)-dz*sin(a),py,z+4.32+(2.55+dx)*sin(a)+dz*cos(a))
    orb(x,y-.8,z+6.95,.3,'light')
group='DewTower'
for x,y,r,h in [(10,38,2.6,11),(18,51,4.2,8.3)]:
    z=height(x,y)
    colliders.append((x,y,r+1))
    column(x,y,z-2,r,r,h+2,'ivory',32)
    for k in [0,.38,.85,1]:
        column(x,y,z+h*k,r+.18,r+.22,.3,'bronze')
    for j in range(16):
        a=j*pi/8
        box(x+r*cos(a),y+r*sin(a),z+h*.55,.13,.48,2.1,'blue',a)
        column(x+(r+.24)*cos(a),y+(r+.24)*sin(a),z-.8,.16,.14,h+1,'ash',7)
    for i in range(8):
        column(x,y,z+h+.32+r*sin(i*pi/16),r*1.12*cos(i*pi/16),r*1.12*cos((i+1)*pi/16),r*(sin((i+1)*pi/16)-sin(i*pi/16)),'verdigris',32)
    column(x,y,z+h+r,.23,.08,1.45,'brass')
    hoop(x,y,z+h+r+1.8,.87,.28,'brass')
group='Orrery'
for x,y in [(11,51),(31,96)]:
    z=height(x,y)
    column(x,y,z-.2,1,.8,.8,'ash')
    column(x,y,z+.6,.9,.9,.16,'brass')
    beam((x,y,z+.7),(x,y,z+2),.105,'bronze')
    for j in range(3):hoop(x,y,z+2,1.14+.2*j,j*.89,'brass')
    orb(x,y,z+2,.44,'light')
group='Sail'
for x in [27,33]:
    column(x,97,9.1,.17,.09,6.7,'wood')
    add('ivory',[(x,97,15.8),(x,97,11),(x+2,96.5,11.5)],[(0,1,2)])
(OUT/'game/collision.json').write_text(json.dumps(colliders))
scene=b.context.scene
scene.unit_settings.system='METRIC'
summary={}
for label,(points,faces,colors) in groups.items():
    mesh=b.data.meshes.new(label)
    mesh.from_pydata(points,[],faces)
    mesh.update()
    ob=b.data.objects.new(label,mesh)
    scene.collection.objects.link(ob)
    names=sorted(set(colors))
    for n in names:mesh.materials.append(mats[n])
    mesh.polygons.foreach_set('material_index',[names.index(n) for n in colors])
    if label=='Meadow':mesh.polygons.foreach_set('use_smooth',[True]*len(faces))
    summary[label]=[len(points),len(faces),sum(len(f)-2 for f in faces)]
    ob.select_set(True)
    b.context.view_layer.objects.active=ob
    b.ops.export_scene.fbx(filepath=str(OUT/f'ue/{label}.fbx'),use_selection=True,bake_anim=False,axis_forward='-Y',axis_up='Z')
    ob.select_set(False)
(OUT/'proof/geometry.json').write_text(json.dumps(summary,indent=2))
b.ops.export_scene.gltf(filepath=str(OUT/'game/garden.glb'),export_format='GLB')
for n in ['Repair','Skyway']:
    b.data.objects[n].hide_render=True
    b.data.objects[n].hide_set(True)
def aim(o,p):
    o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
b.ops.object.light_add(type='SUN',location=(-34,-14,32))
sun=b.context.object
sun.data.energy=3.4
sun.data.angle=.12
sun.data.color=(1,.8,.56)
aim(sun,(0,0,0))
scene.world=b.data.worlds.new('Morning')
scene.world.color=(.42,.6,.88)
scene.render.engine='CYCLES'
scene.cycles.samples=4
scene.cycles.use_denoising=True
scene.cycles.max_bounces=2
scene.render.resolution_percentage=100
scene.render.resolution_x=1152
scene.render.resolution_y=648
for label,pos,target in [('Pass',(-14,-10,3), (8,6,4)),('Dome',(20,23,6),(14,47,12)),('Gate',(12,7,2.3),(17,16,4.3)),('Aerial',(65,-66,78),(4,27,1))]:
    b.ops.object.camera_add(location=pos)
    cam=b.context.object
    cam.name=label
    cam.data.lens=29
    cam.data.clip_end=650
    aim(cam,target)
scene.camera=b.data.objects['Pass']
b.ops.wm.save_as_mainfile(filepath=str(OUT/'DawnGarden.blend'),compress=True)
for label in ('Pass','Dome','Gate','Aerial'):
    scene.camera=b.data.objects[label]
    scene.render.filepath=str(OUT/f'proof/{label}.png')
    b.ops.render.render(write_still=True)
