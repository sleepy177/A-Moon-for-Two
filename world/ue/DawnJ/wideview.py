import numpy as np,sys
from pathlib import Path
from matplotlib.tri import Triangulation,LinearTriInterpolator
from matplotlib import pyplot as plt
from matplotlib.colors import LightSource
p=Path(sys.argv[1]);o=p/'ArtSource/DawnJ'
a=np.load(o/'Inside.npz');b=np.load(o/'Wide.npz')
Y,X=np.mgrid[-1260:1350:1.7,-935:1285:1.7]
z=np.zeros_like(Y)
mask=(abs(X)<=64)&(abs(Y-32)<=80)
for data,m in [(a,mask),(b,~mask)]:
 z[m]=LinearTriInterpolator(Triangulation(*data['v'][:,:2].T,data['t']),data['v'][:,2])(X[m],Y[m]).filled(np.nan)
print('uncovered raster including sea',np.isnan(z[10:-10,10:-10]).sum())
rgb=LightSource(315,45).shade(np.nan_to_num(z,nan=-150),plt.cm.terrain,dx=1.7,dy=-1.7,vmin=-150,vmax=78,blend_mode='overlay')
fig,ax=plt.subplots(figsize=(10,11))
ax.imshow(rgb,extent=[-935,1285,-1260,1350],origin='lower')
ax.set(title='Dawn J     /     Full WestV2 ground   +   elevation     /     offline survey',xlabel='East (m)',ylabel='North (m)')
fig.tight_layout();fig.savefig(p/'SurveyJ/Full.png',dpi=145)
