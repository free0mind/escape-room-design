"""Measure the built mesh at the reference pose for plan validation, isolated
exports and cutaway review. Only Blender is used to evaluate modifiers."""
from atelier import *
def survey():
    from mathutils.geometry import convex_hull_2d
    b.context.view_layer.update()
    dg=b.context.evaluated_depsgraph_get()
    for k,a in ASSETS.items():
        allPts=[];faceN=0;triN=0
        for o in parts[k].all_objects:
            if o.type!='MESH':continue
            f=o.evaluated_get(dg);me=f.data
            pts=np.empty((len(me.vertices),3),np.float32)
            me.vertices.foreach_get('co',pts.ravel())
            A=np.asarray(f.matrix_world)
            allPts.append(pts@A[:3,:3].T + A[:3,3])
            faceN+=len(me.polygons);triN+=len(me.loop_triangles)
        vs=np.concatenate(allPts)
        def hull(vs):
            rows=np.unique(np.round(vs[:,:2],3),axis=0)
            if len(rows)<3:return []
            return rows[convex_hull_2d([V(x)for x in rows])].tolist()
        a.update(bbox=np.round([vs.min(axis=0),vs.max(axis=0)],4).tolist(),verts=len(vs),faces=faceN,tris=triN,footprint=hull(vs),low=hull(vs[vs[:,2]<1.92]))
    return ASSETS
if __name__=='__main__':
    import rooms
    rooms.studio()
    savej(TEMP/'geom.json',survey())
