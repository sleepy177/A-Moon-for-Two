"""Dawn Garden. Metres, east X, north Y, datum at the bridge."""
import os
import json
from math import sin, cos, hypot, exp
from pathlib import Path

OUT = Path(os.environ.get('WORLD','/workspace/World'))
paths = [
    [(-24,-32),(-23,-24),(-16,-17),(-14,-9),(-7,0),(-3,0)],
    [(19,-30),(18,-23),(12,-14),(13,-9),(6,0),(3,0)],
    [(6,0),(12,5),(16,13),(23,18),(24,24),(19,32),(15,38),(11,45),(11,51),(15,56),(21,61),(27,69),(30,77),(30,94)],
    [(24,24),(34,25),(40,32),(35,39),(23,42),(15,38)],
    [(16,13),(9,19),(7,25),(12,30),(19,32)]
]
def smooth(t):
    t = min(1,max(0,t))
    return t*t*(3-2*t)

def road(x,y):
    best=1e6
    for route in paths:
        for (a,b),(c,d) in zip(route,route[1:]):
            u,v=c-a,d-b
            t=max(0,min(1,((x-a)*u+(y-b)*v)/(u*u+v*v)))
            best=min(best,(x-a-t*u)**2+(y-b-t*v)**2)
    return best**.5

def rise(y):
    return max(0,y-4)*.135 if y<76 else 9.72

def height(x,y):
    # The cut beneath each bridge is part of the mesh.
    bank=smooth((5.7-abs(x))/2.3)
    fall=smooth((y-79)/2)*smooth((91-y)/2)
    contour=sin(.19*x+.09*y)*1.3+sin(.21*y-.15*x)*.72+cos(.47*x+.4*y)*.27+sin(x*1.32-y*.4)*.09
    border=max(0,abs(x-1)-42,-y-34,y-98)
    h=rise(y)+smooth((road(x,y)-1.6)/6)*(contour+border**1.34*.32)
    return h-(8+max(0,-y*.11))*bank-15*fall

if __name__=='__main__':
    import numpy as np
    g=np.array([[height(x,y) for x in range(-64,65)] for y in range(-48,113)])
    payload=dict(paths=paths,z=g.round(4).tolist(),bounds=[-64,-48,64,112])
    (OUT/'game/terrain.json').write_text(json.dumps(payload))
    # Native UE Landscape, 127 quads x 2 components, metres -> unsigned R16.
    from PIL import Image
    for key,func in {
      'Dawn':height,
      'Loch':lambda x,y: -2+max(0,abs(x+8*sin(y*.06))-14)**1.32*.25+1.8*sin(y*.13+x*.07)+2*cos(x*.15),
      'Basalt':lambda x,y: .12*x+15*smooth((x-15+4*sin(y*.21))/3)+sin(.36*y)*.42,
      'Spring':lambda x,y: .05*y+6*(sin(x*.07)*cos(y*.06))**2-9*exp(-((x/15)**2+(y/19)**2)),
    }.items():
        z=np.array([[func(i*.5-63.5,j*.625-47.375) for i in range(255)] for j in range(255)])
        Image.fromarray(np.clip(np.rint(z*128+32768),0,65535).astype('<u2')).save(OUT/f'ue/{key}Height.png')
