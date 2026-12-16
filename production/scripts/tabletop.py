"""Render four documentary views from the checked 70-minute rehearsal file."""
import bpy as b,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from plan import DEPT,BUILD
s=b.context.scene
s.render.use_stamp_filename=False
assert s['guests']==7 and s.frame_end==100800 and len(s.timeline_markers)==101
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=96
s.render.threads_mode='FIXED';s.render.threads=3;s.cycles.samples=10
s.render.resolution_x=2352;s.render.resolution_y=1656;s.render.resolution_percentage=100
for t,c,label in [(2070,0,'3430_合流门前'),(1587,1,'2627_双线同场'),(2594,0,'4314_隔窗错位'),(3833,0,'6353_盆衣换手')]:
    s.frame_set(t*24+1)
    s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('%02d /'%c))
    s.render.filepath=str(DEPT['04']/'场景图'/('排演_'+label+'.jpg'))
    assert 'FINISHED' in b.ops.render.render(write_still=True)

