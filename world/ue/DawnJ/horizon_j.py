"""Resolve all T junctions against the registered outer mesh by splitting only affected faces."""
import sys,numpy as np,json
from pathlib import Path
from scipy.spatial import cKDTree
from collections import defaultdict
p=Path(sys.argv[1]);o=p/'ArtSource/DawnJ';r=np.load(sys.argv[2])
q=np.load(o/'Outside.npz');a=q['v'];at=q['t']
def edge(f):
 e,c=np.unique(np.sort(np.stack((f,np.roll(f,1,1)),2).reshape(-1,2),1),axis=0,return_counts=True)
 assert c.max()==2
 return e[c==1]
ii=np.unique(edge(at))
border=ii[(abs(a[ii,0])>110)|(a[ii,1]>140)|(a[ii,1]<-100)]
assert len(border)==1242
f=r['outer_faces'];ids,ix=np.unique(f.ravel(),return_inverse=True);f=ix.reshape(f.shape)
b=r['outer_vertices'][ids];bc=r['outer_colors'][ids];e=edge(f)
lookup=cKDTree(b[e,:2].mean(1));links=defaultdict(list);index=np.arange(len(b))+len(a)
err=[]
for i in border:
 for j in lookup.query(a[i,:2],k=6)[1]:
    l,h=e[j];v=b[h]-b[l];s=np.clip(np.dot((a[i]-b[l])[:2],v[:2])/np.dot(v[:2],v[:2]),0,1)
    gap=np.linalg.norm(a[i]-b[l]-s*v)
    if gap>1e-4:continue
    err.append(gap)
    if s<1e-5:index[l]=i
    elif s>.99999:index[h]=i
    else:links[l,h].append((s,i))
    break
 else:raise ValueError(a[i])
if np.median(np.cross(b[f[:,1]]-b[f[:,0]],b[f[:,2]]-b[f[:,0]])[:,2])<0:f=f[:,::-1]
faces=[];extra=[];colors=[]
for quad in f:
 chain=[]
 for l,h in zip(quad,np.roll(quad,-1)):
    chain.append(index[l])
    chain.extend(i for _,i in sorted(links.get((min(l,h),max(l,h)),[]),reverse=l>h))
 if len(chain)==4:
    i,j,k,l=chain;faces.extend([(i,j,k),(i,k,l)])
 else:
    center=len(a)+len(b)+len(extra)
    extra.append(b[quad].mean(0));colors.append(bc[quad].mean(0))
    faces.extend((i,j,center) for i,j in zip(chain,chain[1:]+chain[:1]))
allfaces=np.vstack([at,faces]);keys,ind=np.unique(allfaces.ravel(),return_inverse=True)
t=ind.reshape(-1,3);v=np.vstack([a,b,extra])[keys];c=np.vstack([q['c'],bc,colors])[keys]
assert not np.intersect1d(border,edge(t)).size
n=np.vstack([q['n'],np.zeros((len(v)-len(a),3))])
x,y,z=v[t].transpose(1,0,2);area=np.cross(y-x,z-x)
assert (area[:,2]>0).all()
acc=np.zeros_like(n)
for col in t.T:np.add.at(acc,col,area)
changed=np.r_[border,np.arange(len(a),len(v))]
n[changed]=acc[changed]/np.linalg.norm(acc[changed],axis=1)[:,None]
np.savez_compressed(o/'Wide.npz',v=v,n=n,t=t,c=c)
report=dict(interface=len(err),gap_max_m=max(err),split_points=sum(map(len,links.values())),dangling_edges=0,triangles=len(t))
print(report);(p/'SurveyJ/horizon.json').write_text(json.dumps(report))
