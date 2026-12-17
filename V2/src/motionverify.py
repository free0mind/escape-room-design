"""Fresh native load and time-space fidelity checks for the two long masters."""
import bpy as b,sys,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from plan import *
D4=D['04']
results={}
S=json.loads((D['02']/'走位/轨迹.json').read_text())
def verify(file,start,last,marks):
    b.ops.wm.open_mainfile(filepath=str(D4/file),load_ui=False,use_scripts=False)
    s=b.context.scene
    assert s.camera and s.frame_start==start and s.frame_end==last and s.render.fps==24 and len(s.timeline_markers)==marks
    assert all(i.packed_file and i.filepath.startswith('//')for i in b.data.images if i.source=='FILE'and i.filepath)
    results[file]={'last':last,'cameras':sum(1 for o in s.objects if o.type=='CAMERA'),'markers':marks}
    return s
s=verify('展示摄影_02.blend',1,696,3)
for f,tag in [(1,'ARCH'),(288,'ARCH'),(289,'CAST'),(504,'CAST'),(505,'DESK'),(696,'DESK')]:
    s.frame_set(f);assert tag in s.camera.name
for prefix in ['内循环_','北侧_','']:
    S=json.loads((D['02']/'走位'/(prefix+'轨迹.json')).read_text())
    file='走位全程_'+prefix+'02.blend'
    s=verify(file,1,100800,186)
    maxdiff=0
    for k,marks in S['paths'].items():
        p=b.data.objects.get('BASE-'+k)or next(o for o in s.objects if o.get('asset')==k)
        evals={f.array_index:f for ly in p.animation_data.action.layers for st in ly.strips for bag in st.channelbags for f in bag.fcurves if f.data_path=='location'}
        for t,x,y in marks:
            F=1+24*t
            d=math.dist((x,y),[evals[i].evaluate(F)for i in (0,1)])
            maxdiff=max(d,maxdiff)
            assert d<.002,(k,t,x,y,d)
    print('MAX DIFF',maxdiff,flush=True)
    results[file]['max_diff_m']=maxdiff
savej(TEMP/'native.extra.json',results)
s.cycles.samples=4;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=90
s.render.resolution_x=1080;s.render.resolution_y=720;s.render.threads_mode='FIXED';s.render.threads=2;s.cycles.device='CPU'
for t in (1604,3079):
    s.frame_set(t*24+1);s.render.filepath=str(TEMP/'check'/('block'+str(t)+'.jpg'))
    b.ops.render.render(write_still=True)
