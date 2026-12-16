"""Asset pair triangle overlap screen at the neutral frame. Also checks anchor consistency.
This does not check engineering clearances or cover full containment of one solid in another."""
import bpy as b,sys,json,itertools
from mathutils.bvhtree import BVHTree
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from plan import BUILD,DEPT
import numpy as np
s=b.context.scene;s.frame_set(2040);b.context.view_layer.update()
graph=b.context.evaluated_depsgraph_get()
m=BUILD/'mesh'
source=Path(b.data.filepath).parent if 'audition' in sys.argv else DEPT['04']
items=json.loads((source/'inventory.json').read_text())
def parts(k):
    anchor=s.objects['ITEM-'+k]
    assert max(abs(v-w) for v,w in zip(anchor.location,items[k]['origin_m']))<.0001,(k,anchor.location[:],items[k]['origin_m'])
    g=next(c for c in anchor.users_collection if c.name.startswith('COL-'))
    assert len(g.all_objects)==items[k]['objects']
    for o in g.all_objects:
        if o.type not in ('MESH','CURVE','FONT') or o.hide_render:continue
        ob=o.evaluated_get(graph)
        me=ob.to_mesh()
        try:
            a=np.empty(3*len(me.vertices),np.float32);me.vertices.foreach_get('co',a)
            T=np.array(ob.matrix_world)
            xyz=a.reshape(-1,3)@T[:3,:3].T+T[:3,3]
        finally:ob.to_mesh_clear()
        if not len(xyz):continue
        yield o,xyz.min(0),xyz.max(0)
from mathutils import Vector
import functools
@functools.lru_cache(None)
def bvh(o):
    ev=o.evaluated_get(graph);me=ev.to_mesh()
    try:
        me.calc_loop_triangles();coords=[ev.matrix_world@pt.co for pt in me.vertices]
        return BVHTree.FromPolygons(coords,[t.vertices[:] for t in me.loop_triangles],all_triangles=True)
    finally:ev.to_mesh_clear()
boxes={k:list(parts(k)) for k,v in items.items() if v['room']!='CAST'}
def bounds(seq):
    return (np.min([a for o,a,b in seq],0),np.max([b for o,a,b in seq],0))
h={k:bounds(v) for k,v in boxes.items()}
def check(x,y):return np.minimum(x[1],y[1])-np.maximum(x[0],y[0])
audit={}
for a,c in itertools.combinations(boxes,2):
    d=check(h[a],h[c])
    if min(d)<.0001:continue
    pairs=[]
    for (i,lo,hi),(j,st,en) in itertools.product(boxes[a],boxes[c]):
        delta=check((lo,hi),(st,en))
        if min(delta)<.0001:continue
        hit=len(bvh(i).overlap(bvh(j)))
        if hit:pairs.append([i.name,j.name,np.round(delta*1000,2).tolist(),hit])
    if pairs:print('PAIR',a,c,len(pairs),pairs[:3],flush=True)
    audit[a+' / '+c]=dict(aabb_mm=np.round(d*1000,2).tolist(),hits=pairs)
(BUILD/'pair-screen.json').write_text(json.dumps(audit,indent=2,ensure_ascii=False))
print('Checked nominal frame',len(h),len(audit),'candidate pairs',sum(len(v['hits']) for v in audit.values()),'intersections')
if 'strict' in sys.argv:assert all(not v['hits'] for v in audit.values())
