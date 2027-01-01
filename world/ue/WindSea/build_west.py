"""Import the actual western Wind Sea terrain cell. Run after the V4 library exists."""
from pathlib import Path
import sys
import hashlib
import math
import json
from collections import defaultdict

ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT))
import asset_layer_v4 as v4
from asset_layer_v4 import require
ART=ROOT/'ArtSource/WindSea'
DEST='/Game/MoonPort/WindSea/West'
LEVEL=DEST+'/Maps/L_WindSea_West'


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def inputs():
    records=json.loads((ART/'Cell.json').read_text())
    for key,row in records.items():
        path=ART/(key+'.fbx' if isinstance(row,dict) else key)
        require(digest(path)==(row['sha256'] if isinstance(row,dict) else row),key)
    plan=json.loads((ART/'Placement.json').read_text())
    glb=ROOT/'ArtSource/V4/FirstLight_StaticMeshes.glb'
    require(digest(glb)==plan['v4'] and records['Coast.npz']==plan['source'],'Unregistered coastal source')
    require(plan['anchor']==[1068.52,3752.14,43.67] and len(plan['roots'])==1336,'Cell datum or roots')
    return records,plan,v4.glb_signatures(glb)


def matrix(row):
    x,y,z=row['xyz']
    a=math.radians(row['yaw'])
    u,v,w=row['scale']
    return [[u*math.cos(a),-v*math.sin(a),0,x],[u*math.sin(a),v*math.cos(a),0,-y],
            [0,0,w,z],[0,0,0,1]]


def material(u,tools,key):
    import river_material
    mat=tools.create_asset('M_West_'+key,DEST,u.Material,u.MaterialFactoryNew())
    edit=u.MaterialEditingLibrary
    prop=u.MaterialProperty
    def node(cls,x,y):
        return edit.create_material_expression(mat,cls,x,y)
    def output(expr,port,channel=''):
        require(edit.connect_material_property(expr,channel,port),key+' material output')
    def scalar(value,port,y):
        e=node(u.MaterialExpressionConstant,-300,y)
        e.set_editor_property('r',value)
        output(e,port)
    vertex=node(u.MaterialExpressionVertexColor,-850,0)
    if key=='Pane':
        mat.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT)
        mat.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
        mat.set_editor_property('two_sided',True)
        output(vertex,prop.MP_EMISSIVE_COLOR,'RGB')
        opacity=river_material.custom(u,mat,'return .12+.55*pow(1-saturate(abs(dot(N,V))),5);',
            [('N',node(u.MaterialExpressionPixelNormalWS,-880,340),''),
             ('V',node(u.MaterialExpressionCameraVectorWS,-880,520),'')],-300,320,True)
        output(opacity,prop.MP_OPACITY)
    else:
        if key in ('Chalk','Masonry'):
            moss=u.EditorAssetLibrary.load_asset('/Game/MoonPort/Rebuild01/CreekV4/T_MeadowMoss_BCR')
            require(moss,'V4 ground texture absent')
            tex=node(u.MaterialExpressionTextureObject,-850,480)
            tex.set_editor_property('texture',moss)
            pos=node(u.MaterialExpressionWorldPosition,-850,220)
            tint=river_material.custom(u,mat,SURFACE,[('Base',vertex,'RGB'),('P',pos,''),('Grain',tex,'')],-300,0)
            output(tint,prop.MP_BASE_COLOR)
        else:
            output(vertex,prop.MP_BASE_COLOR,'RGB')
        scalar({'Metal':.45,'Lens':.17,'Chalk':.91,'Masonry':.83}[key],prop.MP_ROUGHNESS,520)
        if key=='Metal':
            scalar(.66,prop.MP_METALLIC,720)
        if key=='Lens':
            mat.set_editor_property('two_sided',True)
            light=node(u.MaterialExpressionScalarParameter,-840,720)
            light.set_editor_property('parameter_name',u.Name('SignalStrength'))
            light.set_editor_property('default_value',0.)
            glow=river_material.custom(u,mat,'return Glass*clamp(Signal,0,8);',
                                        [('Glass',vertex,'RGB'),('Signal',light,'')],-300,730)
            output(glow,prop.MP_EMISSIVE_COLOR)
    require(not edit.recompile_material(mat),'Material compile '+key)
    return mat


SURFACE="""
// Use the existing pigment texture in two non-parallel projections.
// The large colour fields, cliff seams and path are baked in the mesh.
float2 a=(P.xy+P.z*float2(.33,-.65))/365.;
float2 b=float2(a.x*.45+a.y*.89,a.y*.45-a.x*.89)*.381;
float grit=Texture2DSample(Grain,GrainSampler,a).g;
float wash=Texture2DSample(Grain,GrainSampler,b).r;
return Base*(.93+.12*grit+.08*wash);
"""


def build(u,records,plan,signatures):
    tools=u.AssetToolsHelpers.get_asset_tools()
    editor=u.get_editor_subsystem(u.LevelEditorSubsystem)
    actors=u.get_editor_subsystem(u.EditorActorSubsystem)
    me=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
    assets=u.EditorAssetLibrary
    require(Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()==ROOT,'Wrong project')
    require(not assets.does_directory_exist(DEST),'Preserve existing West cell')
    require(not u.EditorLoadingAndSavingUtils.get_dirty_map_packages(),'Pending map edits')
    require(editor.load_level(v4.MAP),'V4 map missing')
    def actor(label):
        item,=[a for a in actors.get_all_level_actors() if a.get_actor_label()==label]
        return item
    prototypes={}
    bounds={}
    for name in {r['mesh'] for r in plan['roots']}:
        comp,=actor('FLV4_'+name).get_components_by_class(u.HierarchicalInstancedStaticMeshComponent)
        mesh=comp.get_editor_property('static_mesh')
        require(mesh.get_num_triangles(0)==signatures[name][1],name)
        box=mesh.get_bounding_box()
        bounds[name]=[(p.x,p.y,p.z) for p in (box.min,box.max)]
        prototypes[name]=mesh
    far,=actor('FLV4_'+v4.FAR).get_components_by_class(u.HierarchicalInstancedStaticMeshComponent)
    box=far.get_editor_property('static_mesh').get_bounding_box()
    bounds[v4.FAR]=[(p.x,p.y,p.z) for p in (box.min,box.max)]
    signatures[v4.FAR],=v4.glb_signatures(ROOT/'ArtSource/V4'/(v4.FAR+'.glb')).values()
    basis=v4.calibrate({k:signatures[k][0] for k in bounds},bounds)
    require(editor.new_level(LEVEL),'New streaming level')
    mats={key:material(u,tools,key) for key in ('Chalk','Metal','Lens','Pane','Masonry')}
    def load(name):
        opts=u.FbxImportUI()
        opts.import_mesh=True
        opts.import_as_skeletal=opts.import_materials=opts.import_textures=False
        settings=opts.static_mesh_import_data
        settings.combine_meshes=settings.convert_scene_unit=settings.transform_vertex_to_absolute=True
        settings.convert_scene=settings.auto_generate_collision=settings.remove_degenerates=False
        settings.normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS
        settings.vertex_color_import_option=u.VertexColorImportOption.REPLACE
        task=u.AssetImportTask()
        task.options=opts
        task.filename=str(ART/(name+'.fbx'))
        task.destination_path=DEST+'/Geometry'
        task.automated=True
        task.async_=task.replace_existing=task.save=False
        tools.import_asset_tasks([task])
        mesh,=[obj for obj in task.get_objects() if isinstance(obj,u.StaticMesh)]
        record=records[name]
        require(mesh.get_num_triangles(0)==record['triangles'] and me.has_vertex_colors(mesh),name)
        box=mesh.get_bounding_box()
        expected=v4.converted_bounds(record['bounds'],v4.WORLD_BASIS)
        require(all(v4.close([p.x,p.y,p.z],q,.15) for p,q in zip((box.min,box.max),expected)),name+' axes')
        names=[str(s.get_editor_property('material_slot_name')) for s in mesh.get_editor_property('static_materials')]
        require(sorted(names)==record['slots'],name+' slots')
        for i,k in enumerate(names):
            mesh.set_material(i,mats[k])
        mesh.get_editor_property('body_setup').set_editor_property('collision_trace_flag',
            u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        return mesh
    terrain=load('WestChalk')
    tower=load('OldLight0')
    distant=load('OldLight1')
    require(me.set_lod_from_static_mesh(tower,1,distant,0,True)==1,'Lantern LOD')
    require(me.set_lod_screen_sizes(tower,[1.,.18]),'Tower screen sizes')
    for name,mesh,position in [('WestChalk',terrain,[0,0,0]),('OldLight',tower,plan['site'])]:
        a=actors.spawn_actor_from_class(u.StaticMeshActor,u.Vector(*[100*x for x in position]))
        a.set_actor_label(name)
        a.set_editor_property('tags',[u.Name('WindSea_'+name)])
        c=a.static_mesh_component
        c.set_mobility(u.ComponentMobility.STATIC)
        c.set_static_mesh(mesh)
        c.set_collision_profile_name('BlockAll')
    groups=defaultdict(list)
    for row in plan['roots']:
        p,axes,s=v4.pose(matrix(row),basis)
        groups[row['mesh'],math.floor(p[0]/3200),math.floor(p[1]/3200)].append(
            u.Transform(location=u.Vector(*p),scale=u.Vector(*s),
                        rotation=u.MathLibrary.make_rotation_from_axes(*(u.Vector(*v) for v in axes))))
    sub=u.get_engine_subsystem(u.SubobjectDataSubsystem)
    api=u.SubobjectDataBlueprintFunctionLibrary
    expected={}
    for (name,x,y),items in groups.items():
        a=actors.spawn_actor_from_class(u.StaticMeshActor,u.Vector(0,0,0))
        label=f'Coast_{name}_{x}_{y}'
        a.set_actor_label(label)
        root=a.static_mesh_component
        h=next(k for k in sub.k2_gather_subobject_data_for_instance(a)
               if api.get_associated_object(api.get_data(k))==root)
        handle,reason=sub.add_new_subobject(u.AddNewSubobjectParams(parent_handle=h,
            new_class=u.HierarchicalInstancedStaticMeshComponent,conform_transform_to_parent=True))
        c=api.get_associated_object(api.get_data(handle))
        require(c and c.get_owner()==a,str(reason))
        c.set_mobility(u.ComponentMobility.STATIC)
        c.set_static_mesh(prototypes[name])
        c.set_collision_profile_name('NoCollision')
        c.set_cast_shadow(False)
        c.set_cull_distances(3200,4600)
        require(len(c.add_instances(items,True,True,False))==len(items),label)
        expected[label]=len(items)
    require(assets.save_directory(DEST,only_if_is_dirty=True,recursive=True) and editor.save_current_level(),'Save West')
    require(editor.load_level(v4.MAP) and editor.load_level(LEVEL),'Reopen West')
    old=actor('OldLight').static_mesh_component.get_editor_property('static_mesh')
    require(old.get_num_triangles(1)==records['OldLight1']['triangles'],'Saved LOD')
    require(actor('WestChalk').static_mesh_component.get_editor_property('static_mesh')==terrain,'Saved terrain')
    for label,n in expected.items():
        c,=actor(label).get_components_by_class(u.HierarchicalInstancedStaticMeshComponent)
        require(c.get_instance_count()==n and c.get_collision_enabled()==u.CollisionEnabled.NO_COLLISION,label)
    print('Wind Sea West saved and reopened',LEVEL,len(expected))


if __name__=='__main__':
    data=inputs()
    if '--offline' in sys.argv:
        print('Source verified',len(data[1]['roots']))
    else:
        import unreal
        build(unreal,*data)
