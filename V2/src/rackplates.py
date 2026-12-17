"""Two frame-accurate 20 s explanatory films. Run inside headless Blender."""
from pathlib import Path
import bpy as b,sys,time
sys.path.insert(0,str(Path(__file__).resolve().parent))
from plan import *
args=sys.argv[sys.argv.index('--')+1:]
start=time.perf_counter();k=0
for unit in args or ['T1','T2']:
    assert unit in ('T1','T2')
    path=D['05']/('机电演示_'+unit+'.blend')
    b.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    root=TEMP/'render'/unit;root.mkdir(exist_ok=True)
    s=b.context.scene
    assert s.render.fps==24 and s.frame_start==1 and s.frame_end==480
    s.cycles.device='CPU';s.cycles.samples=8;s.cycles.max_bounces=3
    s.render.use_persistent_data=True
    s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=96
    s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100
    s.render.threads_mode='FIXED';s.render.threads=2
    for n in range(1,481):
        p=root/('%04d.jpg'%n)
        if p.exists()and p.stat().st_size>20000:continue
        s.frame_set(n)
        tmp=root/'working.jpg';s.render.filepath=str(tmp)
        t=time.perf_counter();b.ops.render.render(write_still=True);tmp.replace(p);k+=1
        print('RACK',unit,n,s.camera.name,'%.2f / %.2f'%(time.perf_counter()-t,(time.perf_counter()-start)/k),flush=True)
