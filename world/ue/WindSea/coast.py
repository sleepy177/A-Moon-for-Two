"""Bake the western Wind Sea cell from the V52 source crop, never alter world heights."""
import hashlib
import json
from pathlib import Path
import sys
import numpy as np
from scipy.spatial import cKDTree
base=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(base/'DawnK' if (base/'DawnK').exists() else base/'ToolsDawnK'))
from ridge_detail import split, smooth

SITE = np.array([562.,3976.,-21.79])
ANCHOR = np.array([1068.52,3752.14,43.67])
SEA = -86.


def surface(d,x,y):
    u=(x-d['x'][0])/(d['x'][1]-d['x'][0])
    v=(y-d['y'][0])/(d['y'][1]-d['y'][0])
    j,i=u.astype(int),v.astype(int)
    u,v=u-j,v-i
    z=d['z']
    return (z[i,j]*(1-np.maximum(u,v))+z[i,j+1]*np.maximum(u-v,0)
            +z[i+1,j]*np.maximum(v-u,0)+z[i+1,j+1]*np.minimum(u,v))


def trail():
    # Hermite interpolation along the existing landing reservation, with
    # an east-facing approach to the masonry steps.
    from scipy.interpolate import CubicSpline
    guides=np.array([[567.,3976.],[572.,3976.],[576.,3980.],[577.,3993.],
                     [577.,4005.],[581.90,4019.],[582.03,4028.],[580.34,4034.],[577.016,4039.111]])
    arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(guides,axis=0),axis=1))]
    return CubicSpline(arc,guides,axis=0,bc_type=((1,[1,0]),(1,[-.604,.699])))(np.arange(0,arc[-1],.08))


def refine_cell(v,t,mark):
    edges,inv=np.unique(np.sort(np.stack((t,np.roll(t,-1,axis=1)),axis=2)
                                .reshape(-1,2),axis=1),axis=0,return_inverse=True)
    use=mark[edges].any(axis=1)
    indices=np.full(len(edges),-1)
    indices[use]=np.arange(use.sum())+len(v)
    return np.vstack((v,v[edges[use]].mean(axis=1))),split(t,indices[inv.reshape(t.shape)])


def bake(root):
    folder=root/'ArtSource/WindSea'
    src=folder/'Coast.npz'
    g=json.loads((folder/'Roots.json').read_text())
    assert hashlib.sha256(src.read_bytes()).hexdigest()==g['source_pin']
    assert np.allclose(g['source_anchor_m'],ANCHOR)
    d=dict(np.load(src))
    x,y=np.meshgrid(d['x'],d['y'])
    h,w=x.shape
    v=np.column_stack([x.ravel(),y.ravel(),d['z'].ravel(),d['colors_after'].reshape(-1,3),
                       d['alpha'].ravel(),d['weights'].reshape(-1,4)])
    index=np.arange(h*w).reshape(h,w)[:-1,:-1].ravel()
    faces=(index[:,None,None]+np.array([[0,w,w+1],[0,w+1,1]])).reshape(-1,3)
    path=trail()
    tree=cKDTree(path)
    centre=surface(d,*path.T)
    grade=np.max(abs(np.diff(centre))/np.linalg.norm(np.diff(path,axis=0),axis=1))
    assert grade<.46
    for r in g['protected_solids']:
        xy=r['xy_m']
        assert tree.query(xy)[0]>r['radius_m']+1.7
        assert np.linalg.norm(SITE[:2]-xy)>r['radius_m']+5.2
    # Preserve macro vertices and the cell border. The new tessellation
    # samples colour and path width, not a different collision grade.
    for level in range(4):
        distance=tree.query(v[:,:2])[0]
        mark=(distance<max(4,12/2**level))|(np.linalg.norm(v[:,:2]-SITE[:2],axis=1)<8)
        if level<2:
            mark|=(v[:,6]*v[:,8]>.18)
        v,faces=refine_cell(v,faces,mark)
    x,y,z=v[:,:3].T
    valid=(x<d['x'][-1]-.01)&(y<d['y'][-1]-.01)
    err=float(abs(surface(d,x[valid],y[valid])-z[valid]).max())
    assert err<1e-6
    rgb=v[:,3:6].copy()
    # Chalk beds tilt inland. Flow streaks and pockets of old oxide break
    # up the bands, then a damp splash zone darkens only the lower cliff.
    strike=z+.093*x-.041*y+1.24*np.sin(.063*y+.015*x)
    streak=np.sin(x*.57+y*.45+.06*z+np.sin(y*.11))
    sediment=.046*np.sin(1.42*strike)+.042*np.sin(.49*strike)+.034*streak
    chalk=v[:,6]*v[:,8]
    rgb*=1+(chalk*(sediment-.24*(1-smooth((z-SEA)/8))))[:,None]
    dist=tree.query(v[:,:2])[0]
    centre_dist=np.linalg.norm(v[:,:2]-SITE[:2],axis=1)
    shoulder=1.05+.14*np.sin(.54*x+.64*y)+.09*streak
    worn=np.maximum(1-smooth((dist-shoulder+.42)/1.20),1-smooth((centre_dist-4.32)/1.35))
    soil=np.array([.385,.277,.153])*(1+.046*streak[:,None])
    rgb+=.86*worn[:,None]*(soil-rgb)
    assert not worn[z<=SEA].any()
    xyz=(v[:,:3]-ANCHOR)*[1,-1,1]
    q=xyz[faces]
    signed=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])[:,2]
    assert signed.min()>0 and abs(signed.sum()*.5-np.ptp(x)*np.ptp(y))<1e-5
    np.savez_compressed(folder/'West.npz',v=xyz,t=faces,c=rgb,wear=worn,trail=(path-ANCHOR[:2])*[1,-1])
    roots=[]
    for row in g['rows']:
        x0,y0=row['source_xyz_m'][:2]
        tier=row['tiers']['mid']
        radius=tier['radius_m']
        if np.hypot(x0-SITE[0],y0-SITE[1])<5.64+radius or tree.query([x0,y0])[0]<1.55+radius:
            continue
        assert abs(float(surface(d,np.array([x0]),np.array([y0]))[0])-row['surface_height_m'])<.0001
        roots.append(dict(mesh=g['assets'][tier['asset']]['node'],yaw=row['yaw_deg'],
                          xyz=([x0,y0,tier['z_m']]-ANCHOR).tolist(),scale=tier['scale_xyz']))
    # Foundation perimeter and first tread on the real two-triangle surface.
    a=np.linspace(0,2*np.pi,721)
    bed=surface(d,SITE[0]+4.20*np.cos(a),SITE[1]+4.20*np.sin(a))-SITE[2]
    assert bed.min()>-1.4 and bed.max()<.22
    access=surface(d,np.full(31,SITE[0]+5.06),SITE[1]+np.linspace(-1.2,1.2,31))
    step=SITE[2]-.065-access
    assert step.min()>=0 and step.max()<.19
    meta=dict(site=(SITE-ANCHOR).tolist(),anchor=ANCHOR.tolist(),sea=SEA-ANCHOR[2],
              roots=roots,source=g['source_pin'],v4=g['assets']['mid']['sha256'])
    (folder/'Placement.json').write_text(json.dumps(meta,separators=(',',':')))
    return dict(triangles=len(faces),height_error_m=err,grass=len(roots),
                trail_m=float(np.linalg.norm(np.diff(path,axis=0),axis=1).sum()),
                max_center_grade=float(grade),foundation_embed_m=[bed.min()+1.4,bed.max()+1.4],
                first_step_m=[step.min(),step.max()])


if __name__=='__main__':
    print(json.dumps(bake(Path.cwd()),indent=2))
