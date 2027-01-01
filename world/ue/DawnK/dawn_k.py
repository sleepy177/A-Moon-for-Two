"""In a private G2-on-F project, run via Execute Python Script after F art verification."""
from pathlib import Path
import json, sys, hashlib, math
from collections import defaultdict

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
import asset_layer_v4 as v4
import garden_k as garden
import dawn_ground_data as ground

DEST='/Game/MoonPort/DawnK'
LEVEL=DEST+'/Maps/L_FirstLight_DawnK'
PLAN='96ee70f6615616c57f54bc2c40a9d7ae6f67bab73357de79837d98e4585349f0'
need=v4.require

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def preflight():
    p=ROOT/'Understory.json'
    need(digest(p)==PLAN,'Layout drift')
    plan=json.loads(p.read_bytes())
    for path,pin in plan['source'].items():
        need(digest(ROOT/path)==pin,path)
    west=ROOT/'ArtSource/WestV2'
    reg=ground.read(west/'registration.json')
    need(reg['origin_m']==[1080.39,6169.28,32.55] and reg['max_inner_delta_m']<.0001 and
         set(reg['tiles'])=={'WestV2_g_ring','WestV2_dense','WestV2_pond'},'WestV2 registration')
    for name,tile in reg['tiles'].items():
        need(digest(west/(name+'.fbx'))==tile['sha256'],name)
    catalog=ground.read(ground.TRANSFER/'catalog.json')
    for path,key in [(ground.TRANSFER/'T_QuaterniusVine.png','vine_mask'),
                     (ground.GROUND/'Inputs/Grass_MoonDawn.png','source_palette')]:
        need(digest(path)==catalog[key],key)
    for group,entries in catalog['assets'].items():
        for item in entries:
            path=ground.TRANSFER/item['file']
            need(digest(path)==item['sha256'] and
                 v4.glb_signatures(path)[item['name']][1]==item['triangles'],group)
    placements=defaultdict(list,plan['instances'])
    for key,rows in ground.beds():
        placements[key]=[ground.frame(r) for r in rows]
    for vine in ground.read(ROOT/'ArtSource/TowerGrowth/Contact.json')['placements']:
        placements[vine['asset']].append(vine['matrix'])
    need(sum(map(len,placements.values()))==71097 and len(placements)==12,'Layer coverage')
    for key,rows in placements.items():
        seen=set()
        for matrix in rows:
            p,axes,s=v4.pose(matrix,v4.WORLD_BASIS)
            need(p not in seen and all(map(math.isfinite,(*p,*s))),key)
            seen.add(p)
    o=ROOT/'ArtSource/DawnK'
    for file,h in ground.read(o/'pins.json').items():need(digest(o/file)==h,file)
    for key,rows in ground.read(o/'fringe.json').items():
        for m in rows:v4.pose(m,v4.WORLD_BASIS)
        placements[key].extend(rows)
    for key,rows in ground.read(o/'growth.json').items():
        for m in rows:v4.pose(m,v4.WORLD_BASIS)
        placements[key].extend(rows)
    for patch in ground.read(o/'gate.json'):
        v4.pose(patch['matrix'],v4.WORLD_BASIS)
        placements[patch['key']].append(patch['matrix'])
    for filename,pin in ground.read(ROOT/'ArtSource/DawnK/water.json')['textures'].items():
        need(digest(ROOT/'ArtSource/DawnK'/filename)==pin,filename)
    return catalog['assets'],placements

def native(catalog,placements):
    import unreal as u
    import walk_support_native
    import chapter_stage
    assets=u.EditorAssetLibrary
    actors=u.get_editor_subsystem(u.EditorActorSubsystem)
    editor=u.get_editor_subsystem(u.LevelEditorSubsystem)
    tools=u.AssetToolsHelpers.get_asset_tools()
    me=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
    need(Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()==ROOT,'Wrong project')
    source=chapter_stage.content_path(ROOT,v4.MAP).with_suffix('.umap')
    original=digest(source)
    def receipt(p):
        r=ground.read(p)
        return (r.get('art_map_sha256')==original and r.get('map')==v4.MAP and
                r.get('native_art_import_and_reload') and r.get('guarded_creek',{}).get('enabled') is True and r.get('dawn_light',{}).get('enabled') is True)
    need(any(receipt(p) for p in (ROOT/'Saved/NativeDelivery').glob('art-*.json')),'Require verified F art map')
    need(not assets.does_directory_exist(DEST),'Fresh DawnK destination required')
    need(not u.EditorLoadingAndSavingUtils.get_dirty_map_packages(),'Save or discard pending map edits first')
    need(editor.new_level_from_template(LEVEL,v4.MAP) and editor.load_level(LEVEL),'Copy F')
    def actor(label):
        a,=[x for x in actors.get_all_level_actors() if x.get_actor_label()==label]
        need(a.get_level().get_path_name().split('.')[0]==LEVEL,label)
        return a
    def check_game(converted=False):
        if not converted:
            walk_support_native.verify_native(ROOT,actors.get_all_level_actors())
        else:
            import beacon_shafts
            beacon_shafts.verify(u,ROOT,actors.get_all_level_actors())
            need(not actor('Paving').get_actor_enable_collision(),'Legacy collision still active')
            for label in ('Meadow','WalkablePad','Bridge'):
                a=actor(label)
                need(a.get_actor_enable_collision() and a.static_mesh_component.get_collision_enabled()
                     in (u.CollisionEnabled.QUERY_AND_PHYSICS,u.CollisionEnabled.QUERY_ONLY),label+' support lost')
        need(actor('Meadow').static_mesh_component.get_editor_property('static_mesh').get_name()==('Inside' if converted else 'SM_G421_GuardedMeadow'),'Wrong grade')
        for name in ('Repair','Bridge','Skyway','Messenger','DewTower','Orrery','Sail','MoonGate'):
            actor(name)
    check_game()

    def load(path,cls,options=None):
        task=u.AssetImportTask()
        if options is not None:task.options=options
        task.filename=str(path)
        task.destination_path=DEST+'/Assets/'+path.stem
        task.automated=True
        task.async_=False
        task.replace_existing=False
        task.save=False
        tools.import_asset_tasks([task])
        obj,=[m for m in task.get_objects() if isinstance(m,cls)]
        need(obj.get_path_name().startswith(DEST+'/'),path.name)
        return obj

    def material(vine):
        edit=u.MaterialEditingLibrary
        tex=load(ground.TRANSFER/'T_QuaterniusVine.png' if vine else
                 ground.GROUND/'Inputs/Grass_MoonDawn.png',u.Texture2D)
        mat=tools.create_asset('M_DawnVine' if vine else 'M_DawnGrass',DEST,u.Material,u.MaterialFactoryNew())
        mat.set_editor_property('two_sided',True)
        if vine:mat.set_editor_property('blend_mode',u.BlendMode.BLEND_MASKED)
        def node(cls,x,y):
            return edit.create_material_expression(mat,cls,x,y)
        def link(a,b,pin):
            need(edit.connect_material_expressions(a,'',b,pin),pin)
        sample=node(u.MaterialExpressionTextureSample,-850,-220)
        sample.set_editor_property('texture',tex)
        if vine:
            need(edit.connect_material_property(sample,'A',u.MaterialProperty.MP_OPACITY_MASK),'Vine mask')
        # Small shared per-instance value changes, no material per clump.
        bias=node(u.MaterialExpressionMultiply,-640,50)
        bias.set_editor_property('const_b',.19)
        link(node(u.MaterialExpressionPerInstanceRandom,-860,50),bias,'A')
        level=node(u.MaterialExpressionAdd,-460,30)
        level.set_editor_property('const_b',.84)
        link(bias,level,'A')
        colour=node(u.MaterialExpressionMultiply,-240,-160)
        link(sample,colour,'A')
        link(level,colour,'B')
        if not vine:colour=garden.foliage(u,mat,node,colour)
        need(edit.connect_material_property(colour,'',u.MaterialProperty.MP_BASE_COLOR),'Foliage colour')
        rough=node(u.MaterialExpressionConstant,-240,180)
        rough.set_editor_property('r',.83)
        need(edit.connect_material_property(rough,'',u.MaterialProperty.MP_ROUGHNESS),'Leaf roughness')
        need(not edit.recompile_material(mat),'Foliage compile')
        return mat

    def box(m):
        b=m.get_bounding_box()
        return [(p.x,p.y,p.z) for p in (b.min,b.max)]
    # Retain existing F gameplay ground. This exterior is scenic until an authored
    # route, shoreline and playable slope checks are approved.
    west=ROOT/'ArtSource/DawnK'
    tiles=ground.read(west/'registration.json')['tiles']
    terrain=tools.create_asset('M_WestV2',DEST,u.Material,u.MaterialFactoryNew())
    edit=u.MaterialEditingLibrary
    vc=edit.create_material_expression(terrain,u.MaterialExpressionVertexColor,-240,0)
    need(edit.connect_material_property(vc,'',u.MaterialProperty.MP_BASE_COLOR),'Landscape colour')
    rough=edit.create_material_expression(terrain,u.MaterialExpressionConstant,-240,120)
    rough.set_editor_property('r',.87)
    need(edit.connect_material_property(rough,'',u.MaterialProperty.MP_ROUGHNESS),'Landscape roughness')
    edit.recompile_material(terrain)
    cloud=garden.clouds(u,tools,DEST)
    import asset_layer_v5 as v5
    for ridge in v5.RIDGES:
        old,=actor('FLV5_'+ridge).get_components_by_class(u.HierarchicalInstancedStaticMeshComponent)
        need(old.get_collision_enabled()==u.CollisionEnabled.NO_COLLISION,'Scenic terrain only')
        old.set_visibility(False,False)
    for name,tile in tiles.items():
        opts=u.FbxImportUI()
        opts.import_mesh=True
        opts.import_as_skeletal=opts.import_materials=opts.import_textures=False
        d=opts.static_mesh_import_data
        d.combine_meshes=d.convert_scene_unit=d.transform_vertex_to_absolute=True
        d.convert_scene=d.auto_generate_collision=d.remove_degenerates=False
        d.normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS
        d.vertex_color_import_option=u.VertexColorImportOption.REPLACE
        mesh=load(west/(name+'.fbx'),u.StaticMesh,opts)
        need(mesh.get_num_triangles(0)==tile['triangles'] and me.has_vertex_colors(mesh),name)
        expected_box=v4.converted_bounds(tile['bounds'],v4.WORLD_BASIS)
        need(all(v4.close(x,y,.1) for x,y in zip(expected_box,box(mesh))),name+' wrong axes')
        mesh.set_material(0,cloud if name=='CloudBank' else terrain)
        if name=='Inside':
            mesh.get_editor_property('body_setup').set_editor_property('collision_trace_flag',u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
            c=actor('Meadow').static_mesh_component
            need(c.set_static_mesh(mesh),'Core mesh replacement')
            continue
        a=actors.spawn_actor_from_class(u.StaticMeshActor,u.Vector(0,0,0))
        a.set_actor_label(name)
        c=a.static_mesh_component
        c.set_static_mesh(mesh)
        c.set_collision_profile_name('NoCollision')
        c.set_cast_shadow(False)
    mats={v:material(v) for v in [True,False]}
    meshes={}
    bounds={}
    actual={}
    for key,levels in catalog.items():
        for lod,item in enumerate(levels):
            mesh=load(ground.TRANSFER/item['file'],u.StaticMesh)
            need(mesh.get_num_triangles(0)==item['triangles'] and mesh.get_num_sections(0)==1,key)
            bounds[item['name']]=item['bounds_m']
            actual[item['name']]=box(mesh)
            mesh.set_material(0,mats[key in ground.VINELIST])
            if lod==0:meshes[key]=mesh
            else:need(me.set_lod_from_static_mesh(meshes[key],lod,mesh,0,True)==lod,key)
        if len(levels)>1:
            need(me.set_lod_screen_sizes(meshes[key],list(ground.SCREEN)),key)
            need(v4.close(me.get_lod_screen_sizes(meshes[key]),ground.SCREEN,.001),key)
    basis=v4.calibrate(bounds,actual)
    # Reuse the actual imported V4 meshes, textures and material slots.
    signatures=v4.glb_signatures(ROOT/'ArtSource/V4/FirstLight_StaticMeshes.glb')
    reused={}
    for key in placements.keys()-catalog.keys():
        comp,=actor('FLV4_'+key).get_components_by_class(u.HierarchicalInstancedStaticMeshComponent)
        mesh=comp.get_editor_property('static_mesh')
        need(mesh.get_num_triangles(0)==signatures[key][1] and
             all(mesh.get_material(i) for i in range(signatures[key][2])),key)
        meshes[key]=mesh
        reused[key]=box(mesh)
    # Axis signs cannot be determined from centred plants alone. Include
    # the retained asymmetric V4 skyline as in the original V4 import.
    far,=actor('FLV4_'+v4.FAR).get_components_by_class(u.HierarchicalInstancedStaticMeshComponent)
    reused[v4.FAR]=box(far.get_editor_property('static_mesh'))
    signatures[v4.FAR],=v4.glb_signatures(ROOT/'ArtSource/V4'/(v4.FAR+'.glb')).values()
    old_basis=v4.calibrate({k:signatures[k][0] for k in reused},reused)
    sub=u.get_engine_subsystem(u.SubobjectDataSubsystem)
    api=u.SubobjectDataBlueprintFunctionLibrary
    def obj(h):
        return api.get_associated_object(api.get_data(h))
    palette=garden.read_palette(ROOT)
    turf_codes={}
    wet_map=garden.wet_map(u,ROOT,load)
    stone=garden.stone(u,tools,DEST,wet_map)
    garden.sky(u,actors.get_all_level_actors())
    expected={}
    for key,rows in placements.items():
        cells=defaultdict(list)
        for m in rows:
            cells[math.floor(m[0][3]/32),math.floor(m[1][3]/32)].append(m)
        for (x,y),cell in sorted(cells.items()):
            label=f'DawnK_{key}_{x}_{y}'
            a=actors.spawn_actor_from_class(u.StaticMeshActor,u.Vector(0,0,0))
            a.set_actor_label(label)
            root=a.get_component_by_class(u.StaticMeshComponent)
            parent=next(h for h in sub.k2_gather_subobject_data_for_instance(a) if obj(h)==root)
            handle,reason=sub.add_new_subobject(u.AddNewSubobjectParams(parent_handle=parent,
                new_class=u.HierarchicalInstancedStaticMeshComponent,conform_transform_to_parent=True))
            c=obj(handle)
            need(c and c.get_owner()==a,str(reason))
            c.set_mobility(u.ComponentMobility.STATIC)
            c.set_static_mesh(meshes[key])
            c.set_collision_profile_name('NoCollision')
            c.set_cast_shadow(False)
            c.set_cull_distances(*(ground.CULL_CM if key in ground.LIST else
                                   (3200,4200) if key in ground.VINELIST else (3600,5000)))
            poses=[v4.pose(m,basis if key in catalog else old_basis) for m in cell]
            ts=[u.Transform(location=u.Vector(*p),scale=u.Vector(*s),
                    rotation=u.MathLibrary.make_rotation_from_axes(*(u.Vector(*v) for v in axes)))
                for p,axes,s in poses]
            ids=c.add_instances(ts,True,True,False)
            need(list(ids)==list(range(len(cell))),label)
            if key in ground.LIST:
                turf_codes[label]=garden.wind(c,cell,catalog[key][0]['bounds_m'][1][2],palette)
            if 'modelShape' in key:
                c.set_material(0,stone)
                c.set_cull_distances(1800,2750)
            expected[label]=(key,poses)
    def settings():
        world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
        return u.GameplayStatics.get_actor_of_class(world,u.WorldSettings)
    mode=u.load_class(None,'/Script/MoonGarden.PetalMode')
    need(mode and settings(),'PetalMode unavailable')
    settings().set_editor_property('default_game_mode',mode)
    garden.stream(u,ROOT,actors,load)
    garden.ground_pines(u,actor)
    import optics_k
    water=optics_k.install(u,ROOT,DEST,actors,load,wet_map)
    # Original boxes give invisible steps up to ~9 cm above the new surface.
    # Only in this copy, use the existing continuous Meadow, piers and pad colliders.
    actor('Paving').set_actor_enable_collision(False)
    actor('Paving').static_mesh_component.set_visibility(False,False)
    need(assets.save_directory(DEST,only_if_is_dirty=True,recursive=True) and editor.save_current_level(),'Save H')
    need(editor.load_level(v4.MAP) and editor.load_level(LEVEL),'Reopen H')
    check_game(converted=True)
    garden.stream(u,ROOT,actors,load,True)
    garden.ground_pines(u,actor,True)
    import asset_rill_fl13_native
    actor('DawnWake')
    for ridge in v5.RIDGES:
        old,=actor('FLV5_'+ridge).get_components_by_class(u.HierarchicalInstancedStaticMeshComponent)
        need(not old.is_visible(),'Double skyline')
    need(settings().get_editor_property('default_game_mode')==mode,'Mode persistence')
    need(actor('SailVisibleSolid').actor_has_tag(u.Name('DawnBoat')),'FL14 missing wake binding')
    for tag,c,k in garden.flow_actors(u,actors.get_all_level_actors()):
        if k==asset_rill_fl13_native.WATER:need(c.get_material(0)==water,tag)
    need(not actor('Paving').static_mesh_component.is_visible() and digest(source)==original,'Paving or base')
    for name,tile in tiles.items():
        if name=='Inside':
            c=actor('Meadow').static_mesh_component
            need(c.get_material(0).get_name()=='M_BedK' and c.get_editor_property('static_mesh').get_num_triangles(0)==41480,'Bed persistence')
            continue
        c=actor(name).static_mesh_component
        need(c.get_material(0)==(cloud if name=='CloudBank' else terrain) and c.get_collision_enabled()==u.CollisionEnabled.NO_COLLISION
             and c.get_editor_property('static_mesh').get_num_triangles(0)==tile['triangles'],name)
    for label,(key,poses) in expected.items():
        c,=actor(label).get_components_by_class(u.HierarchicalInstancedStaticMeshComponent)
        need(c.get_instance_count()==len(poses) and c.get_collision_enabled()==u.CollisionEnabled.NO_COLLISION
             and c.get_editor_property('static_mesh')==meshes[key],label)
        if key in ground.LIST:
            payload=list(c.get_editor_property('per_instance_sm_custom_data'))
            need(len(payload)==6*len(poses) and all(v4.close(payload[i*6:i*6+3],(p[0],-p[1],p[2]),.02) for i,(p,_,_) in enumerate(poses)),label+' wind')
            need(payload[5::6]==turf_codes[label],label+' terrain colours')
        if 'modelShape' in key:need(c.get_material(0)==stone,label+' weathering')
        for i,(p,axes,s) in enumerate(poses):
            t=c.get_instance_transform(i,True)
            for k,axis in enumerate(axes):
                q=u.MathLibrary.transform_location(t,u.Vector(*(100.*int(k==j) for j in range(3))))
                need(v4.close((q.x,q.y,q.z),[x+100.*a*s[k] for x,a in zip(p,axis)],.08),label)
    (ROOT/'Saved/NativeDelivery/dawn-k.json').write_text(json.dumps(dict(
        level=LEVEL,source=original,plan=PLAN,batches=len(expected),
        instances={k:len(v) for k,v in placements.items()},runtime_verified=False),indent=2))

if __name__=='__main__':
    checked=preflight()
    if '--offline' in sys.argv:print('Source checked:',{k:len(v) for k,v in checked[1].items()})
    else:native(*checked)
