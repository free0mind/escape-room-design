"""Run after opening ST12.blend. Mesh snapshot with role and diagnostic focus IDs."""
from pathlib import Path
import sys, numpy as np,bpy as b
sys.path.insert(0,str(Path(__file__).resolve().parent))
from eyes import tests,out,rooms
scene=b.context.scene
out.mkdir(parents=True,exist_ok=True)
skey={'P':3,'F':4,'V':5,'L':6,'M1':7,'M2':8}
def group(ob,case,mw):
    name=ob.name.split('.')[0].removeprefix('GEO-')
    top=ob;bone=None
    while top.parent is not None:
        if top.parent_type=='BONE':bone=top.parent_bone
        top=top.parent
    role=top.get('id','') if top.type=='ARMATURE' else ''
    seat=top.name
    actor=skey.get(role)
    if case=='07H' and seat=='ITEM-H9':return 2 if name in ('Police cuff','Loose glove','Soft finger','Curved tip','Thumb','Buttoned turnup') else 10
    if case in ('07','07H') and seat=='ITEM-H11':return 10
    if seat in ['ITEM-H9','ITEM-H10','ITEM-H11','ITEM-H12','ITEM-H13','ITEM-H14'] and not (case=='08H' and seat=='ITEM-H10'):return -1
    if case=='01':
        if role=='L' and bone in ('forearm.L','palm.L'):return 1
        if role=='V' and bone=='head':return 2
    if case in ('02','05'):
        if name==('Cross brace' if case=='02' else 'Lift arrow') and top.name.startswith('Moving shaft') and .45< mw[2,3]<2.55:return 1
        if case=='02' and role=='F' and bone in ('upperarm.L','forearm.L'):return 2
        if case=='05' and name=='Service lamp' and top.name.startswith('Moving shaft') and .45< mw[2,3]<2.55:return 2
    if case=='03':
        if role=='M1' and bone=='head':return 1
        if role=='M1' and bone in ('palm.L','forearm.L'):return 2
    if case in ('04','08'):
        if role=='L' and bone==('palm.L' if case=='04' else 'palm.R'):return 1
        if case=='04' and role=='F' and bone=='head':return 2
        if case=='08' and seat=='ITEM-P26':return 2
    if case=='06':
        if role=='L' and bone in ('spine','upperarm.L','forearm.L','palm.L'):return 1
        if role=='M1' and bone=='head':return 2
    if case in ('07','07H'):
        if case=='07' and role=='P' and bone=='head':return 1
        if case=='07H' and seat=='ITEM-H6':return 1
        if case=='07' and role=='M2' and bone in ('head','spine'):return 2
    if case=='08H':
        if seat=='ITEM-H10' and ob.parent.name.startswith('H10 · passive wrist'):return 1
        if role=='F' and bone=='head':return 2
    if actor:return actor
    if top.name.startswith('ITEM-G'):return 9
    if top.name.startswith('ITEM-'):return 10
    if top.name.startswith('K backcloth') or top.name.startswith('Moving shaft'):return 11
    return 12

def extract(m):
    case,title,n,f,*_=m
    scene.frame_set(f)
    dg=b.context.evaluated_depsgraph_get()
    _,x,y,X,Y=rooms[n[:2]]
    if y==0:Y=5.72
    else:y=4.28
    lo=np.array([x-.1,y-.1,-.08]);hi=np.array([X+.1,Y+.1,3.45])
    coords=[];roles=[];pieces=[]
    h9=b.data.objects['INSERT · H9']
    h9set=set(h9.instance_collection.all_objects)
    for ob in scene.objects:
        if ob.hide_render or ob.type not in ('MESH','CURVE','FONT'):continue
        ev=ob.evaluated_get(dg);mw=np.array(ev.matrix_world)
        if case=='07H' and ob in h9set:mw=np.asarray(h9.matrix_world)@mw
        if np.abs(np.linalg.det(mw[:3,:3]))<1e-9:continue
        bb=np.asarray(ev.bound_box)@mw[:3,:3].T+mw[:3,3]
        if (bb.max(0)<lo).any() or (bb.min(0)>hi).any():continue
        num=group(ob,case,mw)
        if num<0:continue
        mesh=ev.to_mesh(preserve_all_data_layers=False,depsgraph=dg)
        try:
            mesh.calc_loop_triangles();count=len(mesh.loop_triangles)
            if not count:continue
            p=np.empty(len(mesh.vertices)*3,np.float32);i=np.empty(count*3,np.int32)
            mesh.vertices.foreach_get('co',p);mesh.loop_triangles.foreach_get('vertices',i)
            verts=p.reshape((-1,3))@mw[:3,:3].T+mw[:3,3]
            coords.append(verts[i].reshape((-1,3,3)))
            roles.append(np.full(count,num,np.uint8))
            seat=ob
            while seat.parent is not None:seat=seat.parent
            piece=0
            if seat.name=='ITEM-G5':
                typ=ob.name.split('.')[0].removeprefix('GEO-')
                if typ in ('Cap receiver','Black felt','Well return','Pad cleat'):piece=1
                elif typ in ('Control upright','Channel fold','Signal box pad','Counter plate','Rivet','Cable shield'):piece=2
            if seat.name=='ITEM-H6':piece=3
            if seat.name=='ITEM-H9':piece=4
            if seat.name=='ITEM-H11':piece=5
            pieces.append(np.full(count,piece,np.uint8))
        finally:ev.to_mesh_clear()
    p=np.concatenate(coords).astype(np.float32);g=np.concatenate(roles)
    for i in [1,2]:
        ps=p[g==i].reshape((-1,3))
        assert len(ps),(case,i)
        print(case,i,len(ps),ps.min(0).round(2),ps.max(0).round(2),flush=True)
    np.savez(out/(case+'.npz'),p=p,g=g,parts=np.concatenate(pieces))
for m in tests:extract(m)

# Final in-memory posing study. Nothing is saved over the source scene.
from carrypose import capture
capture()
