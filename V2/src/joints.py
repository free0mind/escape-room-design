"""Extract each real armature's rest drawing in world space at frame 0."""
from pathlib import Path
import sys,bpy as b
sys.path.insert(0,str(Path(__file__).resolve().parent))
from plan import *
result={}
for path,keys in [('十二号站_02_总装.blend','VNLMU'),('实习生_视线标样.blend','G')]:
    b.ops.wm.open_mainfile(filepath=str(D['04']/path),load_ui=False,use_scripts=False)
    s=b.context.scene;s.frame_set(0);b.context.view_layer.update()
    for k in keys:
        a=next(o for o in s.objects if o.type=='ARMATURE'and o.get('tag')==k)
        def world(p):return [round(z,7)for z in a.matrix_world@p]
        result[k]=[dict(name=j.name,parent=j.parent.name if j.parent else '',a=world(j.head),b=world(j.tail))for j in a.pose.bones]
        assert len(result[k])==37
        print('ARM',k,result[k][2])
(D['04']/'交互/关节.js').write_text('window.Rest='+json.dumps(result,ensure_ascii=False,separators=(',',':'))+';\n')
