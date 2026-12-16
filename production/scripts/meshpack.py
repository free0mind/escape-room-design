"""Static viewport for asset review. Read the master at a camera-safe survey frame.
The meshes, bind skeletons, measured origins and authoring names remain in the native .blend files.
Usage: blender -b ST12.blend -P meshpack.py
"""
from pathlib import Path
import bpy as b,sys,json,gzip,base64,math,time
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from plan import BUILD,DEPT
s=b.context.scene;s.frame_set(2040);b.context.view_layer.update()
dg=b.context.evaluated_depsgraph_get()
tmp=BUILD/'mesh';tmp.mkdir(exist_ok=True)
D=DEPT['04'];objects=b.data.objects
items=json.loads((D/'inventory.json').read_text())
pack={};output=bytearray()
from meshstream import encoder
encode=encoder(dg,items,pack,output)
for k,item in items.items():
    if item['room']=='CAST':
        root=next(o for o in s.objects if o.type=='ARMATURE' and o.get('id')==k)
    else:root=objects['ITEM-'+k]
    g=next(c for c in root.users_collection if c.name.startswith('COL-'))
    assert len(g.all_objects)==item['objects']
    encode(k,item['name'],g.all_objects,root)
for code,name,label in [('FRAME','01 Architecture','建筑围护'),('SERVICES','02 Pipework & fittings','管线与配件')]:
    encode(code,label,b.data.collections['COL-'+name].all_objects)
assert len(pack)==len(items)+2
# Gzip separately for standalone browser files; deterministic compression.
(tmp/'manifest.json').write_text(json.dumps(pack,ensure_ascii=False,indent=1))
(tmp/'data.gz').write_bytes(gzip.compress(output,compresslevel=5,mtime=0))
print('Meshes',len(pack),'triangles',len(output)//48,'raw MB',len(output)/1e6,'compressed MB',(tmp/'data.gz').stat().st_size/1e6,flush=True)

