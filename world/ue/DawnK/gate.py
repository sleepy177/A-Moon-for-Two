"""Sample actual FL16 faces, retaining only soil-rooted and stone-backed leaves."""
from pathlib import Path
import sys,json,numpy as np
sys.path.insert(0,str(Path.cwd()/'Tests'))
from VineContacts import leaves,bvh,fbx,Vector
root=Path('ArtSource').resolve()
out=root/'DawnK'
gate=bvh(*fbx(root/'MoonGateFL16/MoonGateFL16Visual.fbx'))
soil=bvh(*fbx(out/'Inside.fbx'))
def grade(p):return soil.ray_cast((p[0],p[1],30),(0,0,-1),60)[0].z
rng=np.random.default_rng(3219)
library=leaves()
rows=[]
for x,y,sign in [(13.46,13,-1),(18.54,13,1),(27.46,76,-1),(32.54,76,1)]:
    for face in [(0,-1,0),(sign,0,0),(0,1,0)]:
        n=np.array(face,dtype=float)
        t=np.cross([0,0,1],n)
        for trial in range(28):
            key=rng.choice(list(library))
            v,tri,_,leaf=library[key]
            start=np.array([x,y,grade([x,y])+.38])+n*1.45+t*rng.uniform(-.24,.24)
            hit,normal,i,_=gate.ray_cast(start,-n,1.45)
            if hit is None or normal.dot(Vector(n))<.96:continue
            r=np.array(normal);a=np.cross([0,0,1],r);a/=np.linalg.norm(a)
            up=np.cross(r,a)
            angle=rng.uniform(-.33,.33)
            axes=np.column_stack([(a*np.cos(angle)+up*np.sin(angle))*rng.uniform(.32,.66),-r*.115,
                                   (up*np.cos(angle)-a*np.sin(angle))*rng.uniform(.5,1.14)])
            p=np.array(hit)+r*(.013-(v@axes.T@r).min())
            q=leaf@axes.T+p
            shift=min(q[:,2]-[grade(point)for point in q])+.031
            p[2]-=shift;q[:,2]-=shift
            if bvh(v@axes.T+p,tri).overlap(gate):continue
            visible=[pt for pt in q if pt[2]>grade(pt)]
            if len(visible)<100:continue
            support=[gate.ray_cast(pt,-r,.104)[3] for pt in visible]
            if None in support or min(support)>.038:continue
            m=np.eye(4);m[:3,:3]=axes;m[:3,3]=p
            rows.append(dict(key=str(key),matrix=m.tolist(),support=len(support),max_gap=max(support)))
            break
print(len(rows),'patches',sum(m['support']for m in rows),'supported leaves')
assert rows
(out/'gate.json').write_text(json.dumps(rows))
