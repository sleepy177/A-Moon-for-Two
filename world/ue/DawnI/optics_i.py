"""Extend the existing FL13 translucent material in the I copy only."""
def install(u,root,dest,actors,load):
    import river_material as river,dawn_palette,dawn_lighting as lights
    from asset_rill_fl13_native import WATER
    edit=u.MaterialEditingLibrary
    mat=u.AssetToolsHelpers.get_asset_tools().create_asset('M_DawnI_Current',dest,u.Material,u.MaterialFactoryNew())
    def node(cls,x,y):return edit.create_material_expression(mat,cls,x,y)
    def link(a,b,pin='',output=''):
        if not edit.connect_material_expressions(a,output,b,pin):raise RuntimeError(pin)
    def texture(key,i):
        tex=load(root/'ArtSource/DawnI'/(key+'.png'),u.Texture2D)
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
    eye=node(u.MaterialExpressionCameraVectorWS,-900,2100)
    uv='float2 uv=saturate((XY+float2(800,8200))/float2(1600,12800));\n'
    args=[('XY',xy,''),('Atlas',data,''),('ClockSec',time,'')]
    extra=[]
    for i,key in enumerate(('RippleA','RippleB','WakeBoat','Heading')):
        e=node(u.MaterialExpressionVectorParameter,-900,2300+180*i)
        e.set_editor_property('parameter_name',u.Name(key))
        extra.append((key,e,''))
    ripple=river.custom(u,mat,uv+"""
float4 h=Texture2DSample(Atlas,AtlasSampler,uv);
float2 P=XY*.01;
float2 A=P-RippleA.xy,B=P-RippleB.xy,D=P-WakeBoat.xy;
float2 r=float2(length(A),length(B));
float2 s=sin(18*r-ClockSec*9)*saturate(1-r*.72)*float2(RippleA.z,RippleB.z);
float along=-dot(D,Heading.xy);
float side=dot(D,float2(-Heading.y,Heading.x));
float trail=WakeBoat.z*saturate(along*3)*saturate(1-along*.2)*saturate(1-abs(abs(side)-along*.38)*3);
float2 grad=s.x*A/(r.x+.05)+s.y*B/(r.y+.05)+trail*float2(-Heading.y,Heading.x)*sign(side);
return normalize(N+float3(grad*.13*saturate(h.b*16),0));
""",args+extra+[('N',norm,'')],-100,1500)
    fres=river.custom(u,mat,"float2 rg=Texture2DSampleLevel(LUT,LUTSampler,float2((.5+1023*saturate(dot(Eye,N)))/1024,.5),0).rg;return dot(rg,float2(256,1)/257.0);",
        [('N',ripple,''),('Eye',eye,''),('LUT',lut,'')],120,1600,True)
    colour=river.custom(u,mat,uv+"""
float4 h=Texture2DSample(Atlas,AtlasSampler,uv);
float d=h.b*8;
float2 flow=h.rg*2-1;
float3 flux=Texture2DSample(Caustic,CausticSampler,XY*.0025-flow*ClockSec*.06).rgb;
float ca=lerp(lerp(flux.r,flux.g,saturate((d-.25)/.6)),flux.b,saturate((d-.85)/1.55));
float3 tint=WaterRGB*exp(-d*float3(.29,.081,.046));
tint+=float3(.07,.10,.075)*ca*exp(-d*.56)*(1-F);
tint+=float3(.14,.18,.16)*(1-smoothstep(.01,.075,h.a))*smoothstep(.01,.08,d);
return lerp(tint,float3(.32,.46,.56),F*.65);
""",args+[('Caustic',focus,''),('WaterRGB',base,''),('F',fres,'')],340,1300)
    opacity=river.custom(u,mat,uv+"""
float d=Texture2DSample(Atlas,AtlasSampler,uv).b*8;
return lerp(.16+.55*(1-exp(-.77*d)),.9,F);
""",[('XY',xy,''),('Atlas',data,''),('F',fres,'')],340,1700,True)
    for expr,(_,prop) in zip((colour,ripple,opacity,refract),pins):
        if not edit.connect_material_property(expr,'',prop):raise RuntimeError(str(prop))
    if edit.recompile_material(mat):raise RuntimeError('Water shader')
    for key,c,m in lights.flow_actors(u,actors.get_all_level_actors()):
        if m==WATER:c.set_material(0,mat)
    cls=u.load_class(None,'/Script/MoonGarden.DawnWake')
    if not cls:raise RuntimeError('Rebuild MoonGardenEditor first')
    actors.spawn_actor_from_class(cls,u.Vector(0,0,0)).set_actor_label('DawnWake')
    return mat
