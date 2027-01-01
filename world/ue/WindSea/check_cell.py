"""Offline source checks in a private Garden project. Does not import Unreal."""
import sys
import numpy as np
import json
from itertools import permutations,product
from build_west import inputs,ROOT,v4,matrix,SURFACE
from pathlib import Path
sys.path.insert(0,str(ROOT/'ToolsDawnK'))
from test_current import compile_hlsl

records,plan,sigs=inputs()
bounds={r['mesh']:sigs[r['mesh']][0] for r in plan['roots']}
far,=v4.glb_signatures(ROOT/'ArtSource/V4'/(v4.FAR+'.glb')).values()
bounds[v4.FAR]=far[0]
count=0
for order in permutations(range(3)):
    for signs in product([-1,1],repeat=3):
        basis=tuple(zip(order,signs))
        if np.linalg.det(np.eye(3)[list(order)]*np.array(signs)[:,None])>0:
            continue
        boxes={k:v4.converted_bounds(a,basis) for k,a in bounds.items()}
        assert v4.calibrate(bounds,boxes)==basis
        for row in plan['roots']:
            p,_,_=v4.pose(matrix(row),basis)
            assert v4.close(p,[100*x for x in row['xyz']],1e-5)
        count+=1
assert count==24
print('Axis transforms',count,'roots each',len(plan['roots']))
compile_hlsl([('WindSeaSurface',1,'''#define Texture2DSample(T,S,U) T.Sample(S,U)
Texture2D Grain;SamplerState GrainSampler;
float3 main(float3 P:TEXCOORD0,float3 Base:TEXCOORD1):SV_TARGET {
'''+SURFACE+'}')])

for name,folder in [('Wide','DawnK'),('West','WindSea')]:
    d=np.load(ROOT/'ArtSource'/folder/(name+'.npz'))
    v,t=d['v'],d['t']
    edges=np.stack((t,np.roll(t,-1,axis=1)),axis=2).reshape(-1,2)
    a,b=np.sort(edges,axis=1).T
    ids=a.astype(np.int64)*len(v)+b
    idx,counts=np.unique(ids,return_counts=True)
    assert counts.max()==2
    boundary=idx[counts==1]
    deg=np.bincount(np.r_[boundary//len(v),boundary%len(v)])
    assert np.all((deg==2)|(deg==0))
    assert len(v)-len(idx)+len(t)==(0 if name=='Wide' else 1)
    print(name,len(t),'faces, boundary edges',len(boundary))
