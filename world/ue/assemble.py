"""Run once from a clean MoonGarden editor via Execute Python Script."""
import unreal as u
from pathlib import Path

root = Path(__file__).resolve().parent
if Path(u.Paths.project_dir()).resolve() != root:
    raise RuntimeError('Only run in the standalone MoonGarden project')
dest = '/Game/MoonPort/Rebuild01'
level = dest + '/Maps/L_FirstLight_GroveV5'
assets = u.EditorAssetLibrary
if assets.does_directory_exist(dest):
    raise RuntimeError('Refusing to replace an existing rebuild folder')
files = sorted(root.glob('*.fbx'))
if len(files) != 16:
    raise RuntimeError('Expected 16 FBX groups next to assemble.py')
editor = u.get_editor_subsystem(u.LevelEditorSubsystem)
actors = u.get_editor_subsystem(u.EditorActorSubsystem)
if not editor.new_level(level):
    raise RuntimeError('Could not create level')
tools = u.AssetToolsHelpers.get_asset_tools()
origin = u.Vector(0,0,0)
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
    data.convert_scene = True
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
    # Leave both unlockable bridges in the content browser.
    if f.stem not in {'Repair','Skyway'}:
        actor = actors.spawn_actor_from_object(mesh,origin)
        actor.set_actor_label(f.stem)
        if f.stem == 'Meadow':
            center,extent = actor.get_actor_bounds(False)
            u.log('Check terrain dimensions in cm: '+str(extent*2))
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
