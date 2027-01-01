"""Run against the unmodified placement inputs and baked K terrain, outside UE."""
import json
from pathlib import Path
import sys
import numpy as np
from scipy.spatial import cKDTree

root = Path.cwd()
sys.path.insert(0, str(root))
import dawn_k
import garden_k
from turf import sample

folder = root/'ArtSource/DawnK'
inside, wide = [np.load(folder/(k+'.npz')) for k in ('Inside','Wide')]
x,y,z = inside['v'].T
rim = (abs(x)>63.999) | (abs(y-32)>79.999)
dist, indices = cKDTree(wide['v']).query(inside['v'][rim])
assert len(indices)==576 and dist.max()<.0001
for channel in 'nc':
    assert np.allclose(inside[channel][rim],wide[channel][indices],atol=1e-6,rtol=0)
palette = garden_k.read_palette(root)
catalog, placements = dawn_k.preflight()
roots = np.array([m for key in dawn_k.ground.LIST for m in placements[key]])[:,:3,3]
codes = np.array([palette[round(x*1000),round(y*1000)] for x,y,z in roots],dtype=np.float32)
decoded = np.floor(codes[:,None]/np.array([16384,128,1],dtype=np.float32))%128/127
expected = sample(inside,roots[:,:2])
outer = ~np.isfinite(expected).all(axis=1)
expected[outer] = sample(wide,roots[outer,:2])
error = abs(decoded-expected).max()
assert error<=.5/127+1e-6
print(json.dumps(dict(shared=len(indices),max_gap_m=float(dist.max()),roots=len(roots),
                      outer=int(outer.sum()),max_rgb_error=float(error),
                      extra_float_bytes=codes.nbytes),indent=2))
