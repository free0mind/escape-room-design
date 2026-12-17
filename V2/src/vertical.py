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
    from cues import CUTS
    last=None
    base=TEMP/('tallproof'if proof else 'render/tall')
    base.mkdir(exist_ok=True,parents=True)
    for k in keys:
        act=k[0]=='D';n=int(k[1:]);fr,ct,_,_,_=FRAMING[k]
        p=D['04']/('十二号站_02_压光预演.blend'if act else'空场摄影_02.blend')
        if p!=last:
            b.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False);last=p
            s=b.context.scene
            s.render.resolution_x,s.render.resolution_y=(342,608)if proof else(1080,1920)
            s.render.resolution_percentage=100;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=97
            s.cycles.use_denoising=True;s.cycles.max_bounces=4;s.cycles.diffuse_bounces=2;s.cycles.transmission_bounces=2
            s.cycles.use_animated_seed=False;s.cycles.seed=7192;s.cycles.sample_clamp_indirect=5.5
            s.render.use_persistent_data=True
            pref=b.context.preferences.addons['cycles'].preferences
            if 'METAL'in {e[0]for e in pref.get_device_types(b.context)}:
                pref.compute_device_type='METAL'
                for d in pref.get_devices_for_type('METAL'):d.use=d.type=='METAL'
                s.cycles.device='GPU'
            else:s.cycles.device='CPU'
            s.cycles.use_adaptive_sampling=False
        s.cycles.samples=5 if proof else 11 if act else 10
        start,_,_,_=calc(k,0)
        s.frame_set(start);old=next(m.camera for m in s.timeline_markers if m.camera and m.frame==(n-1)*(240 if act else 120)+1)
        clone=old.copy();clone.data=old.data.copy();s.collection.objects.link(clone)
        clone.data.animation_data_clear();clone.name='9x16 / '+k
        for i in ([0,ct//2,ct-1]if proof else range(ct)):
            dest=base/f'{k}-{i:03d}.jpg'
            if not proof and intact(dest):continue
            now=time.time()
            f,ratio,sx,sy=calc(k,i)
            s.frame_set(f);s.camera=clone
            clone.data.dof.focus_distance=old.data.dof.focus_distance
            clone.data.lens=old.data.lens*ratio
            clone.data.shift_x=sx;clone.data.shift_y=sy
            b.context.view_layer.update()
            assert s.camera==clone and (clone.matrix_world.translation-old.matrix_world.translation).length<.0001
            s.render.filepath=str(base/'hold.jpg')
            b.ops.render.render(write_still=True)
            src=Path(s.render.filepath)
            assert intact(src)
            src.replace(dest)
            print('VERT',k,i,f,old.name,round(time.time()-now,3),flush=True)
if __name__=='__main__':
    a=sys.argv[sys.argv.index('--')+1:];assert a[0]in ('proof','run')
    roll(a[1:]or['K5','K9','K7','D2','D4','D1','D3'],a[0]=='proof')
