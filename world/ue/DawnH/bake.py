"""Author in metres, x east/y north. F + G2 are read only. Run outside Unreal."""
import sys, json, math
from pathlib import Path
from collections import Counter, defaultdict
import numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import distance_transform_edt
from shapely.geometry import MultiPoint

root, cache, target = map(lambda x: Path(x).resolve(), sys.argv[1:])
sys.path[:0] = [str(root/'Tests'), str(root)]
from MeadowField import Ground, sample, need, STEP, sha
from GardenPrototypes import unpack_glb, access, xyz
import dawn_ground_data as data

g = Ground(cache/'actual.npz', cache/'field.so')
field = dict(np.load(cache/'field.npz'))
flags = field['flags']
# Pads and original paving are allowed on the old path, never use the underlying
# terrain as a replacement for the bridge, sail, walk supports or mechanics.
obstacle = distance_transform_edt((flags & 62)==0)*STEP
rng = np.random.default_rng(471203)
v4 = root/'ArtSource/V4/FirstLight_StaticMeshes.glb'
doc, buf = unpack_glb(v4.read_bytes())
names = {int(o['name'][6:8]):o['name'] for o in doc['nodes']}
verts = {m['name']:np.vstack([xyz(access(doc,buf,p['attributes']['POSITION']))
         for p in m['primitives']]) for m in doc['meshes']}
batches = defaultdict(list)
def frame(p, n, angle, scale):
    a = np.array([math.cos(angle),math.sin(angle),0.])
    a[2] = -a.dot(n)/n[2]
    a /= np.linalg.norm(a)
    mat = np.eye(4)
    mat[:3,:3] = np.column_stack((a,np.cross(n,a),n))*scale
    mat[:3,3] = p
    return mat

def scatter():
    # G2 is the actual species/height/wind mask. Reuse root sites, keep existing
    # V4 and V5. Reserve entire flower/understory footprint around hard exclusions.
    beds = np.vstack([rows for _,rows in data.beds()])
    xy = beds[:,:2]
    damp = sample(field['wet'],xy)
    sky = sample(field['canopy'],xy)
    broad,patch,fine,_ = [sample(a,xy) for a in field['noise']]
    route = sample(field['route'],xy)
    clearance = sample(field['clearance'],xy)
    river = (damp<2.6) & (sky<.55)
    shade = sky>.27
    bloom = .47*patch+.32*fine+.21*broad
    prob = np.where(river,.20,np.where(shade,.09,.006+.48*np.clip((bloom-.50)*3,0,1)**2))
    take = ((rng.random(len(xy))<prob) & (clearance>.61) & (route>1.47) &
            (route<21) & (beds[:,1]<79) & (beds[:,2]>-1.4))
    sites = np.flatnonzero(take)
    rng.shuffle(sites)
    tree = cKDTree(xy)
    blocked = np.zeros(len(beds),bool)
    for i in sites:
        if blocked[i]:continue
        k = 11 if river[i] else 10 if shade[i] else 1
        key = names[k]
        z,*n = g.project(xy[i:i+1])[0]
        if n[2]<.924:continue
        width = rng.uniform(.38,.68) if k!=1 else rng.uniform(.44,.79)
        size = width*rng.uniform(.77,1.27)
        m = frame([*xy[i],z],n,rng.uniform(-math.pi,math.pi),[width,width,size])
        v = verts[key]@m[:3,:3].T + m[:3,3]
        low = v[verts[key][:,2] < verts[key][:,2].min()+.025]
        depth = g.project(low[:,:2])[:,0]-low[:,2]
        if np.ptp(depth)>.075:continue
        m[2,3]+=depth.min()-.013
        if sample(field['clearance'],v[:,:2]).min()<.12:continue
        batches[key].append(m.tolist())
        blocked[tree.query_ball_point(xy[i],.33 if k==1 else .67)]=True

def paving():
    old = g.bake['road_v'].reshape(323,8,3)
    need(np.allclose(np.ptp(old[:,:,2],axis=1),.085,atol=1e-5),'paving source')
    centers = old.mean(axis=1)[:,:2]
    top = old[:,:,2].max(axis=1)
    prior = top[:,None]-g.project(old[:,:4,:2])[:,:,0]
    roots = cKDTree(np.vstack([np.asarray(r)[:,:2] for _,r in data.beds()]))
    used = defaultdict(list)
    misses, offsets, embed, relief = Counter(), [], [], []
    for i,xy in enumerate(centers):
        # Local tangent from neighbouring stones, ignoring gaps between paths.
        delta = centers[max(0,i-1):i+2]-xy
        delta = delta[(np.linalg.norm(delta,axis=1)<1.65)]
        d = delta[-1]-delta[0]
        angle = math.atan2(d[1],d[0])
        reason='gap'
        for trial in range(10):
            key = names[int(rng.choice([18,19,20]))]
            raw = verts[key]
            p = xy + rng.uniform(-.082,.082,2)
            z,*n = g.project(p[None,:])[0]
            if n[2]<.94 or abs(z-top[i])>.095:
                reason='grade'
                continue
            length = rng.uniform(.62,.88)*(1-trial*.045)
            width = rng.uniform(.40,.64)*(1-trial*.029)
            m = frame([*p,z],n,angle+rng.uniform(-.26,.26),
                      np.array([length,width,.080])/np.ptp(raw,axis=0))
            m[:3,3]-=m[:3,:3]@((raw.max(0)+raw.min(0))/2)
            points = raw@m[:3,:3].T+m[:3,3]
            if sample(obstacle,points[:,:2]).min()<.06 or roots.query(p)[0]<length*.44:
                reason='protected'
                continue
            hull = MultiPoint(points[:,:2]).convex_hull.buffer(.009)
            cell = np.floor(p).astype(int)
            if any(hull.intersects(q) for a in (-1,0,1) for b in (-1,0,1)
                   for q in used[cell[0]+a,cell[1]+b]):
                reason='spacing'
                continue
            gap = points[:,2]-g.project(points[:,:2])[:,0]
            lift = rng.uniform(.018,.029)-gap.max()
            if not -.081<gap.min()+lift<-.02:
                reason='rough'
                continue
            m[2,3]+=lift
            used[tuple(cell)].append(hull)
            relief.append(gap.max()+lift)
            embed.append(-gap.min()-lift)
            offsets.append(i)
            batches[key].append(m.tolist())
            break
        else:misses[reason]+=1
    need(len(offsets)>230,'too few readable stepping stones')
    return dict(original=len(old),old_corner_relief_cm=[float(prior.min()*100),float(prior.max()*100)],
                replaced=len(offsets),gaps=dict(misses),source_indices=offsets,
                embed_cm=[min(embed)*100,max(embed)*100],relief_cm=[min(relief)*100,max(relief)*100])

road=paving()
scatter()
pins=json.loads(str(g.bake['source_sha']))
for f in [v4,data.TRANSFER/'catalog.json',data.BEDS/'Planting.json',
          root/'ArtSource/TowerGrowth/Contact.json',root/'dawn_ground_data.py']:
    pins[f.relative_to(root).as_posix()]=sha(f)
result=dict(seed=471203,source=pins,road=road,instances=batches)
print({k:len(v) for k,v in batches.items()}, {k:v for k,v in road.items() if k!='source_indices'})
target.write_text(json.dumps(result,allow_nan=False,separators=(',',':')))
