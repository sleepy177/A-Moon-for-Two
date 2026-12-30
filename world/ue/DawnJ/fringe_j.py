"""Supplement exposed shoulders with existing FirstLight ground cover only."""
import sys,json,numpy as np
from pathlib import Path
from scipy.spatial import cKDTree
p=Path(sys.argv[1]);o=p/'ArtSource/DawnJ';d=np.load(o/'Outside.npz')
a,b,c=d['v'][d['t']].transpose(1,0,2)
cross=np.cross(b-a,c-a);area=np.linalg.norm(cross,axis=1)*.5
n=cross/(2*area[:,None]);x,y,z=((a+b+c)/3).T
dist=np.maximum(abs(x)-64,abs(y-32)-80)
mask=(n[:,2]>.91)&(dist<56)&(z>-14)&(abs(x)>9)&(area>.01)
rng=np.random.default_rng(7812)
prob=area*mask*(.6+.23*np.sin(x*.18+y*.32)+.16*np.sin(x*.57-y*.19))
ids=rng.choice(len(x),8100,p=prob/prob.sum())
names=list(json.loads((p/'ArtSource/V4/FirstLight_Instances.json').read_bytes())['assets'])
out={};grid=set()
for i in ids:
 w=rng.dirichlet([2,2,2]);r=w@[a[i],b[i],c[i]]
 X,Y,Z=r;cell=tuple(np.floor(r[:2]/.49))
 if cell in grid or max(abs(X)-64,abs(Y-32)-80)<.85 or abs(X)<8:continue
 # Fade cover into the macro grass zone with irregular colony boundaries.
 distance=max(abs(X)-64,abs(Y-32)-80)
 patch=.55+.23*np.sin(.17*X+.26*Y)+.22*np.cos(.31*X-.15*Y)
 if rng.random()>patch*np.clip((54-distance)/23,0,1):continue
 grid.add(cell)
 species=rng.choice([0,1,2,3,9],p=[.13,.24,.19,.26,.18])
 u=rng.uniform(0,6.283);ax=np.array([np.cos(u),np.sin(u),0]);ax[2]=-ax.dot(n[i])/n[i,2];ax/=np.linalg.norm(ax)
 mat=np.eye(4);mat[:3,:3]=np.column_stack([ax,np.cross(n[i],ax),n[i]])*rng.uniform(.52,.97)
 mat[:3,2]*=rng.uniform(.78,1.35)
 mat[:3,3]=r-[0,0,.035]
 out.setdefault(names[species],[]).append(mat.tolist())
(o/'fringe.json').write_text(json.dumps(out,separators=(',',':')))
print({k:len(v) for k,v in out.items()})
