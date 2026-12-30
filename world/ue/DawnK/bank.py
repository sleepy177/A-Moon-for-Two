"""Distant sea of clouds. Reuse only the existing WestV2 lowland triangles."""
import numpy as np
from pathlib import Path
o=Path('ArtSource/DawnK')
d=np.load(o/'Wide.npz')
v,t=d['v'],d['t']
x,y,z=v.T
rng=np.random.default_rng(13317)
h=np.zeros(len(x))
for length,amp in [(365,9),(172,7),(88,4.8),(56,2.2),(38,.95)]:
    for angle in rng.uniform(0,2*np.pi,4):
        h+=amp*.39*np.sin(2*np.pi/length*(np.cos(angle)*x+np.sin(angle)*y)+rng.uniform(0,6.28))
height=-44+np.clip(h,-15,13)
# Retain every triangle intersecting the layer and a buried rim.
faces=t[np.min((z-height)[t],axis=1)<2.5]
idx,inv=np.unique(faces,return_inverse=True)
p=v[idx].copy();p[:,2]=height[idx]
faces=inv.reshape(faces.shape)
xyz=p[faces]
n=np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0])
norm=np.column_stack([np.bincount(faces.ravel(),np.repeat(q,3)) for q in n.T])
norm/=np.linalg.norm(norm,axis=1)[:,None]
light=np.clip((height[idx]+60)/31,0,1)[:,None]
color=np.array([.255,.321,.484])+light*np.array([.60,.47,.32])
print(len(faces),np.max(p[:,2]))
np.savez_compressed(o/'CloudBank.npz',v=p,t=faces,n=norm,c=color)
