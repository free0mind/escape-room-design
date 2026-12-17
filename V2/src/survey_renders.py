"""Render separate corresponding bright and practical-light stills and an overview.
Run with the packed, neutral frame 0 of the principal assembly, after publish.py."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from atelier import *
import cinema as ci
from cues import *
P=D['04'];out=P/'场景图'
args=sys.argv[sys.argv.index('--')+1:]
test='proof'in args
res=1152 if test else 1920
nsample=4 if test else 14
def save(name,cam0,w=0,h=0):
    dest=TEMP/'check'/(name+'.jpg') if test else out/(name+'.jpg')
    if dest.exists() and 'again'not in args:return
    print('STILL',name,flush=True)
    s.camera=cam0
    s.render.resolution_x=w or res;s.render.resolution_y=h or res*9//16
    s.render.resolution_percentage=100;s.render.use_persistent_data=True
    s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=97
    s.render.filepath=str(dest)
    t=time.time()
    b.ops.render.render(write_still=True)
    print('STILL-DONE',name,round(time.time()-t,3),flush=True)
def remove_roof(reveal=True):
    for g in b.data.collections:
        if not g.name.startswith(('95 ','96 ','00 总览')):continue
        hide=reveal if g.name[:2]in ('95','96')else not reveal
        for ob in g.all_objects:
            if ob.type not in ['LIGHT','MESH']:continue
            ob.animation_data_clear()
            ob.hide_render=hide;ob.hide_viewport=hide
def survey():
    global bg
    s.frame_set(0)
    s.timeline_markers.clear()
    s.cycles.samples=nsample;s.cycles.use_denoising=True;s.cycles.max_bounces=4
    s.render.threads_mode='FIXED';s.render.threads=3
    s.cycles.device='CPU'
    if 'metal'in args:gpu(nsample)
    s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.035
    ci.dim('B');remove_roof(True)
    bg=next(n for n in s.world.node_tree.nodes if n.type=='BACKGROUND')
    bg.inputs[0].default_value=(.155,.207,.241,1);bg.inputs[1].default_value=.147
    if 'roof'in args or 'all'in args:
        v=1400 if test else 2880
        save('00_掀顶总装',b.data.objects['CAM-00 · 总装'],v,v*9//16)
        save('00_俯视总装',cam('俯视',(7.5,4.999,27),(7.5,5,1.11),26,15.9),v,v*2//3)
        save('00_西南轴测',cam('轴测',(-5.31,-9.92,17.264),(7.5,5,1.47),26,23.1),v,v*2//3)
    if 'all' not in args and 'rooms'not in args:return
    remove_roof(False)
    for k in 'VNMLU':
        col=b.data.collections[next(c for c in b.data.collections if c.name.startswith(k+' · ')).name]
        for ob in col.all_objects:
            ob.hide_render=True
    pack={}
    for i,(k,T) in enumerate(ci.VIEWNAME.items(),1):
        p0,p1,ln=ci.EYES[k]
        pack[k]=dict(name=T,bright='%02d_%s_检视.jpg'%(i,T),dark='%02d_%s_体验.jpg'%(i,T),eye=p0,aim=p1,lens=ln)
    savej(out/'视点.json',pack)
    for m,flag in [('B','bright'),('D','dark')]:
        ci.dim(m)
        bg.inputs[0].default_value=(.37,.51,.66,1)
        for k,r in pack.items():
            if test and k not in ('H','A','E','X2','C2'):continue
            if 'only'in args and k not in args[args.index('only')+1:]:continue
            s.view_settings.exposure=(.092 if m=='B'else -.27+dict(X=1.11,C=.77,F=.76,W=.63,R=.67,E2=.67,p1=1.,p2=.34,p3=.83,A=.65,H=.34,K=.53,T=.72).get(k,0))
            obj=b.data.objects['CAM-'+k+' / '+r['name']]
            save(r[flag][:-4],obj)
if __name__=='__main__':survey()
