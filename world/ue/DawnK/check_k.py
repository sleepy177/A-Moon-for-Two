"""Use the project's existing HLSL compiler harness on exact J expression bodies."""
from pathlib import Path
import sys,ast
p=Path(sys.argv[1]);path=p/'Tests/DawnExpressions.py'
s=path.read_text()
tree=ast.parse((p/'optics_k.py').read_text())
uv=next(ast.literal_eval(x.value) for x in ast.walk(tree) if isinstance(x,ast.Assign) and getattr(x.targets[0],'id',None)=='uv')
header="""#define Texture2DSample(T,S,U) T.Sample(S,U)
#define Texture2DSampleLevel(T,S,U,L) T.SampleLevel(S,U,L)
Texture2D LocalTex,FluxMap,GroundTex,DampMap,Atlas,Caustic,LUT;
SamplerState LocalTexSampler,FluxMapSampler,GroundTexSampler,DampMapSampler,AtlasSampler,CausticSampler,LUTSampler;
float4 main(float4 pos:SV_POSITION,float4 q:TEXCOORD0):SV_TARGET {
float2 XY=pos.xy;float3 Eye=q.xyz,N=q.xyz,Heading=q.xyz,RippleA=q.xyz,RippleB=q.xyz,WakeBoat=q.xyz,WaterRGB=q.xyz;
float Alpha=q.a,Active=q.x;float3 Albedo=q.xyz,PositionCm=q.xyz,ViewCm=q.xyz;float F=q.x,ClockSec=q.w;
"""
units=[]
for x in tree.body[1].body:
 if isinstance(x,ast.Assign) and getattr(x.targets[0],'id',None) in ('colour','ripple','fres','opacity','refract'):
    name=x.targets[0].id;arg=x.value.args[2]
    code=(uv+ast.literal_eval(arg.right)) if isinstance(arg,ast.BinOp) else ast.literal_eval(arg)
    before,end=code.rsplit('return ',1)
    expr='float4('+end.strip()[:-1]+',1)' if name in ('colour','ripple') else '('+end.strip()[:-1]+').xxxx'
    units.append((name,1,header+before+'return '+expr+';}'))
assert len(units)==5
for n in ast.parse((p/'bed_k.py').read_text()).body:
 if isinstance(n,ast.Assign):
    k=n.targets[0].id
    code=ast.literal_eval(n.value)
    typ,call=('float3','float4(part(q,pos),1)') if k=='BED' else ('float','part(q,pos).xxxx')
    top,body=header.split('float4 main')
    unit=top+typ+' part(float4 q,float4 pos){'+body.split('{',1)[1]+code+'}\nfloat4 main(float4 pos:SV_POSITION,float4 q:TEXCOORD0):SV_TARGET{return '+call+';}'
    units.append((k,1,unit))
units.append(('Wave90',2,'#define STANDALONE 1\n'+(p/'Shaders/Wave.usf').read_text().replace('MainCS','main')))
sys.path.insert(0,str(p.resolve()))
import garden_k as garden
for key,code in [('StoneK',garden.STONE),('GrassK',garden.LEAF),('CloudK',garden.CLOUD),('WindK',garden.wind_code())]:
    vertex=key in ('CloudK','WindK')
    extra='float3 part(float3 Pos,float3 WorldCm,float3 Leaf,float3 Ground,float Seconds,float Seed,float TimeSeconds,float D0,float D1,float D2,float D3,float D4){'
    main='float4 main(float4 q:POSITION):'+('SV_POSITION' if vertex else 'SV_TARGET')+'{return float4(part(q.xyz,q.xyz,q.xyz,q.xyz,q.w,q.w,q.w,q.x,q.y,q.z,q.w,q.x),1);}'
    units.append((key,0 if vertex else 1,extra+code+'}'+main))
s=s.replace('    def units():','    def units():\n        yield from '+repr(units))
exec(compile(s,str(path),'exec'),{'__file__':str(path),'__name__':'__main__'})
