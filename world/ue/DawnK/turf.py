"""Sample the same linear vertex palette that export_k writes into the FBX."""
import hashlib
import json
from pathlib import Path
import struct
import sys

import numpy as np
from matplotlib.tri import LinearTriInterpolator, Triangulation
from scipy.spatial import cKDTree


def sample(inner, points):
    mesh = Triangulation(*inner['v'][:, :2].T, inner['t'].copy())
    rgb = np.stack([LinearTriInterpolator(mesh, channel)(*points.T).filled(np.nan)
                    for channel in inner['c'].T], axis=1)
    return rgb


def bake(inner, wide, roots):
    xy, indices = np.unique(np.rint(roots[:, :2]*1000).astype('<i4'), axis=0, return_index=True)
    rgb = sample(inner, roots[indices, :2])
    fringe = ~np.isfinite(rgb).all(axis=1)
    # The outer mesh includes vertical skirts. Use the closest 3D vertex for
    # fringe roots, so duplicate XYs at a cliff cannot select the valley floor.
    if fringe.any():
        _, near = cKDTree(wide['v']).query(roots[indices[fringe]])
        rgb[fringe] = wide['c'][near]
    if not np.isfinite(rgb).all():
        raise ValueError('Invalid terrain palette')
    # One additional float per HISM instance. 7 bits/channel stays exact
    # in float32 and leaves the five existing wind parameters untouched.
    packed = np.rint(rgb.clip(0,1)*127).astype(int) @ [16384,128,1]
    return b''.join(struct.pack('<iiI', x, y, code) for (x,y), code in zip(xy,packed))


if __name__ == '__main__':
    sys.path.insert(0, str(Path.cwd()))
    import dawn_k
    _, placements = dawn_k.preflight()
    roots = np.array([m for k in dawn_k.ground.LIST for m in placements[k]])[:, :3, 3]
    folder = Path('ArtSource/DawnK')
    data = bake(np.load(folder/'Inside.npz'), np.load(folder/'Wide.npz'), roots)
    out = folder/'RootPalette.bin'
    out.write_bytes(data)
    manifest = folder/'pins.json'
    pins = json.loads(manifest.read_bytes())
    pins[out.name] = hashlib.sha256(data).hexdigest()
    manifest.write_text(json.dumps(pins, indent=2))
    print(len(roots), 'grass instances,', len(data)//12, 'palette entries')
