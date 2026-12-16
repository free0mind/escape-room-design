"""Project only the two archives' actual skinned silhouettes. Projection applied in Blender world coordinates.
calc_matrix_camera and the character bone matrices are taken at recorded frames, no rotoscoping.
"""
import bpy as b
import numpy as np
from pathlib import Path
s=b.context.scene;s.frame_set(817)
d=Path(__file__).resolve().parents[2]/'.build/tape'
rigs={q['id']:q for q in s.objects if q.type=='ARMATURE'}
dg=b.context.evaluated_depsgraph_get()
def getgeo(id):
    items=[];tri=[];offset=0
    for o in rigs[id].users_collection[0].all_objects:
        if o.hide_render or o.type not in ('CURVE','MESH'):continue
        ev=o.evaluated_get(dg)
        try:
            mesh=ev.to_mesh(depsgraph=dg);mesh.calc_loop_triangles()
            nt=len(mesh.loop_triangles);nv=len(mesh.vertices)
            if not nt:continue
            vs=np.empty(nv*3,dtype=np.float32);indices=np.empty(nt*3,dtype=np.int32)
            mesh.vertices.foreach_get('co',vs);mesh.loop_triangles.foreach_get('vertices',indices)
            items.append((o,np.concatenate([vs.reshape((-1,3)),np.ones((nv,1))],axis=1)))
            tri.append(indices.reshape((-1,3))+offset);offset+=nv
        finally:ev.to_mesh_clear()
    return items, np.vstack(tri),[]
actors={k:getgeo(k) for k in ['L','M2']}
for frame in range(817,1141):
    s.frame_set(frame)
    cam=s.camera
    assert cam.name.startswith('REC P14')
    pcam=np.asarray(cam.calc_matrix_camera(dg,x=720,y=540)@cam.matrix_world.inverted())
    for id,(items,tri,coords) in actors.items():
        vert=[vs@(pcam@np.asarray(o.evaluated_get(dg).matrix_world)).T for o,vs in items]
        clip=np.vstack(vert)
        vp=clip[:,:2]/np.maximum(clip[:,3:],.003)
        screen=np.rint((vp*[720,-540]+[720,540])).clip(-22000,22000).astype(np.int16)
        coords.append(screen)
    if frame%75==0:print('matte',frame,flush=True)
for k,(items,tri,coords) in actors.items():
    np.savez(d/(k+'.npz'),tri=tri,xy=np.stack(coords))
    print(k,len(tri),len(coords))

