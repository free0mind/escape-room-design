
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from atelier import *
from book import csvfile
from travelling import travels
from mathutils.bvhtree import BVHTree
from collections import Counter
def assess():
    assert s.frame_end==1440 and len(s.timeline_markers)==12
    assert all(i.packed_file for i in b.data.images if i.source=='FILE')
    s.frame_set(1);v=[];idx=[];labels=[]
    for o in s.objects:
        if o.type!='MESH'or o.hide_render:continue
        d=o.data;d.calc_loop_triangles()
        n=len(v)
        xyz=np.empty(len(d.vertices)*3,'f')
        d.vertices.foreach_get('co',xyz)
        mat=np.array(o.matrix_world)
        pts=xyz.reshape(-1,3)@mat[:3,:3].T+mat[:3,3]
        tris=np.empty(len(d.loop_triangles)*3,'i')
        d.loop_triangles.foreach_get('vertices',tris)
        v.extend(pts.tolist());idx.extend((n+tris.reshape(-1,3)).tolist())
        labels.extend([o.name]*len(d.loop_triangles))
    tree=BVHTree.FromPolygons(v,idx,all_triangles=True)
    bank=[]
    for i,t in enumerate(travels,1):
        points=[];distances=[];angles=[];a=None;close=100;items=Counter()
        for j in range(120):
            s.frame_set((i-1)*120+j+1)
            c=s.camera
            assert '%02d · '%i in c.name
            loc=c.matrix_world.translation
            points.append(tuple(loc))
            d=tree.find_nearest(loc)[-1];close=min(d,close)
            eye=c.matrix_world.to_quaternion();ray=eye@V((0,0,-1))
            hit=tree.ray_cast(loc,ray)
            if hit[-1]is not None:
                distances.append(hit[-1]);items[labels[hit[-2]]]+=1
            if a is not None:angles.append(math.degrees(abs(ray.angle(a))))
            a=ray
        bank.append([i,t[1],round(min(distances),3),round(close,3),round(max(angles),4),len(distances),' '.join(x[0]for x in items.most_common(4))])
        print('SHOT',bank[-1],flush=True)
    csvfile(TEMP/'camera_verify.csv',['镜头','标题','中心最近m','离景最近m','最大帧间角 °','中心命中帧','场中物件'],bank)
    assert min(r[3]for r in bank)>.105 and max(r[4]for r in bank)<1.9
assess()
