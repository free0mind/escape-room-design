"""Check the camera doubles against the actual native shutter, receiver and side cassette.
Frame samples only. These checks are not an engineering assessment."""
from pathlib import Path
import bpy as b,numpy as np,sys,json,math
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).resolve().parent))
from plan import BUILD,DEPT
s=b.context.scene;s.frame_set(2040)
pivot=Vector((7.72,5.897,1.08))
hand=s.objects['INSERT · H9']
body=s.objects['ITEM-H6']
def collection(k):
    root=s.objects['ITEM-'+k]
    return next(c for c in root.users_collection if c.name.startswith('COL-')).all_objects
def geo(k):
    # world-space template in frame 2040
    graph=b.context.evaluated_depsgraph_get()
    vs=[];indices=[];n=0
    for ob in collection(k):
        if ob.type not in ('CURVE','MESH') or ob.hide_render:continue
        if ob.name.startswith('GEO-Tick'):continue  # outside insert area
        ev=ob.evaluated_get(graph);me=ev.to_mesh()
        try:
            me.calc_loop_triangles()
            vs.extend([ev.matrix_world@v.co for v in me.vertices])
            indices.extend([tuple(n+i for i in x.vertices)for x in me.loop_triangles])
            n=len(vs)
        finally:ev.to_mesh_clear()
    return vs,indices
def surf(m,mat=None):
    pts,tri=m
    if mat is not None:pts=[mat@p for p in pts]
    xyz=np.asarray(pts)
    return BVHTree.FromPolygons(pts,tri,all_triangles=True),xyz.min(0),xyz.max(0)
def intersects(a,c):
    if min(np.minimum(a[2],c[2])-np.maximum(a[1],c[1]))<=.0001:return False
    return bool(a[0].overlap(c[0]))
caps=geo('H6');hands=geo('H9')
post=surf(geo('H11'));bay=surf(geo('G5'))
zero=body.matrix_world.inverted()
data={}
for f in range(1577,1681):
    s.frame_set(f);b.context.view_layer.update()
    assert not any(o.hide_render for o in collection('H6') if o.type=='MESH')
    cap=surf(caps,body.matrix_world@zero)
    assert min(cap[1][1],post[1][1])>=5.73 and max(cap[2][1],post[2][1])<=6.12
    assert not intersects(cap,post) and not intersects(cap,bay),('cap',f)
    assert hand.hide_render==(f<1598)
    info=dict(z=round(float(body.location.z),6),contact=round(float(cap[1][2]-.593),6))
    assert info['contact']>=-.00002
    if f>=1598:
        mat=hand.matrix_world.copy()
        assert (mat@pivot-pivot).length<.0001
        palm=surf(hands,mat)
        assert palm[1][1]>5.73 and palm[2][1]<6.12,(palm[1],palm[2])
        for other,k in ((post,'handle'),(cap,'cap'),(bay,'frame')):
            assert not intersects(palm,other),('arm',k,f)
        info.update(angle=round(math.degrees(-hand.rotation_euler.y),4),finger=[round(v,5) for v in mat@Vector((7.72,5.897,.634))])
    data[f]=info
assert min(f for f,v in data.items() if v['contact']<.00001)==1588
print('Window clearance passed at',len(data),'frames. Pivot visible at',sum('angle' in v for v in data.values()),'frames.',flush=True)
(BUILD/'window7-check.json').write_text(json.dumps(data))

