"""Run once from a clean MoonGarden editor via Execute Python Script."""
import unreal as u
import runpy
from pathlib import Path

# Crescent pivots about one metre above the existing flower garden beacons (cm).
RELAY_BASE = (2100,-6100,788.5)
MOTE_POSITIONS = {'StarWest': (700, -2500, 404), 'StarEast': (4000, -3200, 498)}

root = Path(__file__).resolve().parent
if Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve() != root:
    raise RuntimeError('Only run in the standalone MoonGarden project')
runpy.run_path(str(root/'verify_inputs.py'))['verify'](root)
if not all(u.load_class(None,'/Script/MoonGarden.'+name)
           for name in ('GardenTraveler','GardenStar','GardenRelay')):
    raise RuntimeError('Build the MoonGardenEditor target before assembly')
dest = '/Game/MoonPort'
level = dest + '/Maps/L_FirstLight_GroveV5'
assets = u.EditorAssetLibrary
if assets.does_directory_exist(dest):
    raise RuntimeError('Refusing to replace an existing rebuild folder')
files = sorted((root/'ImportArt/Garden').glob('*.fbx'))
if len(files) != 20:
    raise RuntimeError('Expected 20 FBX groups under ImportArt/Garden')
editor = u.get_editor_subsystem(u.LevelEditorSubsystem)
actors = u.get_editor_subsystem(u.EditorActorSubsystem)
if not editor.new_level(level):
    raise RuntimeError('Could not create level')
tools = u.AssetToolsHelpers.get_asset_tools()
origin = u.Vector(0,0,0)

def import_one(path, folder, options=None):
    task=u.AssetImportTask()
    task.filename=str(path)
    task.destination_path=folder
    task.automated=True
    task.save=True
    if options:
        task.options=options
    tools.import_asset_tasks([task])
    return task.get_objects()

def find_one(objects,kind):
    matches=[o for o in objects if isinstance(o,kind)]
    if len(matches)!=1:
        raise RuntimeError(f'Expected one {kind}, imported {objects}')
    return matches[0]

def water_material():
    folder=dest+'/Water'
    texture=find_one(import_one(root/'SourceArt/Water/T_Current.png',folder),u.Texture2D)
    mat=tools.create_asset('M_GardenCurrent',folder,u.Material,u.MaterialFactoryNew())
    edit=u.MaterialEditingLibrary
    def node(cls,x,y):
        return edit.create_material_expression(mat,cls,x,y)
    def link(a,b,pin='',output=''):
        if not edit.connect_material_expressions(a,output,b,pin):
            raise RuntimeError(f'Cannot connect {a} to {b}.{pin}')
    pos=node(u.MaterialExpressionWorldPosition,-1500,0)
    xy=node(u.MaterialExpressionComponentMask,-1300,0)
    for channel in 'rgba':
        xy.set_editor_property(channel,channel in 'rg')
    link(pos,xy)
    scale=node(u.MaterialExpressionMultiply,-1100,0)
    scale.set_editor_property('const_b',.0025)
    link(xy,scale,'A')
    pan=node(u.MaterialExpressionPanner,-900,0)
    pan.set_editor_property('speed_x',.018)
    pan.set_editor_property('speed_y',-.21)
    link(scale,pan,'Coordinate')
    sample=node(u.MaterialExpressionTextureSample,-690,0)
    sample.set_editor_property('texture',texture)
    link(pan,sample,'UVs')
    tint=node(u.MaterialExpressionLinearInterpolate,-240,0)
    for i,(pin,color) in enumerate([('A',(.012,.112,.15)),('B',(.18,.57,.58))]):
        rgb=node(u.MaterialExpressionConstant3Vector,-660,-420+i*180)
        rgb.set_editor_property('constant',u.LinearColor(*color,1))
        link(rgb,tint,pin)
    link(sample,tint,'Alpha','R')
    gloss=node(u.MaterialExpressionConstant,-200,200)
    gloss.set_editor_property('r',.18)
    for expr,prop in [(tint,u.MaterialProperty.MP_BASE_COLOR),(gloss,u.MaterialProperty.MP_ROUGHNESS)]:
        if not edit.connect_material_property(expr,'',prop):
            raise RuntimeError('Could not connect water material')
    edit.recompile_material(mat)
    assets.save_loaded_asset(mat,False)
    return mat

def mote_materials():
    # Author the same finishes as the mesh. FBX material import drops emissive intensity.
    specs = {
        'MoteCore': ((.98, .76, .29), .16, .12, 1.7),
        'MoteFacet': ((.49, .79, .85), .12, .19, .55),
        'MoteBronze': ((.33, .195, .055), .92, .39, 0),
        'MotePatina': ((.018, .064, .076), .50, .53, 0),
    }
    edit=u.MaterialEditingLibrary
    prop=u.MaterialProperty
    materials={}
    for name,(rgb,metal,rough,glow) in specs.items():
        material=tools.create_asset('M_'+name,dest+'/Garden',u.Material,u.MaterialFactoryNew())
        values=[(prop.MP_BASE_COLOR,rgb),(prop.MP_METALLIC,metal),(prop.MP_ROUGHNESS,rough)]
        if glow:
            values.append((prop.MP_EMISSIVE_COLOR,tuple(channel*glow for channel in rgb)))
        for i,(channel,value) in enumerate(values):
            if isinstance(value,tuple):
                if channel==prop.MP_EMISSIVE_COLOR:
                    node=edit.create_material_expression(material,u.MaterialExpressionVectorParameter,-340,i*160)
                    node.set_editor_property('parameter_name','Glow')
                    node.set_editor_property('default_value',u.LinearColor(*value,1))
                else:
                    node=edit.create_material_expression(material,u.MaterialExpressionConstant3Vector,-340,i*160)
                    node.set_editor_property('constant',u.LinearColor(*value,1))
            else:
                node=edit.create_material_expression(material,u.MaterialExpressionConstant,-340,i*160)
                node.set_editor_property('r',value)
            if not edit.connect_material_property(node,'',channel):
                raise RuntimeError(f'Cannot wire {name} material channel {channel}')
        edit.recompile_material(material)
        if not assets.save_loaded_asset(material,False):
            raise RuntimeError(f'Cannot save {name}')
        materials[name]=material
    return materials

def assign_finishes(mesh,finishes):
    slots=mesh.get_editor_property('static_materials')
    names=[str(slot.get_editor_property('material_slot_name')) for slot in slots]
    if sorted(names)!=sorted(finishes):
        raise RuntimeError(f'Check garden material slots: {names}')
    for index,name in enumerate(names):
        mesh.set_material(index,finishes[name])
    if not assets.save_loaded_asset(mesh,False):
        raise RuntimeError('Cannot save '+mesh.get_name())

def place_relay(mesh):
    x,y,z=RELAY_BASE
    relay=actors.spawn_actor_from_class(u.load_class(None,'/Script/MoonGarden.GardenRelay'),u.Vector(x,y,z+76))
    relay.set_actor_label('Messenger')
    relay.set_editor_property('tags',[u.Name('Messenger')])
    relay.get_editor_property('recorder').set_static_mesh(mesh)
    sound=find_one(import_one(root/'SourceArt/Audio/RelayTransport.wav',dest+'/Garden'),u.SoundWave)
    relay.get_editor_property('transport').set_sound(sound)
    _,extent,_=u.SystemLibrary.get_component_bounds(relay.get_editor_property("recorder"))
    if abs(extent.z-72.44)>1 or extent.x>40 or extent.y>40:
        raise RuntimeError('Messenger dimensions mismatch')

def place_stars(mesh):
    audio=import_one(root/'SourceArt/Audio/GardenChime.wav',dest+'/Garden')
    chime=find_one(audio,u.SoundWave)
    star_class=u.load_class(None,'/Script/MoonGarden.GardenStar')
    for tag,xyz in MOTE_POSITIONS.items():
        actor=actors.spawn_actor_from_class(star_class,u.Vector(*xyz))
        actor.set_actor_label(tag)
        actor.set_editor_property('tags',[u.Name(tag)])
        actor.set_editor_property('chime',chime)
        actor.get_editor_property('gem').set_static_mesh(mesh)
        center,extent=actor.get_actor_bounds(False)
        if abs(extent.z-27.5)>1 or extent.y>9 or abs(center.z-xyz[2])>1:
            raise RuntimeError('Check pickup axes, scale and pivot')

finishes=mote_materials()
water=water_material()
for name in ['Cedar','Mint']:
    folder=dest+'/Travelers/'+name
    options=u.FbxImportUI()
    options.set_editor_property('automated_import_should_detect_type',False)
    options.mesh_type_to_import=u.FBXImportType.FBXIT_SKELETAL_MESH
    options.import_mesh=True
    options.import_as_skeletal=True
    options.import_animations=True
    options.skeletal_mesh_import_data.import_morph_targets=True
    options.skeletal_mesh_import_data.convert_scene=False
    options.anim_sequence_import_data.convert_scene=False
    loaded=import_one(root/'ImportArt/Travelers'/(name+'.fbx'),folder,options)
    # The animation may be returned as a secondary asset by the importer.
    if not any(isinstance(o,u.AnimSequence) for o in loaded):
        loaded=[assets.load_asset(path) for path in assets.list_assets(folder,recursive=False)]
    for kind,label in [(u.SkeletalMesh,'SK_'+name),(u.AnimSequence,'A_Stride')]:
        obj=find_one(loaded,kind)
        target=folder+'/'+label
        if obj.get_name()!=label and not assets.rename_loaded_asset(obj,target):
            raise RuntimeError('Cannot assign '+target)
        assets.save_loaded_asset(obj,False)

factory=u.BlueprintFactory()
factory.set_editor_property('parent_class',u.load_class(None,'/Script/MoonGarden.GardenTraveler'))
blueprint=tools.create_asset('BP_Traveler',dest+'/Travelers',u.Blueprint,factory)
if not blueprint:
    raise RuntimeError('Missing compiled MoonGarden module')
assets.save_loaded_asset(blueprint,False)

for f in files:
    opts = u.FbxImportUI()
    opts.import_mesh = True
    opts.import_as_skeletal = False
    opts.import_materials = f.stem not in {'StarMote','Messenger'}
    opts.import_textures = False
    data = opts.static_mesh_import_data
    data.combine_meshes = True
    data.auto_generate_collision = False
    data.convert_scene = False
    data.convert_scene_unit = True
    data.transform_vertex_to_absolute = True
    mesh = find_one(import_one(f,dest+'/Geometry',opts),u.StaticMesh)
    if f.stem in {'StarMote','Messenger'}:
        assign_finishes(mesh,finishes)
        if f.stem=='StarMote':
            place_stars(mesh)
        else:
            place_relay(mesh)
        continue
    if f.stem in {'Bridge','Repair','Skyway','Meadow','Stone','MoonGate','DewTower','Orrery','Forest'}:
        mesh.get_editor_property('body_setup').set_editor_property(
            'collision_trace_flag', u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        assets.save_loaded_asset(mesh,False)
    if f.stem == 'Rill':
        applied=False
        for index,slot in enumerate(mesh.get_editor_property('static_materials')):
            if 'water' in str(slot.get_editor_property('material_slot_name')).lower():
                mesh.set_material(index,water)
                applied=True
        if not applied:
            raise RuntimeError('Rill lost its water material slot')
        assets.save_loaded_asset(mesh,False)
    position = u.Vector(1100,-4937,835) if f.stem in {'OpticalRing','StarPlate'} else origin
    actor = actors.spawn_actor_from_object(mesh,position)
    actor.set_actor_label(f.stem)
    actor.set_editor_property('tags',[u.Name(f.stem)])
    if f.stem in {'Repair','Skyway','Moon','OpticalRing'}:
        actor.static_mesh_component.set_mobility(u.ComponentMobility.MOVABLE)
    if f.stem in {'Repair','Skyway'}:
        actor.set_actor_hidden_in_game(True)
        actor.set_actor_enable_collision(False)
    if f.stem == 'Skyway':
        center,extent=actor.get_actor_bounds(False)
        if abs(center.x-3000)>10 or abs(center.y+8525)>10:
            raise RuntimeError('Skyway FBX axis or scale mismatch, check import settings')
    if f.stem == 'Meadow':
        center,extent = actor.get_actor_bounds(False)
        if abs(extent.x-6400)>5 or abs(extent.y-8000)>5:
            raise RuntimeError('Expected 128 x 160 m terrain')
    if f.stem in {'OpticalRing','StarPlate'}:
        center,extent = actor.get_actor_bounds(False)
        if extent.z<43 or extent.z>54 or extent.y>25:
            raise RuntimeError(f'Optics FBX orientation mismatch: {f.stem}')
for cls in (u.SkyAtmosphere,u.SkyLight,u.ExponentialHeightFog):
    actors.spawn_actor_from_class(cls,origin)
light = actors.spawn_actor_from_class(u.DirectionalLight, u.Vector(0,0,3000),u.Rotator(roll=0,pitch=-37,yaw=32))
light.get_component_by_class(u.DirectionalLightComponent).set_editor_property('atmosphere_sun_light', True)
# Nudge PlayerStarts using imported beacon bounds if axis conversion differs.
for x,y,name in [(-2400,3200,'Cedar'),(1900,3000,'Mint')]:
    start = actors.spawn_actor_from_class(u.PlayerStart,u.Vector(x,y,120))
    start.set_actor_label('Start_'+name)
if not editor.save_current_level():
    raise RuntimeError('Save failed')
u.log('Review map scale, orientation, collision, materials and starts: '+level)
