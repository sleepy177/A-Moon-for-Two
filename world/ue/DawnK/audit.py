"""Independent root and model checks on K terrain. Run with scipy and matplotlib outside UE."""
import numpy as np,json,hashlib,sys
from pathlib import Path
from matplotlib.tri import Triangulation,LinearTriInterpolator
root=Path.cwd()
sys.path[:0]=[str(root),str(root/'Tests')]
from GardenPrototypes import xyz,unpack_glb,access
from creek_source import Plantation
import dawn_ground_data as ground
o=root/'ArtSource/DawnK'
terrain=np.load(o/'Inside.npz')
v=terrain['v']
z=LinearTriInterpolator(Triangulation(*v[:,:2].T,terrain['t']),v[:,2])
def prototypes(path):
    d,b=unpack_glb(path.read_bytes())
    return {n['name']:np.vstack([xyz(access(d,b,p['attributes']['POSITION']))for p in d['meshes'][n['mesh']]['primitives']])for n in d['nodes']}
models=prototypes(root/'ArtSource/V4/FirstLight_StaticMeshes.glb')
for k in ground.LIST:models[k]=next(iter(prototypes(ground.TRANSFER/('SM_Dawn_'+k+'_LOD0.glb')).values()))
def check(groups):
    rows=[]
    for k,poses in groups.items():
        if k not in models:continue
        points=models[k]
        for i in range(0,len(poses),36):
            batch=np.asarray(poses[i:i+36])
            vs=points@batch[:,:3,:3].transpose(0,2,1)+batch[:,None,:3,3]
            h=z(*vs[:,:,:2].T).T
            gap=vs[:,:,2]-h
            for m,lo,hi in zip(batch,gap.min(1),gap.max(1)):
                rows.append([k,*m[:3,3].tolist(),None if np.ma.is_masked(lo) else float(lo),None if np.ma.is_masked(hi) else float(hi)])
    bad=[r for r in rows if r[-2] is None or r[-2]>.005 or r[-1]<0]
    return dict(checked=len(rows),outside_or_detached_or_buried=bad)
plants=Plantation(root)
existing={k:[r['blender_world_m'] for r in rows]for k,rows in plants.four[0].items()if 5<=int(k[6:8])<=9 or int(k[6:8])>=16}
report=dict(added=check(json.loads((o/'growth.json').read_bytes())),trees_rocks=check(existing),
            road=check({k:m for k,m in json.loads(Path('Understory.json').read_bytes())['instances'].items() if 'modelShape' in k}))
from garden_k import ROOTS
for x,y,before,after in ROOTS:
    row,=[m for m in existing['SM_FL_08_CC0_PineTree_4'] if np.linalg.norm(np.asarray(m)[:3,3]-[x,y,before])<.001]
    row[2][3]=after
report['trees_rocks_K']=check(existing)
assert not report['trees_rocks_K']['outside_or_detached_or_buried']
rays=np.load(o/'Rays.npy')
ys,l,r=np.loadtxt(o/'physical.csv',delimiter=',').T
x=np.arange(128)*.125-7.9375;y=82-(np.arange(1024)+.5)*.125
wet=(x>np.interp(y,ys,l)[:,None])&(x<np.interp(y,ys,r)[:,None])&((y>=ys[0])&(y<=ys[-1]))[:,None]
assert np.array_equal(wet,rays[:,:,0]>rays[:,:,1])
assert hashlib.sha256((o/'physical.csv').read_bytes()).hexdigest() in Path('Source/MoonGarden/GardenKShore.h').read_text()
report['shore']=dict(samples=wet.size,wet=int(wet.sum()),rows=len(ys),mismatches=0)
Path('SurveyK/ContactAudit.json').write_text(json.dumps(report,indent=2))
for k in ('added','trees_rocks','road'):print(k,report[k]['checked'],len(report[k]['outside_or_detached_or_buried']))
assert not report['added']['outside_or_detached_or_buried']
