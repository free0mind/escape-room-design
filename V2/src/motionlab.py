"""Pipeline for independently inspecting a motion take outside the user's session."""
from pathlib import Path
import sys,time
sys.path.insert(0,str(Path(__file__).resolve().parent))
import atelier as a
args=sys.argv[sys.argv.index('--')+1:]
if args[0] not in ('view','render'):a.init()
from atelier import *
import rooms,cinema as ci,performance as pf,measure
from cues import *
def build():
    t=time.time()
    rooms.studio();ci.lights()
    pf.charmap();pf.bake()
    ci.dim('B')
    s.frame_set(0)
    for k in ci.EYES:ci.shot(k)
    savej(TEMP/'geom.json',measure.survey())
    s.camera=b.data.objects['CAM-C2 / '+ci.VIEWNAME['C2']]
    print('GENERATED',round(time.time()-t,3), flush=True)
def quickcheck(sizes):
    mode=sizes[0];ns=sizes[1];frames=list(map(int,sizes[2].split(',')))
    s.cycles.max_bounces=3;s.cycles.diffuse_bounces=1
    w=int(sizes[3])if len(sizes)>3 else 784
    for i in mode:
        ci.dim(i)
        for n in map(int,ns):
            for t in frames:
                s.frame_set(pf.fro(n)+t)
                s.camera=b.data.objects['CAM-POV %02d · '%n+CUTS[n-1][0]]
                jpg(TEMP/('check/%s_%d-%03d.jpg'%(i,n,t)),w,w*9//16,5)
if __name__=='__main__':
    if args[0]=='prep':
        build()
        b.ops.wm.save_as_mainfile(filepath=str(TEMP/'draft.blend'),compress=True)
    quickcheck(args[1:])
