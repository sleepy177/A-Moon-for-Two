"""Transfer the WestV2 transition and adjacent ground, no original-core duplication."""
from pathlib import Path
import bpy,sys,json,hashlib,numpy as np
from mathutils.kdtree import KDTree
ring,contract,project=map(Path,sys.argv[sys.argv.index('--')+1:])
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def check(x):
    if not x:raise ValueError('Incorrect terrain inputs or readback')
check(sha(ring)=='48549e9cdbd1266da5eba6a7e2e2be3e224cd9156f18aaba1e6b181cc956a8a0')
check(sha(contract)=='b32da69a41032b22192ebcd94220ce277377d7fd55246603f666a9048eda27d4')
r=np.load(ring)
origins={i['key']:i['origin'] for i in json.loads(contract.read_bytes())['assemblies']}
check(np.allclose(r['anchor'],origins['01']))
out=project/'ArtSource/WestV2'
out.mkdir()
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=str(project/'ArtSource/CreekV4/SM_G421_GuardedMeadow.fbx'))
soil,=bpy.context.selected_objects
def index(v):
    k=KDTree(len(v))
    for i,p in enumerate(v):k.insert(p,i)
    k.balance()
    return k
def boundary(v,t):
    edges=np.sort(np.stack([t,np.roll(t,1,axis=1)],axis=-1).reshape(-1,2),axis=1)
    e,c=np.unique(edges,axis=0,return_counts=True)
    check(max(c)==2)
    return v[np.unique(e[c==1])]
border=boundary(np.array([soil.matrix_world@v.co for v in soil.data.vertices]),
                np.array([p.vertices[:] for p in soil.data.polygons]))
loop=boundary(r['g_ring_vertices'],r['g_ring_faces'])
tree=index(loop)
err=max(tree.find(x)[2] for x in border)
check(len(border)==576 and err<.0001)
dense=index(r['dense_vertices'][np.unique(r['dense_faces'])])
check(sum(dense.find(x)[2]<.0001 for x in loop)==774)
result=dict(origin_m=origins['01'],anchors=origins,inner_vertices=len(border),outer_vertices=774,
            max_inner_delta_m=err,source=sha(ring),tiles={},native=False)
for key in ('g_ring','dense','pond'):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    faces=r[key+'_faces']
    keep,ix=np.unique(faces.ravel(),return_inverse=True)
    pts=r[key+'_vertices'][keep]
    faces=ix.reshape(faces.shape)
    normal=np.cross(pts[faces[:,1]]-pts[faces[:,0]],pts[faces[:,2]]-pts[faces[:,0]])
    if np.median(normal[:,2])<0:faces=faces[:,::-1]
    name='WestV2_'+key
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(pts.tolist(),[],faces.tolist())
    mesh.update()
    check(not mesh.validate())
    col=mesh.color_attributes.new(name='Color',type='FLOAT_COLOR',domain='POINT')
    rgba=np.column_stack((r[key+'_colors'][keep],np.ones(len(pts)))).astype('f')
    col.data.foreach_set('color',rgba.ravel())
    for f in mesh.polygons:f.use_smooth=True
    obj=bpy.data.objects.new(name,mesh)
    bpy.context.collection.objects.link(obj)
    obj.select_set(True)
    path=out/(name+'.fbx')
    bpy.ops.export_scene.fbx(filepath=str(path),use_selection=True,bake_anim=False,axis_forward='-Y',axis_up='Z',colors_type='SRGB')
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=str(path))
    obj,=bpy.context.selected_objects
    back=np.array([obj.matrix_world@v.co for v in obj.data.vertices])
    delta=np.linalg.norm(pts-back,axis=1).max()
    count=len(obj.data.loop_triangles)
    check(delta<.0002 and count==len(faces)*(faces.shape[1]-2) and len(obj.data.color_attributes)==1)
    result['tiles'][name]=dict(sha256=sha(path),triangles=count,error_m=float(delta),
        bounds=[pts.min(0).tolist(),pts.max(0).tolist()])
(out/'registration.json').write_text(json.dumps(result,indent=2))
print(result['tiles'])
