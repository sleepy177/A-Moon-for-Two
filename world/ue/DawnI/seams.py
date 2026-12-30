import numpy as np,sys,json
from pathlib import Path
from scipy.spatial import cKDTree
from scipy import sparse
p=Path(sys.argv[1]);o=p/'ArtSource/DawnI';o.mkdir(exist_ok=True)
r=np.load(sys.argv[2]);core=np.load(p/'ArtSource/CreekV4/Grade_R2_GuardedV4_geometry.npz')
def normal(v,t):
 a,b,c=v[t].transpose(1,0,2)
 n=np.cross(b-a,c-a)
 n*=np.where(n[:,2:]<0,-1,1)
 w=np.zeros_like(v)
 for j in t.T:np.add.at(w,j,n)
 return w/np.maximum(np.linalg.norm(w,axis=1,keepdims=True),1e-12)
def edge(t):
 e,n=np.unique(np.sort(np.stack((t,np.roll(t,1,1)),2).reshape(-1,2)),axis=0,return_counts=True)
 assert max(n)==2
 return e[n==1]
V=[];C=[];T=[];bands=[]
for k in ['g_ring','dense','pond']:
 f=r[k+'_faces'];idx,ii=np.unique(f.flatten(),return_inverse=True);f=ii.reshape(f.shape)
 if f.shape[1]==4:f=np.vstack([f[:,[0,1,2]],f[:,[0,2,3]]])
 v=r[k+'_vertices'][idx].astype(float);c=r[k+'_colors'][idx].astype(float)
 if np.median(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])[:,2])<0:f=f[:,::-1]
 start=sum(map(len,V));V.append(v);C.append(c);T.append(f+start)
 bands.append(np.unique(edge(f))+start)
v=np.vstack(V);c=np.vstack(C);t=np.vstack(T)
n=normal(v,t);a=core['vertices_m'];b=core['triangles'];cn=normal(a,b);cc=core['linear_vertex_rgba'][:,:3]
if np.ptp(a[:,1])>150 and a[:,1].min()<-100:a[:,1]*=-1;cn=normal(a,b)
pairs=[]
for j,x in enumerate(bands):
 for i,y in enumerate(bands[:j]):
    d,k=cKDTree(v[y,:2]).query(v[x,:2]);ok=d<.0003
    print(i,j,ok.sum());pairs.extend(zip(x[ok],y[k[ok]]))
source,dest=np.array(pairs).T
remap=np.arange(len(v));remap[source]=dest
keys,inv=np.unique(remap[t].flatten(),return_inverse=True);tri=inv.reshape(-1,3)
boundary=edge(tri)
x=np.unique(edge(b));d,y=cKDTree(v[bands[0],:2]).query(a[x,:2]);assert d.max()<.0003
y=bands[0][y]
def err(v1,v2,n1,n2,c1,c2):
 return np.c_[v1,np.linalg.norm(v1-v2,axis=1),np.degrees(np.arccos(np.clip((n1*n2).sum(1),-1,1))),np.linalg.norm(c1-c2,axis=1)]
old=np.vstack([err(v[y],a[x],n[y],cn[x],c[y],cc[x]),err(v[source],v[dest],n[source],n[dest],c[source],c[dest])])
q=v[keys].copy();rgb=c[keys].copy();seam=np.searchsorted(keys,y)
q[seam]=a[x];rgb[seam]=cc[x]
# Diffuse only along the external collar, lock all perimeter heights.
j=np.searchsorted(keys,dest)
rgb[j]=(c[source]+c[dest])*.5
edges=np.vstack([tri[:,[0,1]],tri[:,[1,2]],tri[:,[2,0]]])
w=sparse.csr_matrix((1/np.linalg.norm(q[edges[:,0]]-q[edges[:,1]],axis=1),edges.T),shape=(len(q),len(q)))
w=w+w.T;w=sparse.diags(1/np.array(w.sum(1)).ravel())@w
weight=np.clip(1-cKDTree(q[np.r_[j,seam],:2]).query(q[:,:2])[0]/9,0,1)
weight[boundary.ravel()]=0
for _ in range(5):
 q[:,2]+=.36*weight*(w@q[:,2]-q[:,2])
 rgb+=.58*weight[:,None]*(w@rgb-rgb)
# COLLAR
# Break the extruded rectangular profile on the non-playable outer flanks.
# Anchor the core seam, adjacent map perimeter and pond. Do not move inner routes.
X,Y=q[:,:2].T
margin=np.maximum(abs(X)-64,abs(Y-32)-80)
def ease(a):
 a=np.clip(a,0,1);return a*a*(3-2*a)
blend=ease(margin/11)*ease((46-margin)/20)*ease((Y+103)/16)
blend[boundary.ravel()]=0
ridge=2.6*np.sin(.095*X+.053*Y)+1.7*np.cos(.141*Y-.059*X)+.65*np.sin(.26*X-.17*Y)
q[:,2]+=ridge*blend
original=v[keys];before=c[keys];oldtri=tri
# Split triangles straddling the retained core once. Each crossing edge owns one
# new sample. Extend the measured core tangent into the first 6% of the span.
mask=np.zeros(len(q),bool);mask[seam]=True
keep=mask[tri].sum(1);cross=tri[(keep>0)&(keep<3)]
base=len(q);extra=[];faces=[];cache={};lookup=dict(zip(seam,x))
def split(i,k):
 if (i,k) not in cache:
    pos=q[i]+.06*(q[k]-q[i]);N=cn[lookup[i]]
    slope=-N[:2].dot(pos[:2]-q[i,:2])/max(.24,N[2])
    pos[2]=q[i,2]+np.clip(slope,-.58,.58)
    cache[i,k]=base+len(extra)
    extra.append((pos,.94*rgb[i]+.06*rgb[k]))
 return cache[i,k]
for f in cross:
 one=mask[f].sum()==1
 i,k,l=np.roll(f,-int(np.flatnonzero(mask[f]==one)[0]))
 h,m=(split(i,k),split(i,l)) if one else (split(k,i),split(l,i))
 faces.extend([(i,h,m),(h,k,l),(h,l,m)])
tri=np.vstack([tri[(keep==0)|(keep==3)],faces])
q=np.vstack([q,[s[0] for s in extra]])
rgb=np.vstack([rgb,[s[1] for s in extra]])
assert len(edge(tri))==len(boundary)
nn=normal(q,tri)
geo=err(q[seam],a[x],nn[seam],cn[x],rgb[seam],cc[x])
nn[seam]=cn[x]
aft=np.vstack([err(q[seam],a[x],nn[seam],cn[x],rgb[seam],cc[x]),err(q[j],q[j],nn[j],nn[j],rgb[j],rgb[j])])
np.savetxt(o/'seams.csv',np.c_[old,aft[:,3:],np.r_[geo[:,4],np.zeros(len(j))]],delimiter=',',header='east,north,z,gap_m,normal_deg,color_delta,after_gap,after_shading_deg,after_color,after_geometric_deg',fmt='%.7f')
print('seams',len(old),'old max',old.max(0),'new',aft.max(0),'geom',geo.max(0),'dz',abs(q[:base,2]-v[keys,2]).max())
np.savez_compressed(o/'ground.npz',v=q,t=tri,n=nn,c=rgb,original=original,before=before,oldtri=oldtri,seam=seam)
