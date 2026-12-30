from pathlib import Path
import numpy as np,sys,json
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter,map_coordinates
from matplotlib.tri import LinearTriInterpolator,Triangulation
p=Path(sys.argv[1]);o=p/'ArtSource/DawnJ';o.mkdir(exist_ok=True)
d=np.load(p/'ArtSource/DawnI/ground.npz')
g=np.load(p/'ArtSource/CreekV4/Grade_R2_GuardedV4_geometry.npz')
a=np.load(Path(sys.argv[2])/'actual.npz')
v=d['v'];t=d['t'];u=g['vertices_m'].astype(float);f=g['triangles']
s=d['seam'];dist,idx=cKDTree(u).query(v[s]);assert dist.max()<.001
def field(v,t):
 return LinearTriInterpolator(Triangulation(*v[:,:2].T,t),v[:,2])
def ease(x):
 x=np.clip(x,0,1);return x*x*(3-2*x)
Y,X=np.mgrid[-104:148:.5,-118:125:.5]
raw=field(v,t)(X,Y).filled(0)+field(u,f)(X,Y).filled(0)
# Remove double-valued shared samples.
inner=(abs(X)<=64)&(abs(Y-32)<=80)
raw[inner]=field(u,f)(X[inner],Y[inner]).filled(raw[inner])
# Preserve the exact gameplay and water corridor, including vegetation roots.
sys.path.insert(0,str(p))
import dawn_ground_data as ground
roots=np.vstack([np.asarray(rows)[:,:2] for _,rows in ground.beds()])
guard=cKDTree(np.vstack([roots,a['old'][:,2:4],a['herbs'][:,:2]]+[a[k+'_v'][:,:2] for k in ('tower','trunk','rock','structure','road')]))
smooth=gaussian_filter(raw,15)
def reshape(v):
 x,y=v[:,:2].T
 margin=np.maximum(abs(x)-64,abs(y-32)-80)
 protected=guard.query(v[:,:2])[0]
 weight=ease((margin+14)/13)*ease((26-margin)/20)*ease((protected-2)/6)*np.maximum(ease((abs(x)-9)/11),ease((-42-y)/4.7)+ease((y-90)/16))
 # Shift the crest out of alignment with the original rectangular cut.
 ex=x+5.4*np.sin(.082*y+.03*x)+2.8*np.cos(.169*y-.07*x)
 ey=y+4.9*np.cos(.073*x+.044*y)-2.6*np.sin(.136*x)
 target=map_coordinates(smooth,[(ey+104)*2,(ex+118)*2],order=3,mode='nearest')
 target+=2.1*np.sin(.13*x+.086*y)+1.6*np.cos(.093*y-.14*x)+.62*np.sin(.29*x+.2*y)
 q=v.copy();q[:,2]+=weight*(target-v[:,2])
 # Extend spurs beyond the old cut. Decay fully before the coarse mesh.
 shoulder=ease((margin-2)/11)*ease((30-margin)/14)*ease((protected-2)/6)*ease((abs(x)-9)/18)
 q[:,2]+=shoulder*(4.6+3.7*np.sin(.066*y+.047*x)+2.7*np.cos(.124*x-.053*y))
 return q
q=reshape(v);r=reshape(u);q[s]=r[idx]
# Across the south cap, reconstruct a common tangent from two parallel contours.
# All edits are outside the FL13 river and reserved shoulders.
uin=field(r,f);uout=field(q,t)
def south(w):
 x,y=w[:,:2].T
 d=y+48
 take=(abs(x)<57)&(abs(d)<4.5)
 xx=x[take];dy=d[take]
 za=uin(xx,np.full_like(xx,-43.5));zb=uout(xx,np.full_like(xx,-52.5))
 along=zb+(za-zb)*(dy+4.5)/9
 blend=ease((4.5-abs(dy))/3.25)*ease((57-abs(xx))/9)
 blend*=ease((guard.query(w[take,:2])[0]-1.5)/2)
 return take,blend*(along-w[take,2])
em,ed=south(q);im,idelta=south(r)
q[em,2]+=ed;r[im,2]+=idelta;q[s]=r[idx]
def normals(v,t):
 x,y,z=v[t].transpose(1,0,2)
 cross=np.cross(y-x,z-x);cross[cross[:,2]<0]*=-1
 n=np.zeros_like(v)
 for col in t.T:np.add.at(n,col,cross)
 return n
def unit(n):return n/np.maximum(np.linalg.norm(n,axis=1)[:,None],1e-9)
def stats(v,u):
 n=normals(v,t);m=normals(u,f)
 angle=np.degrees(np.arccos(np.clip((unit(n[s])*unit(m[idx])).sum(1),-1,1)))
 n[s]+=m[idx];m[idx]=n[s]
 return unit(n),unit(m),angle
# Fit the narrow exterior collar to the inner tangent.
ring=np.unique(t[np.isin(t,s).any(1)]); ring=np.setdiff1d(ring,s)
T=cKDTree(q[s,:2]);D,K=T.query(q[ring,:2],k=2)
M=unit(normals(r,f))[idx[K]]
height=q[s[K],2]-np.sum((q[ring,None,:2]-q[s[K],:2])*M[:,:,:2],2)/np.maximum(M[:,:,2],.35)
fit=np.average(height,axis=1,weights=1/(D+.01)**3)
q[ring,2]+=np.clip(fit-q[ring,2],-.15,.15)*.8
# Minimize the normal jump by matching the area-weighted incident fan at each boundary point.
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import lsqr
inc=np.flatnonzero(np.isin(t,s).any(1));tri=t[inc];N=unit(normals(r,f))[idx]
I,J=np.nonzero(np.isin(tri,s));base=dict(zip(s,range(len(s))))
rows=np.array([base[h] for h in tri[I,J]]);A=tri[I];xy=q[A,:2]
coeff=np.roll(xy,-1,1)-np.roll(xy,1,1)
coeff=coeff[:,:,[1,0]]*[-1,1]
C=coo_matrix((coeff.ravel(),((rows[:,None,None]*2+np.arange(2)+np.zeros((1,3,1),int)).ravel(),np.repeat(A.ravel(),2))),shape=(2*len(s),len(q))).tocsr()
fan=normals(q,t)[s];desired=N[:,:2]*fan[:,2,None]/np.maximum(N[:,2,None],.3)
assert np.max(abs(C@q[:,2]-fan[:,:2].ravel()))<.001
# Do not let a least-squares fit drive adjacent 4cm sliver vertices apart.
from scipy.sparse import vstack
pairs=np.array(sorted(cKDTree(q[ring,:2]).query_pairs(.25)))
regularizer=coo_matrix((np.tile([1.,-1.],len(pairs)),(np.repeat(np.arange(len(pairs)),2),pairs.ravel())),shape=(len(pairs),len(ring))).tocsr()
err=(desired-fan[:,:2]).ravel()
offset=regularizer@q[ring,2]
change=lsqr(vstack([C[:,ring],regularizer*.24]),np.r_[err,-offset*.24],damp=.06)[0]
q[ring,2]+=np.clip(change,-.24,.24)
_,_,old=stats(v,u);n,m,new=stats(q,r)
print('angle',np.percentile(old,[50,90,99,100]),np.percentile(new,[50,90,99,100]))
print('changed',sum(q[:,2]!=v[:,2]),sum(r[:,2]!=u[:,2]))
inside=(abs(u[:,0])<9)&(u[:,1]>=-42)&(u[:,1]<=90)
assert np.array_equal(r[inside],u[inside])
np.savez_compressed(o/'Outside.npz',v=q,t=t,n=n,c=d['c'])
np.savez_compressed(o/'Inside.npz',v=r,t=f,n=m,c=g['linear_vertex_rgba'][:,:3])
np.savetxt(o/'edges.csv',np.c_[q[s],old,new],delimiter=',',header='east,north,z,I_deg,J_deg',fmt='%.6f')
