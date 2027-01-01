import ast

def water_units(p,wave):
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
    units.append(('Wave90',2,'#define STANDALONE 1\n'+wave.read_text().replace('MainCS','main')))

    bank=next(ast.literal_eval(x.value) for x in ast.parse((p/'garden_k.py').read_text()).body
              if isinstance(x,ast.Assign) and x.targets[0].id=='BANK')
    units.append(('BankK',1,header+'float3 Pos=PositionCm;'+bank.rsplit('return ',1)[0]+'return ('+bank.rsplit('return ',1)[1].strip()[:-1]+').xxxx;}'))
    return units


def grass_units(folder):
    tree = ast.parse((folder/'garden_k.py').read_text())
    source = {n.targets[0].id: ast.literal_eval(n.value) for n in tree.body
              if isinstance(n, ast.Assign) and n.targets[0].id in ('LEAF', 'TURF', 'FADE')}
    result = []
    for name, body in source.items():
        vertex = name != 'LEAF'
        inputs = 'float3 WorldCm=q.xyz,Leaf=q.xyz,Turf=q.xyz,Wind=q.xyz,ViewCm=q.zyx;'
        inputs += 'float Seed=q.w,RootWeight=q.x,Code=q.w,D0=q.x,D1=q.y,D2=q.z,EndCm=q.w;'
        semantic = 'SV_POSITION' if vertex else 'SV_TARGET'
        result.append((name, 0 if vertex else 1,
                       'float3 part(float4 attr){'+inputs.replace("q.","attr.")+body+'}'
                       'float4 main(float4 q:TEXCOORD0):'+semantic+'{return float4(part(q),1);}'))
    assert len(result) == 3
    return result
