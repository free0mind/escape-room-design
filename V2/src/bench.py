"""Review the actual saved assemblies using Blender's evaluated geometry.
Samples nominal motion only. The exploded views are intentionally nonphysical."""
import sys,itertools
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from plan import *
import bpy as b,numpy as np,math
from mathutils import Vector as V,Matrix as M
from mathutils.bvhtree import BVHTree
import extract as e
s=b.context.scene
tag=s.name[:2];A=tag=='T1'
dest=TEMP/'bench'/tag;dest.mkdir(exist_ok=True,parents=True)
byid={o.parent['key'][-2:]:o for o in s.objects if o.type=='MESH'}
assert len(s.timeline_markers)==7 and all(z.packed_file for z in b.data.images if z.source=='FILE')
s.frame_set(0)
base={k:o.matrix_world.copy()for k,o in byid.items()}
def world(k):
    o=byid[k];v=o.data.vertices
    m=np.array(o.matrix_world)
    coords=e.raw(v,'co',len(v),'f',3)
    return (coords@m[:3,:3].T)+m[:3,3]
tris={}
for k,o in byid.items():
    o.data.calc_loop_triangles()
    tris[k]=e.raw(o.data.loop_triangles,'vertices',len(o.data.loop_triangles),'i',3).tolist()
def points(k):
    pos=world(k)
    return BVHTree.FromPolygons(pos.tolist(),tris[k],all_triangles=True)
def inspect(f):
    # Restore skirts hidden just for the power-flow camera.
    s.frame_set(f)
    for k in ['04','05','21','23']:
        byid[k].parent.location=(0,0,-.158 if not A and k in ('21','23') else 0)
    b.context.view_layer.update()
    bank={k:points(k)for k in byid}
    diff=byid['20'].matrix_world
    hits={}
    for a,b0 in itertools.combinations(sorted(bank),2):
        def kind(q):return 1 if q in ('09','10')and(A or q=='09') else 2 if int(q)>=20 or q=='10'else 0
        if kind(a)==kind(b0):continue
        n=len(bank[a].overlap(bank[b0]))
        if n:hits[a+'-'+b0]=n
    inner=np.vstack([world(k)for k in ('21','23')])
    outer=world('04')
    edge=world('20')
    return dict(f=f,m=float(diff[2][3] if A else math.atan2(diff[2][1],diff[1][1])),hits=hits,
      side=float(min((.243-np.abs(inner[:,1]).max()),((.578 if A else .555)*1.5-.018-.014)-np.abs(inner[:,0]).max())*1e3),
      lap=float((.247-inner[inner[:,2]<.226,2].max())*1e3))
def inspectall():
    h=[inspect(f)for f in (range(180,421) if 'full' in sys.argv else [1,180,204,232,246,274,286,295,299,303,310,317,325,336,355,392,419])]
    print('SAMPLES',len(h),sorted(set(k for q in h for k in q['hits'])))
    for r in (h[0],min(h,key=lambda k:k['m']),max(h,key=lambda k:k['m'])):print('DETAIL',r)
    savej(dest/'clearance.json',h)
    if 'full' in sys.argv:
        assert not any(q['hits'] for q in h)
        assert all(q['side']>0 and q['lap']>0 for q in h)
    for i in range(180,421):
        s.frame_set(i);ax=byid['20'].parent;in0=byid['09'].parent;out=byid['10'].parent
        assert (abs(in0.rotation_euler.z+2*math.pi*ax.location.z/.016)<.0001 and abs(in0.rotation_euler.z-out.rotation_euler.z)<.0001) if A else abs(2*ax.rotation_euler.x+in0.rotation_euler.x)<1e-6
    print('KINEMATICS OK',tag,len(byid))
def export():
    s.frame_set(0);obj='DK'+tag
    # Add a temporary comparison origin. Never resave the demonstration.
    root=b.data.objects.new('display axis',None);s.collection.objects.link(root)
    root['asset']=obj;root.location=(7.5,5,0)
    for k,o in byid.items():
        a=o.parent
        if a.parent is None:a.parent=root
        a.name='POS-'+k
    e.ROOT=dest
    h=e.export({obj:dict(title=tag+' 动力详模',anchor=list(root.location),yaw=0,category='详模',zone='')})
    for z in h['parts']:
        u,v,c,*q=z
        z[2]='RK-'+tag+'-'+v
        z[1]=tag+'-'+v
    h['pieces']={tag+'-'+k:o.parent['glyph'] for k,o in sorted(byid.items())}
    first={k:o.matrix_world.inverted()for k,o in byid.items()}
    poses=[]
    for t in range(481):
        s.frame_set(t)
        # An observed bank of local transforms. Include every frame, even the turns.
        poses.append([np.array(byid[k].matrix_world@first[k]).T for k in sorted(byid)])
    np.asarray(poses,dtype='<f4').transpose(1,0,2,3).tofile(dest/'poses.f32')
    savej(dest/'header.json',h)
inspectall();export()
