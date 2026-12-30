"""Check visual stone/foot offsets on the actual source traces with retained supports."""
import sys, json, csv
from pathlib import Path
import numpy as np
from mathutils.bvhtree import BVHTree
p,d,h,report=map(Path,sys.argv[sys.argv.index('--')+1:][:4])
sys.path[:0]=[str(p/'Tests'),str(p)]
from DawnSceneGeometry import glb,join
import ChapterSurfaces as cs
soil,=cs.read_mesh(p/'ArtSource/CreekV4/SM_G421_GuardedMeadow.fbx')
trees=[cs.tree_for([(soil,(0,0,0),False)]),cs.trees['Bridge'],cs.trees['WalkablePad']]
meshes=dict(glb(p/'ArtSource/V4/FirstLight_StaticMeshes.glb'))
items=[]
for key,rows in json.loads((p/'Understory.json').read_text())['instances'].items():
    if int(key[6:8])>=18:
        v,t=meshes[key]
        items.extend((v@m[:3,:3].T+m[:3,3],t) for m in np.asarray(rows))
trees.append(BVHTree.FromPolygons(*join(items),all_triangles=True))
def check(trace,keys):
    gaps=[]
    edge=[]
    with trace.open() as f,(h/trace.relative_to(d)).open() as other:
        for old,row in zip(csv.DictReader(f),csv.DictReader(other),strict=True):
            if any(old[k]!=row[k] for k in ('run','seat','stage',*keys[:2])):raise ValueError('route drift')
            if old.get('tag',old.get('support'))!='Paving':continue
            x,y,z=[float(row[k])*.01 for k in keys]
            hits=[q.z for tree in trees if (q:=tree.ray_cast((x,-y,z+.25),(0,0,-1),2)[0]) is not None]
            if not hits:raise ValueError(row)
            if z-max(hits)>.05:
                # A capsule can touch the lip of a raised training pad off centre.
                near=trees[2].find_nearest((x,-y,z+.32),.322)
                if near[0] is None or abs(near[3]-.32)>.002:
                    raise RuntimeError(('No support',x,y,z,near))
                edge.append((x,y,z,near[3]))
            gaps.append((z-max(hits))*100)
    return dict(pad_edge_samples=len(edge),unique_pad_edge_contacts=sorted(set(edge)),samples=len(gaps),feet_minus_surface_cm=dict(zip(('min','p50','p95','max'),
        np.percentile(gaps,[0,50,95,100]).tolist())),absolute_over_5cm=int(sum(abs(g)>5 for g in gaps)))
result={'walk':check(d/'all.csv',('x','y','feet_cm'))}
result['pair']=check(d/'paired/pair.csv',('east_cm','south_cm','feet_cm'))
print(result)
report.write_text(json.dumps(result,indent=2))
