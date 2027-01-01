"""Shared dynamic wave texture, projected on the actual opaque creek bed."""
def install(u,root,actors,mat,wet,edit,river,node,link,xy,data,focus):
    def resources(create):
        obj=create(u.MaterialExpressionTextureObjectParameter,-980,2570)
        obj.set_editor_property('parameter_name',u.Name('LocalWave'))
        obj.set_editor_property('texture',wet)
        obj.set_editor_property('sampler_type',u.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
        active=create(u.MaterialExpressionScalarParameter,-980,2770)
        active.set_editor_property('parameter_name',u.Name('ActiveWave'))
        return [('LocalTex',obj,''),('Active',active,'')]
    args=resources(node)
    # The imported terrain material feeds its vertex palette and moss into a new
    # opaque material. Never edit the shared F mesh or any of its source slots.
    m=u.AssetToolsHelpers.get_asset_tools().create_asset('M_BedK','/Game/MoonPort/DawnK',u.Material,u.MaterialFactoryNew())
    def create(cls,x,y):return edit.create_material_expression(m,cls,x,y)
    def obj(t,y,linear=True):
        e=create(u.MaterialExpressionTextureObject,-1250,y)
        e.set_editor_property('texture',t)
        if linear:e.set_editor_property('sampler_type',u.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
        return e
    moss=u.EditorAssetLibrary.load_asset('/Game/MoonPort/Rebuild01/CreekV4/T_MeadowMoss_BCR')
    if not moss:raise RuntimeError('F creek moss missing')
    vertex=create(u.MaterialExpressionVertexColor,-1250,420)
    bed_time=create(u.MaterialExpressionTime,-1300,1420)
    bed_time.set_editor_property('override_period',True)
    bed_time.set_editor_property('period',64.)
    pins=resources(create)+[('PositionCm',create(u.MaterialExpressionWorldPosition,-1300,200),''),
          ('Albedo',vertex,'RGB'),
          ('Atlas',obj(data.get_editor_property('texture'),620),''),
          ('FluxMap',obj(focus.get_editor_property('texture'),820),''),
          ('GroundTex',obj(moss,1020,False),''),('DampMap',obj(wet,1220),''),
          ('Alpha',vertex,'A'),('ClockSec',bed_time,''),('ViewCm',create(u.MaterialExpressionCameraPositionWS,-1250,1590),'')]
    base=river.custom(u,m,BED,pins,-240,20)
    rough=river.custom(u,m,ROUGH,[pins[2],pins[7]],-220,580,True)
    if not edit.connect_material_property(base,'',u.MaterialProperty.MP_BASE_COLOR) or not edit.connect_material_property(rough,'',u.MaterialProperty.MP_ROUGHNESS):raise RuntimeError('bed graph')
    if edit.recompile_material(m):raise RuntimeError('bed compile')
    meadow,=[a for a in actors.get_all_level_actors() if a.actor_has_tag(u.Name('Meadow'))]
    meadow.static_mesh_component.set_material(0,m)
    return args
ROUGH="""
float2 uv=(PositionCm.xy+float2(800,8200))/float2(1600,12800);
float wetness=Texture2DSample(DampMap,DampMapSampler,saturate(uv)).r;
float2 edge=min(uv,1-uv)*float2(128,1024);
return lerp(.87,.32,wetness*saturate(min(edge.x,edge.y)));
"""
BED="""
float2 xy=PositionCm.xy;
float2 uv=saturate((xy+float2(800,8200))/float2(1600,12800));
float4 h=Texture2DSample(Atlas,AtlasSampler,uv);
float wetness=Texture2DSample(DampMap,DampMapSampler,uv).r;
float3 moss=Texture2DSample(GroundTex,GroundTexSampler,xy*float2(1,-1)/210).rgb;
float2 edge=min(uv,1-uv)*float2(128,1024);
float mask=saturate(min(edge.x,edge.y));
float rim=smoothstep(0,550,min(6400-abs(xy.x),8000-abs(xy.y+3200)));
float3 soil=Albedo*lerp(float3(1,1,1),moss,.13*Alpha*rim)*lerp(1,.67,wetness*mask);
float d=h.b*8*mask;
float strand=wetness*mask;
float3 silt=lerp(float3(.155,.128,.081),float3(.42,.333,.21),saturate(moss.g*2.6));
soil=lerp(soil,silt,.61*smoothstep(.01,.23,d));
soil=lerp(soil,float3(.085,.159,.079),strand*.39*(1-smoothstep(.02,.18,d)));
float nearWeight=1-smoothstep(1750,3200,length(PositionCm-ViewCm));
[branch] if(d<.005||nearWeight<=0)return soil*exp(-d*float3(.24,.09,.04));
float2 stepUV=float2(1.0/128,1.0/1024);
float l=Texture2DSampleLevel(LocalTex,LocalTexSampler,uv-stepUV.xy*float2(1,0),0).r;
float r=Texture2DSampleLevel(LocalTex,LocalTexSampler,uv+stepUV.xy*float2(1,0),0).r;
float t=Texture2DSampleLevel(LocalTex,LocalTexSampler,uv-float2(0,stepUV.y),0).r;
float b=Texture2DSampleLevel(LocalTex,LocalTexSampler,uv+float2(0,stepUV.y),0).r;
float2 slope=Active*float2(r-l,b-t)*4;
float3 BedNormal=normalize(float3(-slope,1));
float3 ray=refract(normalize(float3(-.468,-.845,-.259)),BedNormal,1./1.333);
float2 src=xy*.01+d*ray.xy/min(-.03,ray.z);
// Focus already contains refracted flux. Avoid screen derivatives in
// divergent shoreline quads. Only the local wave displacement is dynamic.
float2 flow=h.rg*2-1;
float2 windowPhase=frac(ClockSec*.25+float2(0,.5));
float3 first=Texture2DSampleLevel(FluxMap,FluxMapSampler,src*.25-flow*.24*windowPhase.x,0).rgb;
float3 second=Texture2DSampleLevel(FluxMap,FluxMapSampler,src*.25-flow*.24*windowPhase.y,0).rgb;
float3 layers=lerp(first,second,smoothstep(0,.5,abs(windowPhase.x-.5)));
float light=lerp(lerp(layers.r,layers.g,saturate((d-.25)/.60)),layers.b,saturate((d-.85)/1.55));
return soil*exp(-d*float3(.24,.09,.04))*(1+min(2.4,light*4)*nearWeight*.63*smoothstep(.005,.16,d));
"""
