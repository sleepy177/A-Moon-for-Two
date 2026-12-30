import numpy as np,json,sys
from pathlib import Path
from scipy.spatial import cKDTree
from matplotlib.tri import Triangulation,LinearTriInterpolator
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt
from matplotlib.font_manager import FontProperties
p,cache=map(Path,sys.argv[1:]);o=p/'ArtSource/DawnI';q=p/'SurveyI';q.mkdir(exist_ok=True)
d=np.load(o/'ground.npz');core=np.load(p/'ArtSource/CreekV4/Grade_R2_GuardedV4_geometry.npz')
s=np.loadtxt(o/'seams.csv',delimiter=',')
field=np.load(cache/'field.npz');mask=field['flags']
a=np.load(cache/'actual.npz')
fringe=np.vstack([np.array(rows)[:,:3,3] for rows in json.loads((o/'fringe.json').read_text()).values()])
font=FontProperties(fname='/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc')
def title(ax,t):ax.set_title(t,fontproperties=font,fontsize=14,pad=12)
def height(v,t,X,Y):
 return LinearTriInterpolator(Triangulation(v[:,0],v[:,1],t),v[:,2])(X,Y).filled(np.nan)
def hill(z):
 y,x=np.gradient(z,.33)
 return (1-.48*x+.54*y)/np.sqrt(1+x*x+y*y)
def draw(ax,X,Y,z):
 ax.pcolormesh(X,Y,z,cmap='gist_earth',vmin=-52,vmax=48,shading='auto')
 ax.pcolormesh(X,Y,hill(z),cmap='gray',alpha=.34,vmin=-.6,vmax=1.3,shading='auto')
 ax.set_aspect('equal');ax.set_xlabel('East / m');ax.set_ylabel('North / m')
 ax.set_facecolor('#ecf1ef')
Y,X=np.mgrid[-382:148:.33,-228:139:.33]
def terrain(v,t):
 z=height(v,t,X,Y)
 inner=(abs(X)<64)&(abs(Y-32)<80)
 z[inner]=height(core['vertices_m'],core['triangles'],X[inner],Y[inner])
 return z
z=terrain(d['v'],d['t'])
fig,(ax,b)=plt.subplots(1,2,figsize=(14,10),width_ratios=[1,1.35])
draw(ax,X,Y,z)
ax.scatter(*fringe[:,:2].T,s=.25,color='#244938')
ax.scatter(*s[:,:2].T,s=.14,c='#ffeed0')
title(ax,'01   /   西岭、过渡带、南塘地形与新增植被')
f=np.zeros_like(mask)
for i,k in enumerate([64,8,4,16,2,1],1):f[(mask&k)>0]=i
from matplotlib.colors import ListedColormap
b.imshow(f,origin='lower',extent=(-52,52,-44,100),cmap=ListedColormap(['#edf0d8','#85aa76','#848a80','#538fa9','#865d46','#4f3934','#c59851']))
b.contour(field['route'],[.1],origin='lower',extent=(-52,52,-44,100),colors='#ad4131',linewidths=.55)
title(b,'02   /   核心实物投影、障碍包络与双人轨迹')
fig.suptitle('DAWN I    /    CH01     +     XY SURVEY     /     OFFLINE',fontsize=15)
fig.tight_layout();fig.savefig(q/'Atlas.png',dpi=180);plt.close()
Y,X=np.mgrid[-198:150:.33,-216:121:.33]
fig,axs=plt.subplots(1,2,figsize=(14,8))
for ax,v,t,idx,label in zip(axs,[d['original'],d['v']],[d['oldtri'],d['t']],[4,9],['H   /   修复前','I   /   焊接与坡面修复后']):
 draw(ax,X,Y,terrain(v,t))
 u=ax.scatter(*s[:,:2].T,c=s[:,idx],cmap='inferno',vmin=0,vmax=100,s=6)
 title(ax,label+'   ·   几何法线夹角')
fig.subplots_adjust(right=.88)
fig.colorbar(u,cax=fig.add_axes([.90,.22,.012,.58]),label='degrees')
fig.savefig(q/'Compare.png',dpi=165)
dist=cKDTree(s[:576,:2])
report={}
for k in ['road','structure','trunk','tower','rock','water']:
 v=a[k+'_v'];r,i=dist.query(v[:,:2]);j=r.argmin()
 report[k]=dict(vertices=len(v),nearest_sample_m=float(r[j]),xyz=v[j].tolist(),within_1m=int(sum(r<1)))
print(report)
report['fringe']=len(fringe)
report['inner_p50_p90_max_deg']=np.percentile(s[:576,[4,9]],[50,90,100],axis=0).tolist()
(q/'inventory.json').write_text(json.dumps(report,indent=2))
