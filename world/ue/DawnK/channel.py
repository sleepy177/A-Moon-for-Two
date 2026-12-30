"""Bend the registered FL13 water and supporting terrain together, in metres."""
import numpy as np
from pathlib import Path
root=Path('ArtSource')
out=root/'DawnK'
# North, thalweg offset, fractional narrowing. Paired stations lock the crossing,
# falls lip and downstream end. Slower outer bends expand into pools.
stations=np.array([(-42,0,0),(-38,0,0),(-32,-1.79,.32),(-23,1.62,.21),
    (-18,1.22,.08),(-10,-1.94,.34),(-5,0,0),(5,0,0),(11,1.84,.34),
    (18,-1.73,.23),(22,-1.28,.11),(30,2.15,.39),(34,1.22,.16),
    (43,-2.13,.4),(50,-.76,.03),(57,2.07,.37),(62,1.14,.13),
    (69,-1.74,.26),(75,0,0),(84,0,0)])
def smooth(x,y):
    i=np.clip(np.searchsorted(stations[:,0],y)-1,0,len(stations)-2)
    a,b=stations[i],stations[i+1]
    u=np.clip((y-a[...,0])/(b[...,0]-a[...,0]),0,1)
    w=u*u*(3-2*u)
    shift=a[...,1]+w*(b[...,1]-a[...,1])
    taper=a[...,2]+w*(b[...,2]-a[...,2])
    # Taper to the unmodified rim, preserving ordered left/right banks.
    return x+(shift-np.clip(x,-4.35,4.35)*taper)*np.clip((5.99-np.abs(x))/1.64,0,1)
def bend(x,y):
    row=np.floor(y)
    return smooth(x,row)*(1-(y-row))+smooth(x,row+1)*(y-row)
def area(v,t):
    q=v[t];e=q[:,1]-q[:,0];f=q[:,2]-q[:,0]
    return e[:,0]*f[:,1]-e[:,1]*f[:,0]
if __name__=='__main__':
    d=np.load(root/'DawnJ/Inside.npz')
    v,t,n,c=(d[k].copy() for k in 'vtnc')
    x,y,z=v.T
    x[:]=bend(x,y)
    ratio=area(v,t)/area(d['v'],t)
    print('minimum signed area ratio',ratio.min(),'folds',sum(ratio<=0))
    if ratio.min()<.02:print(d['v'][t[ratio.argmin()]],v[t[ratio.argmin()]])
    assert ratio.min()>.02
    q=v[t];face=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])
    affected=np.unique(t[(x!=d['v'][:,0])[t].any(1)])
    norms=np.column_stack([np.bincount(t.ravel(),np.repeat(a,3)) for a in face.T])
    n[affected]=norms[affected]/np.linalg.norm(norms[affected],axis=1)[:,None]
    assert np.all(v[abs(x)>=6]==d['v'][abs(x)>=6])
    np.savez_compressed(out/'Inside.npz',v=v,t=t,n=n,c=c)
    y,l,r=np.loadtxt(root/'RillFL13/Rill_FL13_NativePhysShoreline_m.csv',skiprows=1,delimiter=',').T
    l,r=bend(l,y),bend(r,y)
    assert np.all(r>=l) and np.max(np.abs([l,r]))<6
    np.savetxt(out/'shore.csv',np.column_stack((y,l,r)),delimiter=',',header='north_y_m,left_x_m,right_x_m',comments='',fmt='%.9f')
    print('midpoints/width',[(i,round(float(np.interp(i,y,(l+r)/2)),2),round(float(np.interp(i,y,r-l)),2))for i in range(-35,77,5)])
