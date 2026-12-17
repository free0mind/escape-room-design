"""Native 9:16 camera gate for the promotional cut.
    -P vertical.py -- proof K5 K7 K9 D2 D4 D1 D3
    -P vertical.py -- run   K5 K9 K7 D1 D2 D4 D3
This runs on the published .blends, working entirely in RAM.
"""
import sys,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from plan import *
# roll, starting source frame (zero-based in its local shot), length, focal multiplier,
# and two optical shift pairs in units of the final aperture.
FRAMING={
 'K5':(0,90,(1.47,1.49),(-.116,-.028),(-.012,-.024)),
 'D2':(55,60,(1.2,1.29),(.008,.032),(.077,.078)),
 'K9':(30,60,(1.34,1.47),(.077,.0),(.003,.023)),
 'D4':(108,60,(1.36,1.27),(.167,.043),(.202,.022)),
 'K7':(52,60,(1.29,1.26),(.02,0),(-.04,.024)),
 'D1':(118,60,(1.53,1.43),(.025,.014),(.026,.101)),
 'D3':(78,90,(1.14,1.31),(.165,.033),(.054,.073))}
def calc(k,i):
    st,dt,l,u,v=FRAMING[k];r=i/(dt-1)
    a=r*(.48+.52*r*(3-2*r))
    return int(st+i+1+(int(k[1:])-1)*(120 if k[0]=='K'else 240)),l[0]+(l[1]-l[0])*a,u[0]+(v[0]-u[0])*a,u[1]+(v[1]-u[1])*a
def roll(keys,proof=False):
    import bpy as b
    from plates import intact
    # Use the seven authored scenes. A render can re-evaluate the timeline
    # camera binding even after scene.camera has been changed by hand.
    master=D['04']/'先导摄影_02.blend'
    base=TEMP/('tallproof'if proof else 'render/tall')
    base.mkdir(exist_ok=True,parents=True)
    for k in keys:
        ct=FRAMING[k][1]
        indexes=[0,ct//2,ct-1]if proof else list(range(ct))
        if not proof and all(intact(base/f'{k}-{i:03d}.jpg')for i in indexes):continue
        b.ops.wm.open_mainfile(filepath=str(master),load_ui=False,use_scripts=False)
        s=next(v for v in b.data.scenes if v.get('原始机位')==k)
        b.context.window.scene=s;b.context.view_layer.update()
        cam=s.camera
        assert s.frame_start==calc(k,0)[0] and s.frame_end==calc(k,ct-1)[0]
        assert [m.camera for m in s.timeline_markers if m.camera]==[cam]
        assert s.render.resolution_x==1080 and s.render.resolution_y==1920
        if proof:s.render.resolution_x,s.render.resolution_y=342,608
        s.render.resolution_percentage=100
        s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=97
        s.render.use_persistent_data=True
        pref=b.context.preferences.addons['cycles'].preferences
        if 'METAL'in {e[0]for e in pref.get_device_types(b.context)}:
            pref.compute_device_type='METAL'
            for d in pref.get_devices_for_type('METAL'):d.use=d.type=='METAL'
            s.cycles.device='GPU'
        else:s.cycles.device='CPU'
        if proof:s.cycles.samples=5
        for i in indexes:
            dest=base/f'{k}-{i:03d}.jpg'
            if not proof and intact(dest):continue
            now=time.time()
            f,_,sx,sy=calc(k,i)
            s.frame_set(f)
            assert s.camera==cam and abs(cam.data.shift_x-sx)<1e-5 and abs(cam.data.shift_y-sy)<1e-5
            s.render.filepath=str(base/f'hold-{k}.jpg')
            b.ops.render.render(write_still=True,scene=s.name)
            src=Path(s.render.filepath)
            assert s.camera==cam and intact(src)
            src.replace(dest)
            print('VERT',k,i,f,cam.name,round(time.time()-now,3),flush=True)
if __name__=='__main__':
    a=sys.argv[sys.argv.index('--')+1:];assert a[0]in ('proof','run')
    roll(a[1:]or['K5','K9','K7','D2','D4','D1','D3'],a[0]=='proof')
