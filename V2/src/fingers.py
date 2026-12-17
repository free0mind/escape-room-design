"""Cue the rim on the two fingertips. Revisit the actual low-key negatives
before printing, as projector reads can be very different from working light."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import atelier as a
from atelier import *
import cinema as ci
from cues import CUTS
def switch(light,curve):
    for frame,q in curve:
        key(light.data,frame,'energy',float(q))
def spot(nm,base,p,to,w,color,sp,curve):
    tag='LGT-D.'+nm
    ob=b.data.objects.get(tag)
    if not ob:
        ob=ci.L(nm,p,to,w,color,.067,sp,True)
    else:
        ob.data.animation_data_clear();ob.location=p;ob.rotation_euler=(V(to)-V(p)).to_track_quat('-Z','Y').to_euler()
        ob.data.color=color;ob.data.spot_size=rad(sp);ob.data.shadow_soft_size=.061
    switch(ob,[(base+f,w*z)for f,z in curve]);return ob
def install():
    k=1441
    if s.get('follow_7'):return
    s['follow_7']=True
    for nm,lo,end in [('C',14,20),('C.b',1.65,2.62)]:
        ob=b.data.objects['LGT-D.'+nm];q=ob['native_W']
        ob.data.animation_data_clear()
        initial=q*(.69 if nm=='C'else .185)
        switch(ob,[(k-1,q),(k,initial),(k+51,initial),(k+154,lo),(k+239,lo),(k+240,end),(k+345,end),(k+415,end*.34),(k+479,end*.1)])
    spot('fingers',k,(13.143,3.846,2.241),(13.865,3.298,1.795),15,(.88,.83,.693),21,[(0,0),(86,0),(129,.27),(148,1),(234,1),(239,.64),(240,0)])
    spot('palm',k+240,(12.38,2.46,2.06),(12.967,3.11,1.483),10,(.76,.89,1),24,[(-1,0),(8,0),(45,.89),(99,1),(123,.38),(141,0)])
    spot('through',k+240,(13.38,2.632,2.009),(13.234,3.158,1.538),10,(.52,.84,1),23,[(-1,0),(6,0),(39,.71),(57,.98),(114,1),(139,0)])
def check(inputs):
    ci.dim('D');gpu(6)
    s.render.resolution_x=848;s.render.resolution_y=477
    s.render.resolution_percentage=100;s.render.image_settings.quality=97
    s.render.use_persistent_data=True
    s.cycles.max_bounces=4;s.cycles.diffuse_bounces=2;s.cycles.use_animated_seed=False;s.cycles.seed=7026
    target=TEMP/'lamp_verify';target.mkdir(exist_ok=True)
    for n in inputs:
        tag,fr=n.split('_')
        j=int(tag);s.frame_set((j-1)*240+1+int(fr))
        s.camera=b.data.objects['CAM-POV %02d · '%j+CUTS[j-1][0]]
        s.render.filepath=str(target/(n+'.jpg'))
        b.ops.render.render(write_still=True)
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    install()
    if 'save'in args:
        b.context.preferences.filepaths.save_version=0
        s.frame_set(1612);b.ops.wm.save_as_mainfile(filepath=b.data.filepath,compress=True,relative_remap=False)
    else:check(args)
