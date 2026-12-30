from pathlib import Path
import numpy as np,sys,json
from matplotlib.tri import Triangulation,LinearTriInterpolator
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt
from matplotlib.colors import LightSource
p=Path(sys.argv[1]);o=p/'ArtSource/DawnJ';out=p/'SurveyJ'
g=np.load(p/'ArtSource/CreekV4/Grade_R2_GuardedV4_geometry.npz')
I=np.load(p/'ArtSource/DawnI/ground.npz')
a,b=[np.load(o/(k+'.npz')) for k in ['Inside','Outside']]
x,y=np.meshgrid(np.arange(-228,139,.48),np.arange(-382,148,.48))
def sample(v,t,mask):
 return LinearTriInterpolator(Triangulation(*v[:,:2].T,t),v[:,2])(x[mask],y[mask]).filled(np.nan)
def grid(u,f,v,t):
 z=np.empty_like(x);mask=(abs(x)<=64)&(abs(y-32)<=80)
 z[mask]=sample(u,f,mask);z[~mask]=sample(v,t,~mask)
 return z
old=grid(g['vertices_m'],g['triangles'],I['v'],I['t'])
new=grid(a['v'],a['t'],b['v'],b['t'])
def shade(z):
 rgb=LightSource(315,42).shade(np.nan_to_num(z,nan=-50),plt.cm.gist_earth,dx=.48,dy=-.48,vmin=-55,vmax=46,blend_mode='soft')
 rgb[np.isnan(z)]=[.96,.96,.94,1];return rgb
for name,sets in [('Ortho',[('Dawn J   /   Ground survey',new)]),('Change',[('I   /   Before',old),('J   /   After',new)])]:
 fig,axs=plt.subplots(1,len(sets),figsize=(8*len(sets),11))
 for ax,(label,z) in zip(np.atleast_1d(axs),sets):
    ax.imshow(shade(z),extent=[-228,139,-382,148],origin='lower')
    ax.set(xlabel='East (m)',ylabel='North (m)',title=label+'     |     XY    /    offline')
 fig.tight_layout();fig.savefig(out/(name+'.png'),dpi=165);plt.close()
fig=plt.figure(figsize=(13,9));ax=fig.add_subplot(projection='3d')
ax.plot_surface(x[::4,::4],y[::4,::4],new[::4,::4],rstride=1,cstride=1,facecolors=shade(new)[::4,::4],linewidth=0,shade=False,antialiased=False)
ax.view_init(39,-53);ax.set_box_aspect((367,530,80));ax.set(xlabel='East (m)',ylabel='North (m)',zlabel='Height (m)',title='Dawn J   /   Survey mesh    +    offline   /   1:1 relief')
fig.savefig(out/'Oblique.png',dpi=160,bbox_inches='tight')
e=np.loadtxt(o/'edges.csv',delimiter=',')
np.savetxt(out/'Residual.csv',e[e[:,4]>5],delimiter=',',header='east,north,z,I_deg,J_deg',fmt='%.5f')
print('residual',sum(e[:,4]>5),'gaps',sum((np.isfinite(old)&~np.isfinite(new)).ravel()))
