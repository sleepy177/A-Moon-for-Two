"""Cross-boundary signed profiles at 1m pitch. Export high curvature as review points."""
from pathlib import Path
import sys,json,numpy as np
from scipy.spatial import cKDTree
from matplotlib.tri import Triangulation,LinearTriInterpolator
p=Path(sys.argv[1]);o=p/'ArtSource/DawnJ';out=p/'SurveyJ'
a,b=[np.load(o/(k+'.npz')) for k in ('Inside','Wide')]
d,i=cKDTree(b['v']).query(a['v'])
idx=np.flatnonzero(d<.001)
assert len(idx)==576
report={k:float(abs(a[k][idx]-b[k][i[idx]]).max()) for k in ('v','c','n')}
assert max(report.values())<1e-5
u=np.load(p/'ArtSource/CreekV4/Grade_R2_GuardedV4_geometry.npz')
w=np.load(p/'ArtSource/DawnI/ground.npz')
xy=a['v'][idx,:2].round()
directions=(abs(xy-[0,32])==[64,80])*np.sign(xy-[0,32])
def profile(inner,t,outer,f):
 def sample(v,faces,steps):
    q=xy[:,None]+directions[:,None]*np.array(steps)[None,:,None]
    return LinearTriInterpolator(Triangulation(*v[:,:2].T,faces),v[:,2])(*q.transpose(2,0,1)).filled(np.nan)
 z=np.column_stack([sample(inner,t,[-2,-1]),inner[idx,2],sample(outer,f,[1,2])])
 assert np.isfinite(z).all()
 h=np.linalg.norm(directions,axis=1)
 slope=np.arctan(np.diff(z)/h[:,None])
 gap=abs(np.degrees(slope[:,2]-slope[:,1]))
 jump=abs(np.diff(np.diff(slope)[:,::2]).ravel())/h
 return np.c_[gap,jump]
old=profile(u['vertices_m'],u['triangles'],w['v'],w['t'])
new=profile(a['v'],a['t'],b['v'],b['t'])
for name,k in [('I',old),('J',new)]:report[name+'_slope_deg_curvature_rad_m_p50_p99_max']=np.percentile(k,[50,99,100],axis=0).tolist()
np.savetxt(out/'Profiles.csv',np.c_[xy,old,new],delimiter=',',header='east,north,I_slope_deg,I_curve_rad_m,J_slope_deg,J_curve_rad_m',fmt='%.6f')
print(report)
(out/'seam.json').write_text(json.dumps(report,indent=2))
# Diagnostic thresholds, not cutoffs for certification.
edges=np.loadtxt(o/'edges.csv',delimiter=',')
angles={tuple(np.rint(v[:2])):v[-1] for v in edges}
with open(out/'Review.csv','w') as f:
 print('east_m,north_m,I_slope_deg,J_slope_deg,J_curve_rad_m,J_fan_deg',file=f)
 for loc,before,after in zip(xy,old,new):
    angle=angles[tuple(loc)]
    if after[0]>20 or after[1]>.35 or angle>5:
        print(*loc,before[0],*after,angle,file=f,sep=',')
