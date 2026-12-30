"""Blender 4.3.2 source rays. Use the real split bridge, never infer a hole from soil alone."""
import sys,json
from pathlib import Path
import numpy as np
root,cache,report=map(Path,sys.argv[sys.argv.index('--')+1:][:3])
sys.path[:0]=[str(root/'Tests'),str(root)]
import ChapterSurfaces as cs
from DawnSceneGeometry import glb
art=root/'ArtSource'
soil,=cs.read_mesh(art/'CreekV4/SM_G421_GuardedMeadow.fbx')
trees=[cs.tree_for([(soil,(0,0,0),False)]),cs.trees['Bridge'],cs.trees['WalkablePad']]
def hit(x,y,z):
    return [p.z for t in trees if (p:=t.ray_cast((x,y,z+.15),(0,0,-1),2)[0]) is not None]
src=np.load(cache/'actual.npz')
old=src['road_v'].reshape(323,8,3)
heights=[z-max(hit(x,y,z)) for x,y,z in old[:,4:].reshape(-1,3)]
plan=json.loads((root/'Understory.json').read_bytes())
models=dict(glb(art/'V4/FirstLight_StaticMeshes.glb'))
grounded=0
limits=[]
for key,rows in plan['instances'].items():
    v,t=models[key]
    for m in np.array(rows):
        q=v@m[:3,:3].T+m[:3,3]
        # Test every stone vertex and every near-root vertex, including the dry bank.
        stone=int(key[6:8])>=18
        if not stone:q=q[v[:,2]<v[:,2].min()+.025]
        delta=[float(z-max(hit(x,y,z))) for x,y,z in q]
        if min(delta)>=0 or (stone and (max(delta)<.015 or max(delta)>.046)):
            raise RuntimeError((key,m,min(delta),max(delta)))
        if stone:limits.append([min(delta),max(delta)])
        grounded+=1
result=dict(old_top_corner_queries=len(heights),old_top_vs_support_cm=[float(min(heights)*100),float(max(heights)*100)],
            new_contact_instances=grounded,stone_min_max_cm=(100*np.array([np.min(limits),np.max(limits)])).tolist(),
            bridge_edge_95=[hit(*p) for p in old[95,4:]],native=False)
print(result)
report.write_text(json.dumps(result,indent=2))
