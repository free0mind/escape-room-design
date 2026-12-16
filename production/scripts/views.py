"""Player eyes and survey perspectives, rendered directly from the assembled set."""
import bpy as b,os,sys,time,json,math
from pathlib import Path
from mathutils import Vector as V
sys.path.insert(0,str(Path(__file__).resolve().parent))
from plan import BASE,BUILD,DEPT
s=b.context.scene
s.render.use_stamp_filename=False
out=BUILD/os.getenv('DEST','pano');out.mkdir(exist_ok=True,parents=True)
folder=DEPT['04']/'场景图';folder.mkdir(exist_ok=True)
s.render.resolution_percentage=100;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=94
s.render.engine='CYCLES'
acc=os.getenv('DEVICE','METAL')
c=b.context.preferences.addons['cycles'].preferences
try:
    c.compute_device_type=acc
    for d in c.get_devices_for_type(acc):d.use=d.type==acc
    s.cycles.device='GPU'
except (TypeError,ValueError):s.cycles.device='CPU'
s.cycles.samples=int(os.environ.get('SAMPLES',16))
s.cycles.use_denoising=True;s.cycles.use_adaptive_sampling=False
s.cycles.max_bounces=3;s.cycles.glossy_bounces=1
s.render.use_persistent_data=True
def render(file,w,h):
    if os.getenv('RESUME') and file.exists() and file.stat().st_size>10000:return
    if (out/'PAUSE').exists():sys.exit()
    s.render.resolution_x=w;s.render.resolution_y=h
    s.render.filepath=str(file)
    if 'FINISHED' not in b.ops.render.render(write_still=True):raise RuntimeError(file)
    print('IMAGE',file.name,flush=True)
arg=sys.argv[sys.argv.index('--')+1:]
frames=[105,357,626,865,1102,1330,1549,1777]
if 'stills' in arg:
    w=int(os.getenv('W',2320))
    for nm,f in [('00_鸟瞰',2050),('00_西南轴测',1948),('00_东南轴测',2130),('R1_接风站',2202),('R2_下行罐笼',2304),('R3_调度室',2400),('R4_隔离病房',2490),('R5_回升舱',2578),('R6_北闸站',2693)]:
        if 'roomonly' in arg and not nm.startswith(('R1','R4')):continue
        if 'changed' in arg and not nm.startswith(('00','R3')):continue
        s.frame_set(f);render(folder/(nm+'.jpg'),w,w*9//16)
    for i,f in enumerate(frames):
        if 'bright' in arg or ('changed' in arg and i not in (2,3,7)):continue
        s.frame_set(f);render(folder/('POV%02d_暗场.jpg'%(i+1)),w,w*9//16)
if 'matched' in arg:
    # Keep the actual player's lens, tilt, pose, shutter phase and eyeline.
    # Only swap light powers and expose wall dress for bright inspection.
    w=int(os.getenv('W',2560))
    s.frame_set(2202)
    for li in [o.data for o in s.objects if o.type=='LIGHT']:
        power=li.energy;li.animation_data_clear();li.energy=power
    for o in b.data.collections['COL-10 Set dressing · bright inspection'].all_objects:
        if o.type!='EMPTY':
            if o.animation_data:o.animation_data_clear()
            o.hide_render=False
    for i,f in enumerate(frames):
        s.frame_set(f);b.context.view_layer.update()
        assert s.camera==sorted(s.timeline_markers,key=lambda m:m.frame)[i].camera
        render(folder/('POV%02d_明场.jpg'%(i+1)),w,w*9//16)
if 'sphere' in arg:
    w=int(os.getenv('W',4096))
    s.frame_set(2202)
    lights=[o.data for o in s.objects if o.type=='LIGHT']
    bright=[li.energy for li in lights]
    dark={}
    for ff in frames:
        s.frame_set(ff)
        dark[ff]=[li.energy for li in lights]
    for li in lights:li.animation_data_clear()
    cams=[x.camera for x in sorted(s.timeline_markers,key=lambda c:c.frame)]
    cam=b.data.cameras.new('360 / Artist check');cam.type='PANO';cam.panorama_type='EQUIRECTANGULAR'
    cam.clip_start=.025;cam.clip_end=160
    eye=b.data.objects.new('EYE / 01',cam);s.collection.objects.link(eye);eye.rotation_euler.x=math.pi*.5
    for marker in list(s.timeline_markers):s.timeline_markers.remove(marker)
    cfg={}
    for i,f in enumerate(frames):
        if 'sample' in arg and i not in [0,3,7]:continue
        ref=cams[i]
        for mode in (['review'] if 'bright' in arg else ['show','review']):
            s.frame_set(f)
            eye.location=ref.matrix_world.translation.copy();s.camera=eye
            v=ref.matrix_world.to_quaternion()@V((0,0,-1))
            cfg[i+1]=dict(position=[round(x,3) for x in eye.location],frame=f,yaw=round(math.atan2(v.x,v.y),6),pitch=round(math.asin(v.z),6))
            for o in b.data.collections['COL-10 Set dressing · bright inspection'].all_objects:
                if o.type!='EMPTY':
                    if o.animation_data:o.animation_data_clear()
                    o.hide_render=mode=='show'
            for li,power in zip(lights,bright if mode=='review' else dark[f]):li.energy=power
            b.context.view_layer.update()
            if i or 'changed' not in arg:render(out/(str(i+1)+'_'+mode+'.jpg'),w,w//2)
    (out/'eyes.json').write_text(json.dumps(cfg,ensure_ascii=False,indent=2))
print('VIEWS DONE',flush=True)
