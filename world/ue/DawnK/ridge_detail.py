"""Refine only under-sampled scenic faces against the three licensed V5 grids."""
from pathlib import Path
import sys
import json
import numpy as np
from scipy.interpolate import RegularGridInterpolator


def smooth(x):
    x = np.clip(x, 0, 1)
    return x*x*(3-2*x)


def load_grids(root):
    sys.path.insert(0, str(root/'Tests'))
    from GardenPrototypes import unpack_glb, xyz, access
    grids = []
    for path in sorted((root/'ArtSource/V5/UE_Transfer').glob('*ScenicOnly.glb')):
        doc, buf = unpack_glb(path.read_bytes())
        attr = doc['meshes'][0]['primitives'][0]['attributes']
        pts = xyz(access(doc, buf, attr['POSITION']))
        x, ix = np.unique(pts[:,0], return_inverse=True)
        y, iy = np.unique(pts[:,1], return_inverse=True)
        h = np.full((len(x), len(y)), -np.inf)
        np.maximum.at(h, (ix,iy), pts[:,2])  # exclude the vertical skirts
        assert np.isfinite(h).all()
        grids.append(RegularGridInterpolator((x,y), h, bounds_error=False, fill_value=-np.inf))
    assert len(grids) == 3
    return grids


def elevations(grids, p):
    return np.maximum.reduce([grid(p[:,:2]) for grid in grids])


def split(triangles, mid):
    # Rotate each face so a single split edge is AB or a single intact edge
    # is CA. Neighbours always share the exact same midpoint index.
    result = []
    for tri, cuts in zip(triangles, mid):
        a,b,c = tri
        x,y,z = cuts
        if x<0 and y<0 and z<0:
            result.append(tri)
        elif min(x,y,z)>=0:
            result.extend(((a,x,z),(x,b,y),(z,y,c),(x,y,z)))
        else:
            if x<0 or (y<0 and z>=0):
                if y>=0:
                    a,b,c,x,y,z = b,c,a,y,z,x
                else:
                    a,b,c,x,y,z = c,a,b,z,x,y
            assert x>=0 and z<0
            if y<0:
                result.extend(((a,x,c),(x,b,c)))
            else:
                result.extend(((a,x,c),(x,b,y),(x,y,c)))
    return np.asarray(result, dtype=triangles.dtype)


def refine(v,t,n,c,grids):
    # Keep all original vertices, ground contacts and the lowland cloud boundary.
    edges, inv, count = np.unique(np.sort(np.stack((t,np.roll(t,-1,axis=1)),axis=2)
                                .reshape(-1,2),axis=1),axis=0,return_inverse=True,return_counts=True)
    mid = v[edges].mean(axis=1)
    allow = (count==2) & (v[edges,2].min(axis=1)>10) & (np.linalg.norm(mid[:,:2]-[0,32],axis=1)>205)
    allowed = np.flatnonzero(allow)
    src = elevations(grids,mid[allowed])
    # V5 is feathered into WestV2. Transfer curvature only where both endpoints
    # already follow the source, never raise a new wall across a blend zone.
    ends = edges[allowed]
    fit = abs(elevations(grids,v)[ends]-v[ends,2]).max(axis=1)
    delta = src-mid[allowed,2]
    chosen = np.isfinite(src) & (fit<1.5) & (abs(delta)>.65)
    idx = allowed[chosen]
    adjust = np.clip(delta[chosen],-6,6)*smooth(1-fit[chosen]/1.5)
    add = mid[idx].copy()
    add[:,2] += adjust
    lookup = np.full(len(edges),-1,dtype=int)
    lookup[idx] = np.arange(len(add))+len(v)
    faces = split(t,lookup[inv.reshape(t.shape)])
    assert len(faces)==len(t)+2*len(add)
    p = np.vstack((v,add))
    q = p[faces]
    area = np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])
    assert (area[:,2]>0).all()
    normals = np.column_stack([np.bincount(faces.ravel(),weights=np.repeat(axis,3),
                              minlength=len(p)) for axis in area.T])
    normals /= np.linalg.norm(normals,axis=1,keepdims=True)
    changed = np.unique(faces[(faces>=len(v)).any(axis=1)])
    original = np.ones(len(v),bool)
    original[changed[changed<len(v)]] = False
    normals[:len(v)][original] = n[original]
    colors = np.vstack((c,c[edges[idx]].mean(axis=1)))
    # Broad bedding dips toward the east. Use local curvature for shaded
    # clefts and exposed ledges. No runtime texture or extra material slot.
    x,y,h = p.T
    rise = np.bincount(faces.ravel(),weights=p[np.roll(faces,-1,axis=1),2].ravel()) / np.bincount(faces.ravel())-h
    exposure = np.tanh(-rise*.25)
    layer = h+.115*x-.048*y+2.4*np.sin(.034*y+.012*x)
    strata = .06*np.sin(.43*layer)+.035*np.sin(.91*layer+.026*y)
    steep = smooth((.93-normals[:,2])/.45)
    pale = smooth((h-22)/70)
    stone = np.array([.225,.245,.285])+pale[:,None]*[.195,.17,.125]
    shale = np.array([.142,.212,.152])+pale[:,None]*[.175,.133,.123]
    rock = shale+(stone-shale)*steep[:,None]
    rock *= (1+steep*strata+.14*exposure)[:,None]
    weight = smooth((h-8)/23)*smooth((np.hypot(x,y-32)-190)/40)
    colors += (rock-colors)*weight[:,None]
    assert np.isfinite(normals).all() and (colors>=0).all() and (colors<=1).all()
    stats = dict(original_faces=len(t),faces=len(faces),inserted=len(add),
                 before_mae_m=float(abs(delta[chosen]).mean()),
                 after_mae_m=float(abs(delta[chosen]-adjust).mean()),
                 max_correction_m=float(abs(adjust).max()),recoloured=int((weight>0).sum()))
    return dict(v=p,t=faces,n=normals,c=colors), stats


if __name__ == '__main__':
    root = Path.cwd()
    path = root/'ArtSource/DawnK/Wide.npz'
    source = np.load(path)
    if len(source['t']) != 356374:
        raise ValueError('Expected unrefined Dawn K Wide terrain')
    mesh, stats = refine(*(source[k] for k in 'vtnc'),load_grids(root))
    np.savez_compressed(path,**mesh)
    print(json.dumps(stats,indent=2))
