"""Relax scenic-only ridges. Pin the shared boundary, its one-ring and occupied ground."""
from pathlib import Path
import numpy as np,json,shutil
from scipy.sparse import coo_matrix
from scipy.spatial import cKDTree
src=Path('ArtSource/DawnJ')
out=src.with_name('DawnK')
out.mkdir(exist_ok=True)
for f in ['Inside.npz','Inside.fbx','Wet.png','fringe.json']:
    shutil.copy2(src/f,out/f)
a=np.load(src/'Wide.npz')
v,t,n,c=[a[k].copy() for k in 'vtnc']
x,y,z=v.T
i,j=t.ravel(),np.roll(t,-1,axis=1).ravel()
edge=np.linalg.norm(v[i,:2]-v[j,:2],axis=1)
m=coo_matrix((1/edge,(i,j)),shape=(len(v),)*2).tocsr()
m=m+m.T
scale=1/m.sum(axis=1).A1
roots=np.vstack(list(json.loads((out/'fringe.json').read_text()).values()))[:,:2,3]
margin=np.maximum(abs(x)-64,abs(y-32)-80)
def ease(q):
    u=q.clip(0,1)
    return u*u*(3-2*u)
weight=ease((margin-4)/16)*ease((cKDTree(roots).query(v[:,:2])[0]-4)/5)*ease((330-margin)/110)
weight*=ease((z+18)/15)
old=z.copy()
for _ in range(7):
    z+=.49*weight*(scale*(m@z)-z)
# Break aligned shoulders by lifting spurs and carving side valleys, taper before coast.
z+=weight*ease((margin-8)/23)*(1.8*np.sin(.052*y+.081*x+np.cos(.09*y))+
     1.2*np.cos(.094*y-.046*x)+.47*np.sin(.18*x-.13*y))
delta=z-old
z[:]=old+delta.clip(-4,4)
# Transfer the three scenic elevation grids into the existing outer triangles.
# V5 also contains vertical skirts at duplicate XYs. Only the upper surface counts.
import sys
sys.path.insert(0,str(Path.cwd()/'Tests'))
from GardenPrototypes import unpack_glb,xyz,access
from scipy.interpolate import RegularGridInterpolator
for path in sorted(Path('ArtSource/V5/UE_Transfer').glob('*ScenicOnly.glb')):
    doc,buf=unpack_glb(path.read_bytes())
    attrs=doc['meshes'][0]['primitives'][0]['attributes']
    pts=xyz(access(doc,buf,attrs['POSITION']))
    gx,ix=np.unique(pts[:,0],return_inverse=True)
    gy,iy=np.unique(pts[:,1],return_inverse=True)
    heights=np.full((len(gx),len(gy)),-np.inf)
    np.maximum.at(heights,(ix,iy),pts[:,2])
    assert np.isfinite(heights).all()
    dist=np.minimum.reduce([x-gx[0],gx[-1]-x,y-gy[0],gy[-1]-y])
    pick=dist>0
    h=RegularGridInterpolator((gx,gy),heights)(v[pick,:2])
    feather=ease((dist[pick]+7*np.sin(.043*x[pick]+.051*y[pick]))/64)*ease(dist[pick]/15)
    ridge=feather*np.maximum(0,h-z[pick])
    z[pick]+=ridge
    mix=ease(ridge/45)[:,None]
    c[pick]=c[pick]*(1-mix)+mix*(np.array([.22,.265,.324])+ease((z[pick]-30)/64)[:,None]*[.16,.13,.10])
    weight[pick]=1.
    print(path.name,round(float(ridge.max()),2))

xyz=v[t]
face=np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0])
norm=np.column_stack([np.bincount(i,np.repeat(f,3),minlength=len(v))for f in face.T])
norm/=np.maximum(np.linalg.norm(norm,axis=1)[:,None],1e-9)
n+=weight[:,None]*(norm-n)
n/=np.linalg.norm(n,axis=1)[:,None]
n[weight==0]=a['n'][weight==0]
assert np.array_equal(v[margin<4],a['v'][margin<4])
assert not np.any((weight[t].max(1)>0)&(margin[t].min(1)<.01))
print('changed',sum(old!=z),'z delta',np.percentile(z-old,[0,5,95,100]))
np.savez_compressed(out/'Wide.npz',v=v,t=t,c=c,n=n)
# A coarse triangle can extend beyond the root guard. Reproject to its exact plane.
from matplotlib.tri import Triangulation,LinearTriInterpolator
surface=LinearTriInterpolator(Triangulation(*v[:,:2].T,t),v[:,2])
batches=json.loads((src/'fringe.json').read_text())
zz=surface(*roots.T)
assert not np.any(zz.mask)
print('Max correction',np.max(abs(zz.data-.035-np.vstack(list(batches.values()))[:,2,3])))
for m,h in zip((m for rows in batches.values()for m in rows),zz.data):
    m[2][3]=float(h-.035)
(out/'fringe.json').write_text(json.dumps(batches,separators=(',',':')))
