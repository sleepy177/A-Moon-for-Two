import numpy as np,sys,json
from pathlib import Path
from PIL import Image
p=Path(sys.argv[1]);o=p/'ArtSource/DawnJ';d=p/'ArtSource/DawnI'
g=np.load(p/'ArtSource/CreekV4/Grade_R2_GuardedV4_geometry.npz')
r=np.load(o/'Inside.npz');tri=r['t']
assert np.array_equal(tri,g['triangles'])
changed=(r['v'][:,2]!=g['vertices_m'][:,2])[tri].any(1)
shore=np.loadtxt(p/'ArtSource/RillFL13/Rill_FL13_NativePhysShoreline_m.csv',delimiter=',',skiprows=1)
assert abs(shore[:,1:]).max()<8
xyz=r["v"][tri]
dirty=(abs(xyz[:,:,0]).min(1)<=8)&(xyz[:,:,1].max(1)>=-41)&(xyz[:,:,1].min(1)<=83)&changed
assert shore[:,0].min()>-41 and shore[:,0].max()<83
assert not dirty.any()
D=np.load(d/'Hydraulics.npz')
w,b=np.load(p/'I_Rays.npy').transpose(2,0,1)
assert np.allclose(D['depth'],np.where(w>b,w-b,0)) and (w>b).sum()==63570
assert np.allclose((D['s']+D['p'])/2,D['fresnel'])
depth=D['depth']
packed=np.rint(np.clip(depth/.012,0,255)).astype('uint8').view('<u4')
src=p/'Source/DawnWaves';src.mkdir(exist_ok=True)
(src/'BakedDepth.inl').write_text('\n'.join(','.join(str(int(i))+'u' for i in row)+',' for row in packed))
# Incremental material mask outside wet pixels. No change to I water or optical data.
from scipy.ndimage import distance_transform_edt
dist=distance_transform_edt(~(w>b))*.125
Image.fromarray((np.exp(-dist/.39)*255).astype('uint8')).save(o/'Wet.png')
# Flux of the refracted beam under a local depth-dependent wave Jacobian.
# Independently verify conservative CFL, propagation, no land leakage and decay.
a=np.zeros_like(depth);v=a.copy();D=packed.view('uint8')*.012
i,j=np.unravel_index(D.argmax(),D.shape);a[i,j]=.08
edges=[(axis,k,np.minimum(D,np.roll(D,k,axis))) for axis in (0,1) for k in (-1,1)]
peak=0
for step in range(405):
 lap=sum(k*(np.roll(a,dir,axis)-a) for axis,dir,k in edges)
 v=(v+lap*(9.81/90/.125**2)-a*.06)*.984
 a+=v/90
 peak=max(peak,abs(a).max())
 if step==50:spread=int((abs(a)>1e-5).sum())
assert peak<.17 and not a[D==0].any() and spread>10 and abs(a).max()<.002
res=dict(samples=63570,changed_wet_triangles=int(dirty.sum()),CFL=float(np.sqrt(9.81*D.max())/90/.125),spread=spread,peak_m=peak,after_405_m=abs(a).max())
print(res);(p/'SurveyJ/hydro.json').write_text(json.dumps(res))
