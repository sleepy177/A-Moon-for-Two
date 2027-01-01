"""Extend the existing FL13 translucent material in the K copy only."""
def install(u,root,dest,actors,load,wet):
    import river_material as river,dawn_palette,garden_k as lights
    from asset_rill_fl13_native import WATER
    edit=u.MaterialEditingLibrary
    mat=u.AssetToolsHelpers.get_asset_tools().create_asset('M_DawnK_Current',dest,u.Material,u.MaterialFactoryNew())
    def node(cls,x,y):return edit.create_material_expression(mat,cls,x,y)
    def link(a,b,pin='',output=''):
        if not edit.connect_material_expressions(a,output,b,pin):raise RuntimeError(pin)
    def texture(key,i):
        tex=load(root/'ArtSource/DawnK'/(key+'.png'),u.Texture2D)
        tex.set_editor_property('srgb',False)
        tex.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_EDITOR_ICON)
        if key!='Focus':
            for axis in ('address_x','address_y'):tex.set_editor_property(axis,u.TextureAddress.TA_CLAMP)
        expr=node(u.MaterialExpressionTextureObject,-1200,1200+i*180)
        expr.set_editor_property('texture',tex)
        expr.set_editor_property('sampler_type',u.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
        return expr
    tex,unused=lights.current(u,root)
    xy,wave=river.long_wave(u,tex,node,link)
    pins=river.water(u,mat,tex,xy,wave,node,link,base_code=dawn_palette.current_code())
    base,norm,alpha,refract=[e for e,k in pins]
    data,focus,lut=[texture(k,i) for i,k in enumerate(('Hydro','Focus','Interface'))]
    time=node(u.MaterialExpressionTime,-900,1900)
    # Whole cycles for both wave bands and both advection windows.
    time.set_editor_property('override_period',True)
    time.set_editor_property('period',64.)
    eye=node(u.MaterialExpressionCameraVectorWS,-900,2100)
    uv='float2 uv=saturate((XY+float2(800,8200))/float2(1600,12800));\n'
    args=[('XY',xy,''),('Atlas',data,''),('ClockSec',time,'')]
    import bed_k as bed
    extra=bed.install(u,root,actors,mat,wet,edit,river,node,link,xy,data,focus)
    ripple=river.custom(u,mat,uv+"""
float4 h=Texture2DSample(Atlas,AtlasSampler,uv);
float2 e=float2(1./128,1./1024);
float2 sx=float2(e.x,0),sy=float2(0,e.y);
float2 grad=float2(Texture2DSampleLevel(LocalTex,LocalTexSampler,uv+sx,0).r-Texture2DSampleLevel(LocalTex,LocalTexSampler,uv-sx,0).r,
Texture2DSampleLevel(LocalTex,LocalTexSampler,uv+sy,0).r-Texture2DSampleLevel(LocalTex,LocalTexSampler,uv-sy,0).r);
// The baked tangent steers slopes. Spatially varying frequencies multiplied
// by absolute time would eventually alias even between adjacent pixels.
float2 stream=normalize(h.rg*2-1);
float2 side=float2(-stream.y,stream.x);
float2 p=XY*.01;
float depth=h.b*8;
float2 phase=float2(p.y,p.y*.8-p.x*.6)*float2(8.4,16.8);
phase+=float2(1.2,-.8)*stream.x+.55*saturate(depth*2);
float2 packet=cos(phase-6.28318530718*(ClockSec/64.)*float2(123,191));
float2 slope=.024*packet.x*stream+.013*packet.y*(stream*.8+side*.6);
float blend=smoothstep(.025,.24,depth);
return normalize(float3(N.xy*.33-blend*(slope+grad*Active*4),1));
""",args+extra+[('N',norm,'')],-100,1500)
    fres=river.custom(u,mat,"float2 rg=Texture2DSampleLevel(LUT,LUTSampler,float2((.5+1023*saturate(dot(Eye,N)))/1024,.5),0).rg;return dot(rg,float2(256,1)/257.0);",
        [('N',ripple,''),('Eye',eye,''),('LUT',lut,'')],120,1600,True)
    colour=river.custom(u,mat,uv+"""
float4 h=Texture2DSample(Atlas,AtlasSampler,uv);
float d=h.b*8;
float2 flow=h.rg*2-1;
// Alternate two four-second windows at zero weight on each wrap.
float2 windowPhase=frac(ClockSec*.25+float2(0,.5));
float2 origin=XY*.0025;
float3 first=Texture2DSample(Caustic,CausticSampler,origin-flow*.24*windowPhase.x).rgb;
float3 second=Texture2DSample(Caustic,CausticSampler,origin-flow*.24*windowPhase.y).rgb;
float3 flux=lerp(first,second,smoothstep(0,.5,abs(windowPhase.x-.5)));
float ca=lerp(lerp(flux.r,flux.g,saturate((d-.25)/.6)),flux.b,saturate((d-.85)/1.55));
float3 tint=lerp(float3(.099,.385,.315),float3(.018,.091,.188),1-exp(-d*.69));
tint=lerp(tint,WaterRGB,.16);
float rapid=1-smoothstep(30,100,abs(XY.y+2980));
float aeration=rapid*smoothstep(.31,.79,ca)*smoothstep(.05,.29,d);
tint=lerp(tint,float3(.69,.82,.81),aeration*.63);
tint+=float3(.07,.10,.075)*ca*exp(-d*.56)*(1-F);
tint+=float3(.14,.18,.16)*(1-smoothstep(.01,.075,h.a))*smoothstep(.01,.08,d);
return lerp(tint,float3(.32,.46,.56),F*.65);
""",args+[('Caustic',focus,''),('WaterRGB',base,''),('F',fres,'')],340,1300)
    opacity=river.custom(u,mat,uv+"""
float d=Texture2DSample(Atlas,AtlasSampler,uv).b*8;
return smoothstep(0,.06,d)*lerp(.085+.68*(1-exp(-.61*d)),.91,F);
""",[('XY',xy,''),('Atlas',data,''),('F',fres,'')],340,1700,True)
    refract=river.custom(u,mat,uv+"""
float d=8*Texture2DSample(Atlas,AtlasSampler,uv).b;
return 1+.028*(1-exp(-d/max(.25,dot(N,Eye))));
""",[('XY',xy,''),('Atlas',data,''),('N',ripple,''),('Eye',eye,'')],300,2050,True)
    for expr,(_,prop) in zip((colour,ripple,opacity,refract),pins):
        if not edit.connect_material_property(expr,'',prop):raise RuntimeError(str(prop))
    rough=node(u.MaterialExpressionConstant,-220,2420)
    rough.set_editor_property('r',.145)
    if not edit.connect_material_property(rough,'',u.MaterialProperty.MP_ROUGHNESS):raise RuntimeError('Water roughness')
    if edit.recompile_material(mat):raise RuntimeError('Water shader')
    for key,c,m in lights.flow_actors(u,actors.get_all_level_actors()):
        if m==WATER:c.set_material(0,mat)
    hull,=[a for a in actors.get_all_level_actors() if a.actor_has_tag(u.Name('SailVisibleSolid'))]
    hull.set_editor_property('tags',list(hull.tags)+[u.Name('DawnBoat')])
    cls=u.load_class(None,'/Script/MoonGarden.DawnWake')
    if not cls:raise RuntimeError('Rebuild MoonGardenEditor first')
    actors.spawn_actor_from_class(cls,u.Vector(0,0,0)).set_actor_label('DawnWake')
    return mat
