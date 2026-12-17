"""Blender 5.2 background frame worker. Specify a saved V2 assembly before -P.
The cache is resumable after a normal quit. Does not touch the open GUI.
-- BD 12345678 1920 10 first(0) last(239)
A released light-specific .blend also works. In that case use exactly ONE
mode and append 'native'. For isolated review, use 'review native'.
"""
import sys,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import atelier as a
from atelier import *
from cues import *
import cinema as ci
def intact(path):
    if not path.exists() or path.stat().st_size<900:return False
    with path.open('rb')as f:
        f.seek(-2,2)
        return f.read()==b'\xff\xd9'
def run(args):
    modes,ids,w,ns,lo,hi=args[:6];w,ns,lo,hi=map(int,(w,ns,lo,hi))
    native='native' in args[6:]
    if native:
        expected={'B':'掀顶总装','D':'压光预演'}
        assert modes in expected and s.name.endswith(expected[modes]),(s.name,modes)
    foldername=next((arg for arg in args[6:]if arg!='native'),'render')
    root=TEMP/foldername;t0=time.time()
    s.render.image_settings.file_format='JPEG';s.render.image_settings.color_mode='RGB'
    s.render.resolution_percentage=100;s.render.resolution_x=w;s.render.resolution_y=w*9//16
    s.render.image_settings.quality=97;s.render.use_persistent_data=True
    s.cycles.use_denoising=True;s.cycles.max_bounces=4;s.cycles.diffuse_bounces=2;s.cycles.transmission_bounces=2
    s.cycles.use_animated_seed=False;s.cycles.seed=7026
    s.cycles.sample_clamp_indirect=5.5
    j=0
    for mode in modes:
        if not native:
            if mode=='D':
                import fingers
                fingers.install()
            ci.dim(mode)
        gpu(ns if mode=='B'else max(5,ns-2))
        for n in map(int,ids):
            folder=root/(mode+str(n));folder.mkdir(exist_ok=True,parents=True)
            c=b.data.objects['CAM-POV %02d · '%n+CUTS[n-1][0]]
            for k in range(lo,hi+1):
                frame=(n-1)*240+k+1
                dst=folder/('%04d.jpg'%k)
                if intact(dst):continue
                t=time.time();s.frame_set(frame);s.camera=c
                s.render.filepath=str(dst.with_name('next.jpg'))
                b.ops.render.render(write_still=True)
                sf=Path(s.render.filepath)
                assert intact(sf),sf
                sf.replace(dst);j+=1
                print('ST12',mode,n,k,frame,round(time.time()-t,3),'avg',round((time.time()-t0)/j,3),flush=True)
    print('DONE',j,round(time.time()-t0),flush=True)
if __name__=='__main__':run(sys.argv[sys.argv.index('--')+1:])
