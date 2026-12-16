import bpy as b, os,sys,time
from pathlib import Path
s=b.context.scene
s.render.use_stamp_filename=False
root=Path(__file__).resolve().parents[2]
dest=root/'.build'/os.environ.get('DEST','proof')
dest.mkdir(exist_ok=True,parents=True)
s.render.resolution_x=int(os.environ.get('W','768'));s.render.resolution_y=int(os.environ.get('H',s.render.resolution_x*9//16))
s.render.resolution_percentage=100
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=96
s.render.engine=os.environ.get('ENGINE','CYCLES')
if s.render.engine=='CYCLES':
    c=b.context.preferences.addons['cycles'].preferences
    if os.environ.get('DEVICE','METAL')=='CPU':
        s.cycles.device='CPU'
    else:
        acc=os.environ.get('DEVICE','METAL')
        try:
            c.compute_device_type=acc
            for d in c.get_devices_for_type(acc):d.use=d.type==acc
            s.cycles.device='GPU'
        except (ValueError,TypeError):
            s.cycles.device='CPU'
    s.cycles.samples=int(os.environ.get('SAMPLES',6))
    s.cycles.use_denoising=True;s.cycles.use_adaptive_sampling=False
    s.cycles.max_bounces=3;s.cycles.glossy_bounces=1
else:
    if hasattr(s,'eevee'):s.eevee.taa_render_samples=8
s.render.use_persistent_data=True
lst=[]
for chunk in sys.argv[sys.argv.index('--')+1:]:
    if '-' in chunk:
        st,en=map(int,chunk.split('-'));lst+=list(range(st,en+1))
    else:lst.append(int(chunk))
t=time.time()
for f in lst:
    p=dest/('%04d.jpg'%f)
    if os.getenv('RESUME') and p.exists() and p.stat().st_size>4000:continue
    s.frame_set(f)
    s.render.filepath=str(p)
    if (dest/'PAUSE').exists():break
    if 'FINISHED' not in b.ops.render.render(write_still=True):break
    print('PROOF',f,s.camera.name,round(time.time()-t,3),flush=True)
