"""Compare vertical clearances against the exact replaced Meadow triangles, at existing XY."""
from pathlib import Path
import sys,numpy as np,json
from matplotlib.tri import LinearTriInterpolator,Triangulation
p=Path(sys.argv[1]);a=np.load(sys.argv[2]);out=p/'SurveyJ'
u=np.load(p/'ArtSource/CreekV4/Grade_R2_GuardedV4_geometry.npz')
r=np.load(p/'ArtSource/DawnJ/Inside.npz')
delta=r['v'][:,2]-u['vertices_m'][:,2]
probe=LinearTriInterpolator(Triangulation(*r['v'][:,:2].T,r['t']),delta)
points={key:a[key+'_v'][np.unique(a[key+'_t']),:2] for key in ['road','tower','rock','structure','trunk','water']}
points['combined_water_including_hidden_Rill']=points.pop('water')
points.update(old=a['old'][:,2:4],herbs=a['herbs'][:,:2],trees=a['trees'][:,:2])
sys.path.insert(0,str(p))
import dawn_ground_data
points['beds']=np.vstack([np.asarray(rows)[:,:2] for _,rows in dawn_ground_data.beds()])
rows={};errors=[]
for key,v in points.items():
 d=probe(*v.T)
 rows[key]=dict(samples=len(d),inside=int(d.count()),changed=int((abs(d.filled(0))>.001).sum()),max_m=float(abs(d.filled(0)).max()))
 errors.extend((key,*v[i],d[i]) for i in np.flatnonzero(abs(d.filled(0))>.001))
(out/'footprint.json').write_text(json.dumps(rows,indent=2))
with open(out/'footprint.csv','w') as f:
 print('source,east,north,delta_m',file=f)
 for row in errors:print(*row,file=f,sep=',')
print(rows)
