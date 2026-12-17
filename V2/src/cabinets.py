
"""Collect precisely the independent 1:1 props distributed to the user.
Normalize positions for the small GPU shelf; individual native scenes remain unchanged."""
import bpy as b,numpy as np,sys,re
from pathlib import Path
sys.path.insert(0,str(Path(__file__).absolute().parent))
from plan import *
b.ops.wm.read_factory_settings(use_empty=True)
import extract
from mathutils import Vector as V
extract.ROOT=TEMP/'gpu/desk'
extract.ROOT.mkdir(exist_ok=True)
P=D['04'];s=b.context.scene
data={}
for pt in ['手持与替件','片场道具']:data.update(json.loads((P/(pt+'.json')).read_text()))
mats={}
def objcenter(k,o):
    points=[d.matrix_world@V(p)for d in o.all_objects if d.type=='MESH'for p in d.bound_box]
    q=np.asarray(points)
    return q.min(axis=0),q.max(axis=0)
loaded={}
for k,z in data.items():
    with b.data.libraries.load(str(P/z['file']),link=False)as(fr,to):
        to.collections=['ASSET · '+k]
    node=to.collections[0];assert node
    loaded[k]=node
    s.collection.children.link(node)
    for ob in node.all_objects:
        if ob.type!='MESH':continue
        for index,mt in enumerate(list(ob.data.materials)):
            tag=re.sub(r'\.\d\d\d$','',mt.name)
            if tag not in mats:mats[tag]=mt
            else:ob.data.materials[index]=mats[tag]
for tag,m in mats.items():
    m.name=tag
    for n in m.node_tree.nodes:
        if n.type=='TEX_IMAGE':
            assert (P/'贴图'/Path(n.image.filepath).name).is_file(),(n.image.filepath,tag)
s.frame_set(0);b.context.view_layer.update()
for k,z in data.items():
    node=loaded[k];root=next(o for o in node.all_objects if o.get('asset')==k)
    q,r=objcenter(k,node);mid=(q+r)*.5
    origin=np.array([7.5,5.,1.5])
    dst=origin-mid
    root.location=V(dst)
    z['home']=z['anchor'];z['home_yaw']=z['yaw']
    z['anchor']=dst.tolist();z['yaw']=0
    z['target']=origin.tolist();z['bbox']=[(q+dst).tolist(),(r+dst).tolist()];z['size']=(r-q).tolist()
    z['shelf']=True
    for o in node.all_objects:
        if o.type=='MESH':assert not o.hide_render
s.frame_set(0);b.context.view_layer.update()
meta=extract.export(data)
for k,z in meta['objects'].items():
    a=data[k]
    z.update(a)
    assert z['range'][3]==a['tris']*3,(k,z['range'][3],a['tris'])
    z['elev']=52 if z['size'][2]<max(z['size'][:2])*.38 else 18
savej(extract.ROOT/'header.json',meta)
print('SHELF',len(meta['objects']),meta['tex'],flush=True)
