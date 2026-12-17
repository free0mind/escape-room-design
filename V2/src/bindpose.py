"""Exact Blender bind transforms and rest points for neutral glTF transfer."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from plan import *
import bpy as b
results={}
for name,keys in [('十二号站_02_总装','VNLMU'),('实习生_视线标样','G')]:
    b.ops.wm.open_mainfile(filepath=str(D['04']/(name+'.blend')),load_ui=False,use_scripts=False)
    sc=b.context.scene;sc.frame_set(0);b.context.view_layer.update()
    for k in keys:
        arm=next(o for o in sc.objects if o.type=='ARMATURE'and o.get('tag')==k)
        m=arm.matrix_world
        vals=[]
        for bn in arm.pose.bones:
            vals.append(dict(key=bn.name,p=bn.parent.name if bn.parent else'',rest=[list(v)for v in (m@bn.matrix)],tail=list(m@bn.tail)))
        assert len(vals)==37
        results[k]=vals
        print('RIG',name,k,len(vals))
pt=TEMP/'gpu'/'bind.json'
pt.write_text(json.dumps(results,ensure_ascii=False,separators=(',',':')))
