"""K-only editor operations. Never modify imported F materials or their source map."""
import math, struct
import dawn_palette as base
import asset_rill_fl13_native as fl
import dawn_lighting as lights
import river_material as river
from asset_layer_v4 import require
LEVEL='/Game/MoonPort/DawnK/Maps/L_FirstLight_DawnK'
KEY=(-119.,-15.)
SUN=dict(base.SUN,intensity=3.48,light_source_angle=3.4,contact_shadow_length=.022)
LIGHT_COLOR=(1.,.809,.61,1.)
FILL=dict(base.FILL,intensity=1.29,lower_hemisphere_color=(.092,.136,.154,1.))
FILL_COLOR=(.71,.86,1.,1.)
MIST=dict(base.MIST,fog_density=.029,fog_height_falloff=.31,fog_max_opacity=.83,
          fog_inscattering_luminance=(.37,.47,.68,1.),
          directional_inscattering_luminance=(.48,.26,.125,1.))
SKY=dict(base.SKY,sky_luminance_factor=(.91,.97,1.05,1.))
current=lights.current

def scoped(items,tag):
    a,=items
    require(a.get_level().get_path_name().split('.')[0]==LEVEL and not a.get_editor_property('hidden'),tag)
    return a

def flow_actors(u,actors):
    for key,(_,kind) in fl.EXPECTED.items():
        a=scoped((a for a in actors if a.actor_has_tag(u.Name(key))),key)
        c=a.static_mesh_component
        require(c.is_visible() and not c.get_editor_property('hidden_in_game') and
                not a.get_actor_enable_collision() and c.get_collision_enabled()==u.CollisionEnabled.NO_COLLISION
                and not c.get_editor_property('cast_shadow'),key)
        yield key,c,kind

def sky(u,actors):
    for cls,component,settings in [(u.DirectionalLight,u.DirectionalLightComponent,SUN),
            (u.SkyLight,u.SkyLightComponent,FILL),(u.ExponentialHeightFog,u.ExponentialHeightFogComponent,MIST),
            (u.SkyAtmosphere,u.SkyAtmosphereComponent,SKY)]:
        a=scoped((a for a in actors if isinstance(a,cls)),str(cls))
        c=a.get_component_by_class(component)
        if settings is SUN:
            a.set_actor_rotation(u.Rotator(roll=0,pitch=KEY[1],yaw=KEY[0]),False)
            c.set_light_color(u.LinearColor(*LIGHT_COLOR))
        if settings is FILL:
            fill=c
            c.set_light_color(u.LinearColor(*FILL_COLOR))
        for k,v in settings.items():
            c.set_editor_property(lights.prop(c,k),u.LinearColor(*v) if isinstance(v,tuple) else v)
    fill.recapture_sky()

LEAF="""
float2 q=WorldCm.xy*.01;
float grove=.5+.24*sin(.38*q.x+.21*q.y)+.18*cos(.31*q.y-.26*q.x)+.08*sin(1.23*q.x);
float3 hue=lerp(float3(.70,.94,1.17),float3(1.20,1.09,.81),saturate(grove+.21*(Seed-.5)));
float3 blade=saturate(Leaf*hue+float3(.014,.029,.019));
return lerp(blade,Turf,.78*RootWeight);
"""
TURF="""
return fmod(floor(Code/float3(16384,128,1)),128)/127.;
"""
FADE="""
float height=max(WorldCm.z-D2,0);
float3 delta=ViewCm-float3(D0,-D1,D2);
float fade=smoothstep(.60*EndCm*EndCm,EndCm*EndCm,dot(delta,delta));
return Wind*(1-fade)-float3(0,0,min(height,64)*fade);
"""
def foliage(u,mat,node,colour):
    pos=node(u.MaterialExpressionWorldPosition,-1460,480)
    pos.set_editor_property('world_position_shader_offset',u.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS)
    data=[]
    for i in range(5):
        e=node(u.MaterialExpressionPerInstanceCustomData,-1200,680+i*110)
        e.set_editor_property('data_index',i)
        data.append(('D'+str(i),e,''))
    src=wind_code()
    offset=river.custom(u,mat,src,data+[('WorldCm',pos,''),('TimeSeconds',node(u.MaterialExpressionTime,-1200,1360),'')],-550,690)
    import dawn_ground_data as ground
    eye=node(u.MaterialExpressionCameraPositionWS,-900,1600)
    end=node(u.MaterialExpressionConstant,-900,1720)
    end.set_editor_property('r',float(ground.CULL_CM[1]))
    offset=river.custom(u,mat,FADE,[('Wind',offset,''),('WorldCm',pos,''),('ViewCm',eye,''),('EndCm',end,'')]+data[:3],-290,690)
    require(u.MaterialEditingLibrary.connect_material_property(offset,'',u.MaterialProperty.MP_WORLD_POSITION_OFFSET),'Grass WPO')
    mat.set_editor_property('max_world_position_offset_displacement',65.)
    code=node(u.MaterialExpressionPerInstanceCustomData,-1200,1770)
    code.set_editor_property('data_index',5)
    turf=river.custom(u,mat,TURF,[('Code',code,'')],-860,1790)
    weight=river.custom(u,mat,'return 1-smoothstep(0,.65,(WorldCm.z-D2)/max(1,D3));',
                        [('WorldCm',pos,''),data[2],data[3]],-860,1990,True)
    def interpolate(expr,y):
        e=node(u.MaterialExpressionVertexInterpolator,-570,y)
        require(u.MaterialEditingLibrary.connect_material_expressions(expr,'',e,''),'Grass interpolator')
        return e
    shade=[('Turf',interpolate(turf,1790),''),('RootWeight',interpolate(weight,1990),'')]
    return river.custom(u,mat,LEAF,shade+[('WorldCm',pos,''),('Leaf',colour,''),('Seed',node(u.MaterialExpressionPerInstanceRandom,-680,-400),'')],-50,-160)

def read_palette(root):
    raw=(root/'ArtSource/DawnK/RootPalette.bin').read_bytes()
    return {(x,y):code for x,y,code in struct.iter_unpack('<iiI',raw)}

def wind(c,rows,height,palette):
    codes=[]
    c.set_num_custom_data_floats(6)
    for i,m in enumerate(rows):
        x,y,z=[100*r[3] for r in m[:3]]
        code=palette[round(m[0][3]*1000),round(m[1][3]*1000)]
        codes.append(code)
        values=(x,y,z,height*100*m[2][2],(x*.015+y*.017)%math.tau,code)
        for j,val in enumerate(values):
            require(c.set_custom_data_value(i,j,float(val),i==len(rows)-1 and j==5),'Root payload')
    require(len(c.get_editor_property('per_instance_sm_custom_data'))==6*len(rows),'Missing wind rows')
    return codes

STONE="""
float wet=Bank;
float3 ash=lerp(float3(.31,.30,.255),float3(.49,.45,.36),Seed);
float3 lichen=lerp(ash,float3(.105,.154,.065),smoothstep(.24,.49,Ground.g)*.72);
return lichen*(.73+.84*Ground.rgb)*(1-.51*wet);
"""
def wet_map(u,root,load):
    wet=load(root/'ArtSource/DawnK/Wet.png',u.Texture2D)
    wet.set_editor_property('srgb',False)
    wet.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_EDITOR_ICON)
    for axis in ('address_x','address_y'):
        wet.set_editor_property(axis,u.TextureAddress.TA_CLAMP)
    return wet

def stone(u,tools,dest,wet):
    mat=tools.create_asset('M_SchistK',dest,u.Material,u.MaterialFactoryNew())
    edit=u.MaterialEditingLibrary
    def node(cls,x,y):return edit.create_material_expression(mat,cls,x,y)
    pos=node(u.MaterialExpressionWorldPosition,-1200,60)
    uv=river.custom(u,mat,'return Pos*float3(.009,-.009,0);',[('Pos',pos,'')],-950,140)
    mask=node(u.MaterialExpressionComponentMask,-700,160)
    for ch in 'rgba':mask.set_editor_property(ch,ch in 'rg')
    require(edit.connect_material_expressions(uv,'',mask,'Input'),'Stone UV')
    sample=node(u.MaterialExpressionTextureSample,-480,160)
    sample.set_editor_property('texture',u.EditorAssetLibrary.load_asset('/Game/MoonPort/Rebuild01/CreekV4/T_MeadowMoss_BCR'))
    require(edit.connect_material_expressions(mask,'',sample,'UVs'),'Stone sample')
    damp=node(u.MaterialExpressionTextureObject,-1200,650)
    damp.set_editor_property('texture',wet)
    damp.set_editor_property('sampler_type',u.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
    bank=river.custom(u,mat,BANK,[('Pos',pos,''),('DampMap',damp,'')],-620,630,True)
    col=river.custom(u,mat,STONE,[('Bank',bank,'')]+[('Pos',pos,''),('Seed',node(u.MaterialExpressionPerInstanceRandom,-600,-100),''),('Ground',sample,'RGB')],-160,0)
    rough=river.custom(u,mat,'return lerp(.79,.32,Bank);',[('Bank',bank,'')],-160,440,True)
    for e,p in [(col,u.MaterialProperty.MP_BASE_COLOR),(rough,u.MaterialProperty.MP_ROUGHNESS)]:
        require(edit.connect_material_property(e,'',p),'Stone material')
    require(not edit.recompile_material(mat),'Stone compile')
    return mat

BANK="""
float2 uv=(Pos.xy+float2(800,8200))/float2(1600,12800);
float2 edge=min(uv,1-uv)*float2(128,1024);
float north=-Pos.y;
float level=clamp((north-400)*.135,0,972)-540+min(0,(north+300)*.11);
float damp=Texture2DSample(DampMap,DampMapSampler,saturate(uv)).r;
return damp*saturate(min(edge.x,edge.y))*(1-smoothstep(4,54,Pos.z-level));
"""

CLOUD="""
float2 q=Pos.xy*.01;
float w=.63*sin(dot(q,float2(.012,.027))-.042*Seconds)
       +.37*cos(dot(q,float2(.038,-.006))-.028*Seconds);
return float3(0,0,w*114.);
"""
def clouds(u,tools,dest):
    mat=tools.create_asset('M_CloudBankK',dest,u.Material,u.MaterialFactoryNew())
    edit=u.MaterialEditingLibrary
    def node(cls,y):return edit.create_material_expression(mat,cls,-740,y)
    vc=node(u.MaterialExpressionVertexColor,-210)
    offset=river.custom(u,mat,CLOUD,[('Pos',node(u.MaterialExpressionWorldPosition,150),''),
             ('Seconds',node(u.MaterialExpressionTime,470),'')],-230,140)
    mat.set_editor_property('max_world_position_offset_displacement',120.)
    require(edit.connect_material_property(vc,'RGB',u.MaterialProperty.MP_BASE_COLOR),'Bank color')
    require(edit.connect_material_property(offset,'',u.MaterialProperty.MP_WORLD_POSITION_OFFSET),'Bank WPO')
    require(not edit.recompile_material(mat),'Bank compile')
    return mat

def stream(u,root,actors,load,verify=False):
    """Replace only the changed surface pieces. Keep the fixed falls and outflow."""
    import json,asset_layer_v4 as v4
    folder=root/'ArtSource/DawnK'
    legacy=scoped_hidden(actors,'Rill')
    if not verify:
        # Legacy Rill remains in the template, but a hidden straight bed cannot
        # provide collision for a bent channel. Inside is the physical surface.
        legacy.set_actor_enable_collision(False)
        legacy.static_mesh_component.set_visibility(False,False)
    require(not legacy.get_actor_enable_collision() and not legacy.static_mesh_component.is_visible(),'Hidden bed')
    changed=json.loads((folder/'stream.json').read_bytes())
    require(set(changed)=={'RillFL13_Surface','RillFL13_Rapids','RillFL13_Foam'},'FL13 changed set')
    for key,c,kind in flow_actors(u,actors.get_all_level_actors()):
        if key not in changed:continue
        spec=changed[key]
        if not verify:
            opts=u.FbxImportUI()
            opts.import_mesh=True
            opts.import_as_skeletal=opts.import_materials=opts.import_textures=False
            d=opts.static_mesh_import_data
            d.combine_meshes=d.convert_scene_unit=d.transform_vertex_to_absolute=True
            d.convert_scene=d.auto_generate_collision=d.remove_degenerates=False
            mesh=load(folder/(key+'.fbx'),u.StaticMesh,opts)
            prior=c.get_material(0)
            mesh.set_material(0,prior)
            require(c.set_static_mesh(mesh),key+' replacement')
        mesh=c.get_editor_property('static_mesh')
        require(mesh.get_path_name().startswith('/Game/MoonPort/DawnK/Assets/'+key+'/'),key+' wrong level')
        require(mesh.get_num_triangles(0)==spec['triangles']==fl.EXPECTED[key][0] and mesh.get_num_tex_coords(0)>0,key+' geometry')
        box=mesh.get_bounding_box()
        for actual,expected in zip((box.min,box.max),v4.converted_bounds(spec['bounds'],v4.WORLD_BASIS)):
            require(v4.close((actual.x,actual.y,actual.z),expected,.1),key+' axes')

def scoped_hidden(actors,label):
    a,=[x for x in actors.get_all_level_actors() if x.get_actor_label()==label]
    require(a.get_level().get_path_name().split('.')[0]==LEVEL and a.get_editor_property('hidden'),label)
    return a

def wind_code():
    import asset_wind_native as fl7
    return """float2 RootXYCm=float2(D0,D1);
float HeightAboveRootCm=WorldCm.z-D2, PlantHeightCm=D3;
float2 WindDirectionXY=float2(.8,.6);
float LocalPhase=D4,Stiffness=.79,GustMultiplier=1.;
"""+fl7.shader().replace('float3(d*dx,dz)','float3(d*float2(1,-1)*dx,dz)')

# World-space metres. Three inherited pine clumps with positive minimum gaps
# on the actual triangle surface. Set absolute Z to make repeat checks idempotent.
ROOTS=((-24.443,45.681,5.604204,5.56330),
       (-10.817,26.248,4.100679,4.05531),
       (-29.856,8.798,1.879114,1.85535))

def ground_pines(u,actor,verify=False):
    batch,=actor('FLV4_SM_FL_08_CC0_PineTree_4').get_components_by_class(u.HierarchicalInstancedStaticMeshComponent)
    hits=0
    for i in range(batch.get_instance_count()):
        tx=batch.get_instance_transform(i,True)
        loc=u.MathLibrary.transform_location(tx,u.Vector(0,0,0))
        for x,y,z,final in ROOTS:
            if math.hypot(loc.x-x*100,loc.y+y*100)>.1:continue
            require(abs(loc.z-(final if verify else z)*100)<.1,'Pine datum')
            if not verify:
                tx.set_editor_property('translation',u.Vector(loc.x,loc.y,final*100))
                require(batch.update_instance_transform(i,tx,True,True,True),'Pine reseat')
            hits+=1
    require(hits==len(ROOTS),'Pine inventory')
