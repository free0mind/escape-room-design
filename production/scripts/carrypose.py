"""Read-only render study. Repose the F rig in a discarded Blender instance after
the main optics snapshots. Both wrists follow opposite rims in world coordinates."""
import bpy as b, numpy as np
from mathutils import Vector
from math import sqrt,radians
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from eyes import out
def capture():
    scene=b.context.scene
    scene.frame_set(1777)
    rig=next(o for o in scene.objects if o.type=='ARMATURE' and o.get('id')=='F')
    pieces=[]
    for o in scene.objects:
        if o.type not in ('MESH','CURVE','FONT') or o.hide_render:continue
        top=o
        while top.parent is not None:top=top.parent
        if top==rig:pieces.append(o)
    rig.animation_data_clear()
    rig.location=(0,0,0);rig.rotation_euler=(0,0,radians(90))
    for pb in rig.pose.bones:pb.matrix_basis.identity();pb.rotation_quaternion=(1,0,0,0)
    b.context.view_layer.update()
    def place(side,sgn,z):
        names=['upperarm.'+side,'forearm.'+side,'palm.'+side]
        bones=[rig.pose.bones[k] for k in names]
        l1,l2=[rig.data.bones[k].length for k in names[:2]]
        inv=rig.matrix_world.inverted();base=bones[0].head.copy()
        wrist=Vector((.29,sgn*.236,z+.106))
        goal=inv@wrist-base;v=goal.normalized();d=goal.length
        assert abs(l1-l2)<d<l1+l2,(d,l1,l2)
        dot=(l1*l1-l2*l2+d*d)/(2*d)
        bias=inv.to_3x3()@Vector((-.12,sgn*.015,-1))
        elbow=base+v*dot+(bias-v*v.dot(bias)).normalized()*sqrt(l1*l1-dot*dot)
        hand=inv.to_3x3()@Vector((1,-sgn*.13,-.34))
        for pb,vec in zip(bones,(elbow-base,base+goal-elbow,hand)):
            rest=rig.data.bones[pb.name].matrix_local.to_quaternion()
            q=pb.parent.matrix.to_quaternion()@rig.data.bones[pb.parent.name].matrix_local.to_quaternion().inverted()@rest
            pb.rotation_mode='QUATERNION'
            pb.rotation_quaternion=q.inverted()@(q@Vector((0,1,0))).rotation_difference(vec.normalized())@q
            b.context.view_layer.update()
        assert (rig.matrix_world@bones[-1].head-wrist).length<.0003
    poses={}
    for height in (1229,1279,1329,1379,1429):
        for side,sgn in [('L',1),('R',-1)]:place(side,sgn,height*.001)
        dg=b.context.evaluated_depsgraph_get()
        vertices=[]
        for ob in pieces:
            ev=ob.evaluated_get(dg);mw=np.array(ev.matrix_world)
            mesh=ev.to_mesh(preserve_all_data_layers=False,depsgraph=dg)
            try:
                mesh.calc_loop_triangles();count=len(mesh.loop_triangles)
                if not count:continue
                p=np.empty(len(mesh.vertices)*3,np.float32);i=np.empty(count*3,np.int32)
                mesh.vertices.foreach_get('co',p);mesh.loop_triangles.foreach_get('vertices',i)
                v=p.reshape((-1,3))@mw[:3,:3].T+mw[:3,3]
                vertices.append(v[i].reshape((-1,3,3)))
            finally:ev.to_mesh_clear()
        cloud=np.concatenate(vertices).astype(np.float32)
        poses[str(height)]=cloud
        print('P26 test',height,len(cloud),cloud.min((0,1)).round(3),cloud.max((0,1)).round(3),flush=True)
    np.savez(out/'carry.npz',**poses)
if __name__=='__main__':capture()
