"""Bake only additions. All decisions use FL13/guarded mesh coordinates, metres."""
import json,sys
from pathlib import Path
from collections import defaultdict,Counter
import numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import distance_transform_edt
from matplotlib.tri import LinearTriInterpolator,Triangulation
sys.path[:0]=[str(Path.cwd()),str(Path.cwd()/'Tests')]
from MeadowField import sample,STEP
from GardenPrototypes import unpack_glb,xyz,access
import dawn_ground_data as ground
cache=Path(sys.argv[1])
field=dict(np.load(cache/'field.npz'))
src=Path('ArtSource/DawnK')
d=np.load(src/'Inside.npz')
v=d['v']
z=LinearTriInterpolator(Triangulation(*v[:,:2].T,d['t']),v[:,2])
rng=np.random.default_rng(571137)
def geometry(path):
    doc,buf=unpack_glb(path.read_bytes())
    return {o['name']:np.vstack([xyz(access(doc,buf,p['attributes']['POSITION'])) for p in doc['meshes'][o['mesh']]['primitives']]) for o in doc['nodes']}
mesh=geometry(Path('ArtSource/V4/FirstLight_StaticMeshes.glb'))
names={int(k[6:8]):k for k in mesh}
for k in ground.LIST:
    mesh[k]=next(iter(geometry(ground.TRANSFER/('SM_Dawn_'+k+'_LOD0.glb')).values()))
extra=defaultdict(list)
stats=Counter()
def plant(key,x,y,w,h,kind,angle,lean=0):
    raw=mesh[key]
    rock='modelShape' in key
    co,si=np.cos(angle),np.sin(angle)
    nx,ny=[float(t)for t in z.gradient(x,y)]
    normal=np.array([-nx,-ny,1.])
    normal/=np.linalg.norm(normal)
    if normal[2]<(.24 if kind=='waterline' else .54 if kind=='reed' else .78 if rock else .91):return
    a=np.array([co,si,co*nx+si*ny])
    a/=np.linalg.norm(a)
    b=np.cross(normal,a)
    m=np.eye(4)
    m[:3,:3]=np.column_stack([a*np.cos(lean)-normal*np.sin(lean),b,normal*np.cos(lean)+a*np.sin(lean)])*[w,w,h]
    if rock:m[:3,:3]/=np.ptp(raw,axis=0)
    if kind=='waterline':m[:3,1]*=.75
    m[:3,3]=[x,y,float(z(x,y))]
    if rock:m[:3,3]-=m[:3,:3]@((raw.max(0)+raw.min(0))/2)
    pts=raw@m[:3,:3].T+m[:3,3]
    gap=pts[:,2]-z(*pts[:,:2].T).data
    if rock:
        lift=-np.quantile(gap,.46)
        if kind=='waterline':
            # Half-bury on a steep face in local normal space, using actual triangles.
            lift=0
            if gap.min()>-.02 or gap.max()<.02 or gap.max()>2.2:return
        elif gap.min()+lift>-.008 or gap.max()+lift>h*1.1:return
    else:
        basal=raw[:,2]<raw[:,2].min()+.04*np.ptp(raw[:,2])
        lift=-.012-gap[basal].max()
        if gap.max()+lift<.049 or gap[basal].min()+lift<-.096:return
    m[2,3]+=lift
    assert gap.min()+lift<0<gap.max()+lift
    extra[key].append(m.tolist());stats[kind]+=1
flags=field['flags']
road=distance_transform_edt((flags&1)==0)*STEP
safe=distance_transform_edt((flags&190)==0)*STEP
base=cKDTree(np.vstack([np.asarray(rows)[:,:2]for _,rows in ground.beds()]))
xy=rng.uniform([-42,-36],[45,83],(240000,2))
route,hard,wet,sky,edge,spare=[sample(a,xy) for a in (field['route'],field['clearance'],field['wet'],field['canopy'],road,safe)]
big,patch,local,fine=[sample(a,xy)for a in field['noise']]
slope=np.hypot(*z.gradient(*xy.T)).data
shoulder=(edge<.8)&(edge>.07)&(spare>.27)&(route>.67)
bank=(wet<1.7)&(wet>.24)
woods=sky>.29
hill=slope>.29
density=np.clip(.07+1.5*(.52*big+.32*patch+.16*fine-.28),.04,.93)
space=base.query(xy)[0]
keep=(rng.random(len(xy))<density*np.where(hill,.46,1))&(slope<.42)&(space>.19)
keep&=shoulder|((hard>.48)&(route>1.1)&((route<9)|bank|woods))
# Flower colonies at multiple scales, with gaps between heads.
bloom=(patch*.55+local*.32+big*.13>.58)&(fine>.21)
taken=set()
for i in np.flatnonzero(keep):
    x,y=xy[i];cell=tuple(np.floor(xy[i]*4))
    if cell in taken:continue
    taken.add(cell)
    u=rng.random()
    if shoulder[i]:
        key=names[1] if u<.047 and edge[i]>.33 else ground.LIST[0]
        w,h=rng.uniform(.18,.34),rng.uniform(.09,.18)
        kind='verge'
    elif bank[i] or woods[i]:
        key=names[11 if bank[i] else 10] if u<.23 else ground.LIST[2 if bank[i] else 0]
        w,h=rng.uniform(.27,.48),rng.uniform(.18,.41)
        kind='bank' if bank[i] else 'canopy'
    elif bloom[i] and u<.49 and not hill[i]:
        key=names[1];w,h=rng.uniform(.5,.78),rng.uniform(.48,.86)
        kind='bloom'
    else:
        key=ground.LIST[0 if hill[i] or u<.52 else 1 if u<.89 else 2]
        w,h=rng.uniform(.31,.57),rng.uniform(.14,.24) if hill[i] else rng.uniform(.23,.43)
        kind='hill' if hill[i] else 'meadow'
    plant(key,x,y,w,h,kind,rng.uniform(-np.pi,np.pi),rng.uniform(-.09,.09))
# Foundation pockets follow actual projected wall, tower, boulder and trunk footprints.
foot=distance_transform_edt((flags&58)==0)*STEP
border=sample(foot,xy)
for i in np.flatnonzero((border>.14)&(border<.68)&(hard>.13)&(route>1.4)&(local>.4)&(rng.random(len(xy))<.18)):
    x,y=xy[i]
    if rng.random()<.89:plant(names[10],x,y,.24,.28,'skirt',rng.uniform(-3,3))
    else:plant(names[rng.integers(18,21)],x,y,.17,.105,'talus',rng.uniform(-3,3))
# Avoid bridge supports and cascade. Project to real bed under baked liquid.
depth=np.load('ArtSource/DawnK/Hydraulics.npz')['depth']
r,c=np.where((depth>.13)&(depth<1.3))
for i in rng.choice(len(c),min(440,len(c)),replace=False):
    x,y=(c[i]+.5)/8-8,82-(r[i]+.5)/8
    if abs(y)<3 or y>76 or abs(y-30)<2:continue
    w=rng.uniform(.09,.32)
    plant(names[rng.integers(18,21)],x,y,w,w*.46,'bed',rng.uniform(-3,3))
# Follow the true left/right contact lines, outside the deck and fall.
shore=np.loadtxt('ArtSource/DawnK/shore.csv',delimiter=',',skiprows=1)
for side in (-1,1):
    y=-36.
    while y<76:
        y+=rng.uniform(.65,1.55)
        if abs(y)<4:continue
        x=np.interp(y,shore[:,0],shore[:,1 if side<0 else 2])
        if sample(field['route'],np.array([[x,y]]))[0]<1.45:continue
        width=rng.uniform(.48,1.19)
        plant(names[20],x+side*rng.uniform(-.13,.18),y,width,width*.64,'waterline',rng.uniform(1.25,1.89))
        for i in range(8):
            px=x+side*rng.uniform(.21,2.55);py=y+rng.uniform(-.55,.55)
            if abs(px)>5.95 or abs(px-x)<.18:continue
            plant(names[11] if i%3==0 else ground.LIST[2],px,py,rng.uniform(.21,.38),rng.uniform(.24,.46),'reed',rng.uniform(-3,3))
print(stats)
(src/'growth.json').write_text(json.dumps(extra,allow_nan=False,separators=(',',':')))
