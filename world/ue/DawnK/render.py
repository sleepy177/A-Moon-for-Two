"""Blender 4.3 Cycles source review. Run from MoonGarden root."""
import sys, bpy as b, numpy as np, math, json
from pathlib import Path
from mathutils import Matrix,Vector
root=Path.cwd()
sys.path.insert(0,str(root))
import asset_sail_fl14_native as sail
import creek_source, dawn_j, dawn_palette, asset_dewtower_fl12_native as tower, asset_moongate_fl16_native as gate
version,shots,size,out=sys.argv[-4:]
K=version=='K'
if K:import dawn_k as dawn, garden_k as tone
else:dawn=dawn_j;tone=dawn_palette
b.ops.wm.read_factory_settings(use_empty=True)
sc=b.context.scene
sc.render.engine='CYCLES'
sc.cycles.samples=4 if int(size)>600 else 2
sc.cycles.denoising_prefilter="FAST"
sc.cycles.denoising_quality="FAST"
sc.cycles.use_denoising=True
sc.cycles.max_bounces=3
sc.cycles.diffuse_bounces=1
sc.render.resolution_x=int(size)
sc.render.resolution_y=int(size)*9//16
sc.render.resolution_percentage=100
art=root/'ArtSource'
def load(p):
    b.ops.object.select_all(action='DESELECT')
    if p.suffix=='.glb':b.ops.import_scene.gltf(filepath=str(p))
    else:b.ops.import_scene.fbx(filepath=str(p))
    return [a for a in b.context.selected_objects if a.type=='MESH']
def node(tree,k,**kw):
    n=tree.nodes.new('ShaderNode'+k)
    for key,val in kw.items():setattr(n,key,val)
    return n
def mat(name,rgb=(.5,.5,.5),rough=.78,metal=0):
    m=b.data.materials.new(name);m.use_nodes=True
    t=m.node_tree;p=t.nodes['Principled BSDF']
    for k,v in [('Base Color',(*rgb,1)),('Roughness',rough),('Metallic',metal)]:p.inputs[k].default_value=v
    return m,t,p
def tex(t,path):
    return node(t,'TexImage',image=b.data.images.load(str(path),check_existing=True))
def tint(t,src,rgb,factor=1,mode='MULTIPLY'):
    mix=node(t,'MixRGB',blend_type=mode);mix.inputs[0].default_value=factor
    t.links.new(src,mix.inputs[1]);mix.inputs[2].default_value=(*rgb,1)
    return mix.outputs[0]
def haze(t,p,src):
    depth=node(t,'CameraData').outputs['View Distance']
    fac=node(t,'MapRange');fac.inputs[1].default_value=12;fac.inputs[2].default_value=485
    fac.inputs[4].default_value=tone.MIST['fog_max_opacity']*.55
    t.links.new(depth,fac.inputs[0])
    mix=node(t,'MixRGB');mix.inputs[2].default_value=(*tone.MIST['fog_inscattering_luminance'][:3],1)
    t.links.new(fac.outputs[0],mix.inputs[0]);t.links.new(src,mix.inputs[1]);t.links.new(mix.outputs[0],p.inputs[0])
def colors(a):
    m,t,p=mat(a.name)
    col=node(t,'VertexColor',layer_name=a.data.color_attributes[0].name)
    if a.name.startswith('CloudBank'):t.links.new(col.outputs[0],p.inputs[0])
    else:haze(t,p,col.outputs[0])
    a.data.materials.clear();a.data.materials.append(m)
for typ in ['Inside','Wide']+(['CloudBank'] if K else []):
    a,=load(art/('Dawn'+version)/(typ+'.fbx'));colors(a)
for folder in ['DewTowerFL12','MoonGateFL16','BridgeArch','SailFL14','RillFL13']:
    for f in (art/folder).glob('*.fbx'):
        if K and (art/'DawnK'/f.name).exists():f=art/'DawnK'/f.name
        for a in load(f):
            if a.name in ('SailDeck','SailGangway'):a.hide_render=True
            for i,old in enumerate(a.data.materials):
                key=old.name.split('.')[0]
                recipe={**tower.PBR,**gate.PBR,'BridgeArch_Trim':tower.PBR['TowerCC0Arch']}.get(key)
                if recipe:
                    group,rgb,alpha=recipe[:3]
                    m,t,p=mat(key)
                    img=tex(t,next(art.glob('*/modular_fort_01_'+group+'_diff*')))
                    t.links.new(tint(t,img.outputs[0],rgb,alpha,'MIX'),p.inputs[0])
                elif key in sail.MATERIALS:
                    group,_,_=sail.MATERIALS[key]
                    m,t,p=mat(key)
                    img=tex(t,art/'SailFL14'/(group+'_Diffuse.jpg'))
                    t.links.new(img.outputs[0],p.inputs[0])
                elif key in tower.CONSTANT:m,t,p=mat(key,*tower.CONSTANT[key])
                elif key.startswith('Rill'):
                    foam='Foam' in key
                    m,t,p=mat(key,(.72,.86,.87) if foam else dawn_palette.SHALLOW,.18)
                    if not foam:
                        p.inputs['IOR'].default_value=1.333
                        p.inputs['Transmission Weight'].default_value=.46 if K else .38
                        if K:
                            bump=node(t,'Bump');bump.inputs['Strength'].default_value=.23;bump.inputs['Distance'].default_value=.022
                            focus=tex(t,art/'DawnK/Focus.png')
                            coord=node(t,'VectorMath',operation='SCALE');coord.inputs['Scale'].default_value=.25
                            t.links.new(node(t,'NewGeometry').outputs['Position'],coord.inputs[0])
                            t.links.new(coord.outputs[0],focus.inputs[0]);t.links.new(focus.outputs[0],bump.inputs['Height'])
                            t.links.new(bump.outputs[0],p.inputs['Normal'])
                        pos=node(t,'NewGeometry').outputs['Position']
                        v=node(t,'VectorMath',operation='MULTIPLY_ADD')
                        v.inputs[1].default_value=(1/16,1/128,0);v.inputs[2].default_value=(.5,46/128,0)
                        t.links.new(pos,v.inputs[0]);hydro=tex(t,art/('DawnK' if K else 'DawnI')/'Hydro.png')
                        hydro.image.colorspace_settings.name='Non-Color'
                        t.links.new(v.outputs[0],hydro.inputs[0])
                        sep=node(t,'SeparateColor');t.links.new(hydro.outputs[0],sep.inputs[0])
                        col=node(t,'ValToRGB');col.color_ramp.elements[0].color=(*dawn_palette.SHALLOW,1)
                        col.color_ramp.elements[1].position=.35;col.color_ramp.elements[1].color=(*dawn_palette.DEEP,1)
                        t.links.new(sep.outputs[2],col.inputs[0]);t.links.new(col.outputs[0],p.inputs[0])

                else:continue
                a.data.materials[i]=m
arch=next(a for a in sc.objects if a.name.startswith('FL13_CC0StoneArch'))
twin=arch.copy();twin.rotation_euler.z+=math.pi;sc.collection.objects.link(twin)
import deck_import,relay_import
directory,hi,_=deck_import.source(root)
for part in hi:
    for a in load(directory/(part['name']+'.fbx')):
        if a.name.startswith('UCX_'):
            a.hide_render=True
            continue
        a.location+=Vector(part['origin'])
        for idx,slot in enumerate(a.data.materials):
            if slot.name.startswith('MAT_Stone_Dolomite'):a.data.materials[idx]=arch.data.materials[0]
directory,hi,_=relay_import.source(root)
for part in hi['parts']:
    for a in load(directory/part['file']):
        a.hide_render=a.name.startswith('UCX_')
        a.location+=Vector((21,61,7.885))+Vector(part['location_m'])
for name in ['Beacon','Orrery','OpticalRing','StarPlate','Skyway']:
    for a in load(root/'SourceArt/Garden'/(name+'.fbx')):
        if name in ('OpticalRing','StarPlate'):a.location+=Vector((11,49.37,8.35))
for part in ['MoonstoneCore','MoonstoneRing']:
    for a in load(art/'Moonstone'/(part+'.fbx')):a.location.z+=1.55
protos={}
def prototype(a,k):
    protos[k]=a;a.hide_render=True
for a in load(art/'V4/FirstLight_StaticMeshes.glb'):prototype(a,a.name)
for f in (art/'V5/UE_Transfer').glob('*glb'):
    if 'LOD1' in f.name or (K and 'Dolomites' in f.name):continue
    a,=load(f);colors(a)
    if 'Grass' in f.name:prototype(a,f.stem)
catalog,groups=dawn.preflight()
for k,lods in catalog.items():
    vine=k.startswith('Prop')
    for i,l in enumerate(lods):
        a,=load(art/'DawnGround/Transfer'/l['file'])
        m,t,p=mat(k)
        image=tex(t,art/'DawnGround'/('Transfer/T_QuaterniusVine.png' if vine else 'Inputs/Grass_MoonDawn.png'))
        if vine:t.links.new(image.outputs[1],p.inputs['Alpha'])
        leaf=tint(t,image.outputs[0],(1.05,1.07,1.02) if K else (.935,)*3)
        if K and not vine:leaf=tint(t,leaf,(.014,.029,.019),1,'ADD')
        t.links.new(leaf,p.inputs[0])
        a.data.materials.clear();a.data.materials.append(m)
        prototype(a,(k,i))
creek=creek_source.Plantation(root)
if K:
    for x,y,before,after in tone.ROOTS:
        matrix,=[row['blender_world_m'] for row in creek.four[0]['SM_FL_08_CC0_PineTree_4']
                 if np.linalg.norm(np.asarray(row['blender_world_m'])[:3,3]-[x,y,before])<.001]
        matrix[2][3]=after
for k,rows in creek.four[0].items():
    if k.startswith('SM_FL_12'):continue
    groups.setdefault(k,[]).extend(r['blender_world_m']for r in rows)
for k,rows in creek.five[1].items():
    if 'Grass' in k:groups[k]=[m for i,m in rows]
# Sky radiance gradient and optical path haze, evaluated within the scene.
sc.world=b.data.worlds.new('First Light');sc.world.use_nodes=True
t=sc.world.node_tree
sep=node(t,'SeparateXYZ');t.links.new(node(t,'NewGeometry').outputs['Incoming'],sep.inputs[0])
ramp=node(t,'ValToRGB');e=ramp.color_ramp.elements
e[0].color=(1.22,.78,.49,1);e[1].color=(.26,.49,.88,1)
e.new(.31).color=(.66,.63,.89,1);e.new(.73).color=(.39,.63,.94,1)
neg=node(t,'Math',operation='MULTIPLY');neg.inputs[1].default_value=-1.15
t.links.new(sep.outputs[2],neg.inputs[0]);t.links.new(neg.outputs[0],ramp.inputs[0])
t.links.new(ramp.outputs[0],t.nodes['Background'].inputs[0])
t.nodes['Background'].inputs[1].default_value=tone.FILL['intensity']*.68
b.ops.object.light_add(type='SUN');sun=b.context.object
yaw,pitch=map(math.radians,tone.KEY)
sun.rotation_euler=Vector((math.cos(yaw)*math.cos(pitch),-math.sin(yaw)*math.cos(pitch),math.sin(pitch))).to_track_quat('-Z','Y').to_euler()
sun.data.energy=tone.SUN['intensity'];sun.data.color=tone.LIGHT_COLOR[:3];sun.data.angle=math.radians(tone.SUN['light_source_angle'])
b.ops.object.camera_add();cam=sc.camera=b.context.object;cam.data.clip_end=6000
cams=json.load(open(Path(__file__).with_name('views.json')))
if K:
    stone,t,bs=mat('SchistK',(.39,.36,.30))
    texnode=tex(t,art/'CreekV4/T_MeadowMoss_BCR.png')
    vec=node(t,'VectorMath',operation='MULTIPLY');vec.inputs[1].default_value=(.9,-.9,0)
    t.links.new(node(t,'NewGeometry').outputs['Position'],vec.inputs[0]);t.links.new(vec.outputs[0],texnode.inputs[0])
    t.links.new(tint(t,texnode.outputs[0],(.39,.36,.30),.81,'MIX'),bs.inputs[0])
    for k in groups:
        if 'modelShape' in k:
            obj=protos[k].copy();obj.data=protos[k].data.copy()
            obj.data.materials[0]=stone
            sc.collection.objects.link(obj);protos[k+'K']=obj
def scatter(col,key,poses):
    if not len(poses):return
    name=str(key)
    data=b.data.meshes.new(name)
    data.from_pydata(poses[:,:3,3].tolist(),[],[])
    obj=b.data.objects.new(name,data)
    col.objects.link(obj)
    tree=b.data.node_groups.new(name,'GeometryNodeTree')
    obj.modifiers.new('HISM','NODES').node_group=tree
    for socket in ['INPUT','OUTPUT']:tree.interface.new_socket(name='Geometry',in_out=socket,socket_type='NodeSocketGeometry')
    src=tree.nodes.new('NodeGroupInput');dst=tree.nodes.new('NodeGroupOutput')
    pts=tree.nodes.new('GeometryNodeInstanceOnPoints')
    info=tree.nodes.new('GeometryNodeObjectInfo')
    info.inputs['Object'].default_value=protos[key]
    tree.links.new(src.outputs[0],pts.inputs['Points'])
    tree.links.new(info.outputs['Geometry'],pts.inputs['Instance'])
    for k,values in [('Rotation',[Matrix(m).to_euler()[:] for m in poses]),('Scale',np.linalg.norm(poses[:,:3,:3],axis=1))]:
        attr=data.attributes.new(k,'FLOAT_VECTOR','POINT')
        attr.data.foreach_set('vector',np.array(values,dtype='f').ravel())
        read=tree.nodes.new('GeometryNodeInputNamedAttribute');read.data_type='FLOAT_VECTOR'
        read.inputs['Name'].default_value=k
        tree.links.new(read.outputs['Attribute'],pts.inputs[k])
    tree.links.new(pts.outputs[0],dst.inputs[0])

for shot in shots:
    eye,target,lens=cams[shot]
    cam.location=eye;cam.rotation_euler=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens
    col=b.data.collections.new('Plants');sc.collection.children.link(col)
    for k,rows in groups.items():
        data=np.asarray(rows);dist=np.linalg.norm(data[:,:3,3]-eye,axis=1)
        grass=k.startswith(('Grass','FL5'))
        limit=19.7 if k.startswith('Grass') else 33 if grass else 50 if 'Flowers' in k else 6000
        direction=np.array(target)-eye
        front=(data[:,:3,3]-eye)@(direction/np.linalg.norm(direction))
        visible=(dist<limit)
        if grass or 'Flowers' in k:visible&=front+2>dist*.61
        if k in catalog:
            lod=(dist>6).astype(int)+(dist>12)
            for i in range(len(catalog[k])):
                scatter(col,(k,i),data[visible & (lod==i)] if len(catalog[k])>1 else data[visible])
        elif K and 'modelShape' in k:
            mask=np.arange(len(rows))<len(rows)-len(creek.four[0][k])
            scatter(col,k+'K',data[visible & mask])
            scatter(col,k,data[visible & ~mask])
        else:scatter(col,k,data[visible])
    sc.render.filepath=str(Path(out)/('Dawn'+version+'_'+shot+'.png'))
    b.ops.render.render(write_still=True)
    if shot!=shots[-1]:b.data.batch_remove(ids=list(col.objects)+[col])
