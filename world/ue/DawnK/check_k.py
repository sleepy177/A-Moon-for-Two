"""Use the project's existing HLSL compiler harness on exact K expression bodies."""
from pathlib import Path
import sys
p=Path(sys.argv[1]);path=p/'Tests/DawnExpressions.py'
s=path.read_text()
from water_units import water_units, grass_units
units=water_units(p,p/'Shaders/Wave.usf')+grass_units(p)
sys.path.insert(0,str(p.resolve()))
import garden_k as garden
for key,code in [('StoneK',garden.STONE),('CloudK',garden.CLOUD),('WindK',garden.wind_code())]:
    vertex=key in ('CloudK','WindK')
    extra='float3 part(float3 Pos,float3 WorldCm,float3 Leaf,float3 Ground,float Seconds,float Seed,float TimeSeconds,float D0,float D1,float D2,float D3,float D4){float Bank=D0;'
    main='float4 main(float4 q:POSITION):'+('SV_POSITION' if vertex else 'SV_TARGET')+'{return float4(part(q.xyz,q.xyz,q.xyz,q.xyz,q.w,q.w,q.w,q.x,q.y,q.z,q.w,q.x),1);}'
    units.append((key,0 if vertex else 1,extra+code+'}'+main))
s=s.replace('    def units():','    def units():\n        yield from '+repr(units))
exec(compile(s,str(path),'exec'),{'__file__':str(path),'__name__':'__main__'})
