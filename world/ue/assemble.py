"""Run once from a clean MoonGarden editor via Execute Python Script."""
import unreal as u
import runpy
from pathlib import Path

root = Path(__file__).resolve().parent
if Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve() != root:
    raise RuntimeError('Only run in the standalone MoonGarden project')
runpy.run_path(str(root/'verify_inputs.py'))['verify'](root)
if not u.load_class(None,'/Script/MoonGarden.GardenTraveler'):
    raise RuntimeError('Build the MoonGardenEditor target before assembly')
dest = '/Game/MoonPort'
level = dest + '/Maps/L_FirstLight_GroveV5'
assets = u.EditorAssetLibrary
if assets.does_directory_exist(dest):
    raise RuntimeError('Refusing to replace an existing rebuild folder')
files = sorted((root/'SourceArt/Garden').glob('*.fbx'))
if len(files) != 18:
    raise RuntimeError('Expected 18 FBX groups under SourceArt/Garden')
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
    loaded=import_one(root/'SourceArt/Travelers'/(name+'.fbx'),folder,options)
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
    task = u.AssetImportTask()
    opts = u.FbxImportUI()
    opts.import_mesh = True
    opts.import_as_skeletal = False
    opts.import_materials = True
    opts.import_textures = False
    data = opts.static_mesh_import_data
    data.combine_meshes = True
    data.auto_generate_collision = False
    data.convert_scene = False
    data.convert_scene_unit = True
    task.filename = str(f)
    task.destination_path = dest + '/Geometry'
    task.automated = True
    task.replace_existing = False
    task.options = opts
    task.save = True
    tools.import_asset_tasks([task])
    meshes = [obj for obj in task.get_objects() if isinstance(obj,u.StaticMesh)]
    if len(meshes) != 1:
        raise RuntimeError('Inspect import settings for ' + f.name)
    mesh = meshes[0]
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
    if mesh:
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
