import numpy as np,sys,json,hashlib
from scipy.ndimage import distance_transform_edt,gaussian_filter,gaussian_filter1d,map_coordinates
from PIL import Image
from pathlib import Path
p=Path(sys.argv[1]);o=p/'ArtSource/DawnI'
def save(k,a):
 Image.fromarray(np.rint(np.clip(a,0,1)*255).astype('uint8')).save(o/(k+'.png'))
w,b=np.load(p/'I_Rays.npy').transpose(2,0,1)
wet=w>b
depth=np.where(wet,w-b,0)
shore=distance_transform_edt(wet)*.125
# Follow the signed FL13 corridor south, bend towards the thalweg.
y=82-(np.arange(1024)+.5)*.125
r,l,h=np.loadtxt(p/'ArtSource/RillFL13/Rill_FL13_NativePhysShoreline_m.csv',skiprows=1,delimiter=',').T
curve=gaussian_filter1d(np.interp(y,r,(l+h)*.5),12)
dx=np.gradient(curve,.125)[:,None]*np.ones_like(depth)
dy=np.ones_like(dx)
flow=np.stack([dx,dy],2)/np.hypot(dx,dy)[:,:,None]
save('Hydro',np.dstack([flow*.5+.5,depth/8,shore/6]))
# Unpolarized dielectric Fresnel at cos(theta), air to fresh water.
mu=np.linspace(0,1,1024);n=1.333;ct=np.sqrt(1-(1-mu*mu)/n**2)
rs=((mu-n*ct)/(mu+n*ct))**2;rp=((n*mu-ct)/(n*mu+ct))**2
F=(rs+rp)/2
fixed=np.rint(F*65535).astype('uint16')
save('Interface',np.tile(np.stack([(fixed>>8)/255,(fixed&255)/255,rp],1)[None],(4,1,1)))
stored=np.asarray(Image.open(o/'Interface.png'))[0].astype(float)
lut_error=float(np.max(abs((stored[:,0]*256+stored[:,1])/65535-F)))
assert lut_error<.000008
# Periodic 4 m wave patch. Forward refracted rays, bilinear flux splat.
N=512;Y,X=np.mgrid[:N,:N];z=np.zeros_like(X,float)
rng=np.random.default_rng(298)
for k in [3,7,14]:
 for phi in rng.uniform(0,2*np.pi,5):
    i,j=np.rint(k*np.array([np.cos(phi),np.sin(phi)]))
    z+=.012/k*np.sin(2*np.pi*(i*X+j*Y)/N+rng.random()*6.28)
normal=np.stack([(np.roll(z,1,a)-np.roll(z,-1,a))*N/8 for a in (1,0)]+[np.ones_like(z)],2)
normal/=np.linalg.norm(normal,axis=2,keepdims=True)
ray=np.array([.62,.75,-.21]);ray/=np.linalg.norm(ray)
cos=-(normal@ray)[:,:,None]
tr=ray/n+(cos/n-np.sqrt(1-(1-cos*cos)/n**2))*normal
layers=[]
for d in [.25,.85,2.4]:
 uv=np.stack([X,Y],2)-d*N/4*tr[:,:,:2]/tr[:,:,2:]
 base=np.floor(uv).astype(int);f=uv-base;energy=np.zeros_like(z)
 for i in (0,1):
    for j in (0,1):
        np.add.at(energy,((base[:,:,1]+j)%N,(base[:,:,0]+i)%N),abs(1-i-f[:,:,0])*abs(1-j-f[:,:,1]))
 assert abs(energy.mean()-1)<1e-7
 layers.append(gaussian_filter(energy,1.5+d,mode='wrap')[::2,::2]/4)
save('Focus',np.stack(layers,2))
np.savez_compressed(o/'Hydraulics.npz',depth=depth,shore=shore,flow=flow*wet[:,:,None],fresnel=F,s=rs,p=rp)
assert np.all(np.diff(F)<=0) and np.allclose(np.linalg.norm(flow,axis=2),1)
report=dict(lut_error=lut_error,wet=int(wet.sum()),max_depth_m=depth.max(),max_shore_m=shore.max(),F0=F[-1],grazing=F[0],uphill_rows=int(np.sum(np.diff(np.nanmedian(w[wet.any(axis=1)],axis=1))>0.01)),textures={k.name:hashlib.sha256(k.read_bytes()).hexdigest() for k in o.glob('*.png')})
print(report);(o/'water.json').write_text(json.dumps(report,indent=2))
