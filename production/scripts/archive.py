"""Re-stage four existing armatures in two witnessed recordings. 12 fps source, 4:3.
Blender -b ST12.blend -P archive.py -- test|write|render
"""
import bpy as b, sys,os
from mathutils import Vector as V,Quaternion as Q,Euler
from math import *
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from plan import BUILD,DEPT
d=BUILD/'tape';d.mkdir(exist_ok=True)
s=b.context.scene;s.frame_set(2480);s.timeline_markers.clear()
for o in list(b.data.objects):
    if o.animation_data:o.animation_data_clear()
    if o.type=='LIGHT':
        o.data.animation_data_clear()
        o.hide_render=True
    if o.name.startswith('K backcloth'):o.location.z=-12
    if 'Louver' in o.name:o.hide_render=True
    if o.name.startswith('ITEM-H'):o.location.z=-10
for o in b.data.collections['COL-10 Set dressing · bright inspection'].all_objects:o.hide_render=True
screen=b.data.objects['K backcloth R3']
screen.location.z=0;screen.scale=(1,1,1)
if s.world.node_tree:s.world.node_tree.animation_data_clear()
crew={o['id']:o for o in s.objects if o.type=='ARMATURE'}
for n,rig in crew.items():
    rig.location=(0,0,-12);rig.rotation_euler=(0,0,0)
    for p in rig.pose.bones:
        p.rotation_mode='QUATERNION'
        p.rotation_quaternion=Q()
def link(name,data,pt):
    o=b.data.objects.new(name,data);s.collection.objects.link(o);o.location=pt;return o
def look(o,pt):
    o.rotation_mode='QUATERNION'
    q=(V(pt)-o.location).to_track_quat('-Z','Y')
    if q.dot(o.rotation_quaternion)<0:q.negate()
    o.rotation_quaternion=q
def cam(name,frame,p,target,lens):
    a=b.data.cameras.new(name);a.lens=lens;a.clip_start=.03
    ob=link('REC '+name,a,p);look(ob,target);s.timeline_markers.new(name,frame=frame).camera=ob
    return ob
def light(name,p,pt,w,size,color):
    a=b.data.lights.new(name,'AREA');a.energy=w;a.shape='DISK';a.size=size;a.color=color
    ob=link('PRACTICAL '+name,a,p);look(ob,pt)
light('ward',(11.1,7.19,2.54),(11.87,8.17,1.14),74,1.29,(1,.87,.61))
light('cot',(12.40,9.30,1.86),(11.71,7.7,.81),112,.69,(.56,.91,1))
light('bounce',(13.5,7.38,1.64),(11.92,8.3,1.2),20,.82,(1,.68,.47))
light('sump',(11.72,5.47,2.96),(11.87,4.73,1.21),85,.58,(.47,.83,1))
light('door',(13.12,4.66,1.83),(11.65,5.15,.64),9,.43,(.47,.83,1))
light('pipe',(10.49,4.54,1.26),(11.91,5.06,.64),23,.41,(.73,1,.92))
# Handset used by the father close to the bed. One camera drifts to the feet in a continuous take.
p22=cam('P22 / 1990',1,(12.44,6.39,1.5),(11.8,8.08,1.2),54)
fps=12;cut=1+68*fps;end=cut+27*fps-1
p14=cam('P14 / 2000',cut,(12.09,3.48,2.43),(11.94,5.07,1.14),19)
s.camera=p22
def smooth(x):
    p=max(0,min(x,1));return p*p*(3-2*p)
def S(t,a,b):return smooth((t-a)/(b-a))
def curve(t,items):
    p=items[0][1]
    for (u,a),(v,z) in zip(items,items[1:]):
        p+=(z-a)*S(t,u,v)
    return p
def key(o,k,v):
    setattr(o,k,v);o.keyframe_insert(k,frame=f)
def stage(n,p,deg=0):
    rig=crew[n];key(rig,'location',p);key(rig,'rotation_euler',(0,0,radians(deg)))
prev={}
def setq(r,name,q):
    if (r,name) in prev and prev[r,name].dot(q)<0:q.negate()
    prev[r,name]=q
    key(r.pose.bones[name],'rotation_quaternion',q)
def bend(n,bone,x=0,y=0,z=0):
    r=crew[n];rest=r.data.bones[bone].matrix_local.to_quaternion()
    setq(r,bone,rest.inverted()@Euler(tuple(map(radians,[x,y,z]))).to_quaternion()@rest)
def limb(n,side,goal,pole,tip,leg=False):
    r=crew[n]
    data=r.data.bones
    names=[key+'.'+side for key in (('thigh','shin','foot') if leg else ('upperarm','forearm','palm'))]
    a,bone,c=[data[k] for k in names]
    base=a.head_local
    rot=r.rotation_euler.to_quaternion().inverted()
    pt=rot@(V(goal)-r.location)-base
    upper,lower=a.length,bone.length
    v=pt.normalized();dist=max(abs(upper-lower)+.001,min(upper+lower-.001,pt.length))
    ad=(upper**2-lower**2+dist**2)/(2*dist)
    off=V(pole);j=v*ad+(off-v*off.dot(v)).normalized()*sqrt(max(upper**2-ad**2,0))
    # Preserve the natural twist of each bone relative to its parent as the two-link chain bends.
    accum=Q()
    for name,tgt in zip(names,[j,v*dist-j,V(tip)]):
        rest=data[name].matrix_local.to_quaternion()
        basis=accum@rest
        if leg and name==names[-1]:
            dest=rest
        else:dest=(basis@V((0,1,0))).rotation_difference(tgt.normalized())@basis
        setq(r,name,basis.inverted()@dest)
        accum=dest@rest.inverted()
cart=b.data.objects['ITEM-P20'];basin=b.data.objects['ITEM-P21']
cart.location=(11.29,7.78,0);cart.rotation_euler=(0,0,0)
for i in list(range(0,68*fps,2))+[68*fps-1]:
    f=1+i;t=i/fps
    # six attempts to take a step, and no seventh. Hold support between each.
    times=[40,45,50,54,58,62]
    dlt=.262;fy=[8.24,8.24];h=[0.,0.]
    for j,landing in enumerate(times):
        r=j%2;prog=S(t,landing-1.65,landing)
        fy[r]+=(8.24-(j+1)*dlt-fy[r])*prog
        h[r]+=.056*sin(pi*prog)
    y=(fy[0]+fy[1])*.5-.027
    x=12.02+.032*(fy[1]-fy[0])/dlt
    stage('L0',(x,y,-.019-.026*S(t,35,39)+.015*sin((8.21-y)*2*pi/dlt)))
    for k,sign in enumerate([-1,1]):
        limb('L0','L' if k else 'R',(12.02+.122*sign,fy[k],.102+h[k]),(0,-1,0),(0,-1,-.1),True)
    bend('L0','head',curve(t,[(0,-2),(2,11),(3,4),(5,-4),(8,16),(17,12),(20,5),(21,14),(22,-2),(26,0),(31,15),(36,21)])+sin(t*2)*2,3,-24+20*S(t,28,36)+5*sin(.91*t))
    # Anya stands in the crop, only the cuff and hand need to read.
    slide=.37*S(t,29,34);stage('F',(11.24-slide,8.20,0),20)
    bend('F','head',24+3*cos(t*.7),6,33)
    bend('F','forearm.R',-29)
    dx=.29*(1-S(t,4.8,6.9))+slide
    key(basin,'location',(11.604-dx,7.89,.934))
    key(cart,'location',(11.31-slide,7.77,0))
    taps=sum(exp(-((t-u)/.093)**2) for root,spd in [(7,1.79),(15,1.08)] for u in [root+k*spd for k in (0,.468,1.116,1.315,1.477,1.98,2.123,2.274,2.381,2.488,2.645)])
    retract=S(t,17.6,18.7)
    limb('F','L',(11.38-dx-.09*retract,7.98+.016*retract,1.191+.073*retract-.064*taps),(.9,.1,-.88),(.67,-.36,-.42))
    raised=S(t,12.3,16.4)-S(t,20.48,21.0)
    close=S(t,4,8)-S(t,23,28)
    swing=(fy[1]-fy[0])/dlt
    limb('L0','R',(x-.244-.094*close,y-.131-.096*close+.12*swing,.797+.418*close+.17*raised),(-.4,.45,-1),(-.11,-.19,-1+1.9*raised))
    limb('L0','L',(x+.255,y-.131-.139*swing,.816+.025*sin(2*t)),(.7,.52,-1),(.07,-.29,-1))
    move=S(t,29,38)
    key(p22,'location',(12.65+.044*sin(t*.32)+1.588*move,6.63+.009*sin(2*t)+.79*move,1.45+.021*cos(t*.43)-1.15*move))
    look(p22,(11.784+.233*move+.040*sin(t*.4),8.086-.417*move+.245*S(t,61.8,65.2)+.009*cos(1.3*t),1.142+.017*sin(t)-.886*move))
    p22.keyframe_insert('rotation_quaternion',frame=f)
    key(p22.data,'lens',54+4*sin(t*.58)-7*move)
# Monochrome security camera, the live pair act against an archived body, never crossing the audience.
for i in list(range(0,27*fps,2))+[27*fps-1]:
    f=cut+i;t=i/fps
    mx=curve(t,[(0,10.38),(4,10.76),(6.6,11.13),(13.4,11.21),(17.4,11.45),(19,11.47),(20.8,11.58),(21.58,11.1),(23.2,10.03),(24.4,9.26)])
    lx=curve(t,[(0,14.32),(14,14.1),(17,13.71),(18.95,13.35),(20.45,13.17),(21.82,12.65),(23.45,12.24),(26,12.25)])
    stage('M2',(mx,4.878+.059*sin(t),.002),89+7*cos(t*1.71))
    stage('L',(lx,5.066,.003),-92+4*cos(t))
    bend('M2','head',-5+10*sin(t*1.7)+14*S(t,20.8,21.4),6,7*cos(t*2))
    bend('M2','spine',-7+4*sin(t*.9)+23*S(t,20.9,21.42))
    bend('M2','upperarm.R',-29+19*sin(2*t));bend('M2','forearm.R',-32)
    bend('M2','upperarm.L',-15-21*sin(2*t));bend('M2','forearm.L',-47)
    bend('L','head',-6+9*sin(t*1.55),1,4+12*S(t,23,26))
    for sign,side in [(-1,'L'),(1,'R')]:
        bend('L','thigh.'+side,10*sign*sin(lx*13))
        bend('L','shin.'+side,8+6*sign*sin(lx*13))
        bend('M2','thigh.'+side,10*sign*sin(mx*12))
        bend('M2','shin.'+side,3+5*sign*sin(mx*12))
    push=curve(t,[(0,0),(15.5,0),(18.92,.94),(20.43,.77),(21.22,1),(22.6,.97),(25,.11)])
    limb('L','L',(lx-.34-.642*push,4.784,.809+.516*push),(.68,.55,-.87),(.03,-.24,-1+1.80*push))
    bend('L','upperarm.R',-15-9*sin(lx*8));bend('L','forearm.R',-18-24*push)
s.frame_start=1;s.frame_end=end;s.render.fps=12;s.render.fps_base=1
s.frame_set(165)
s.render.resolution_x=720;s.render.resolution_y=540;s.render.resolution_percentage=100
s.render.engine='CYCLES';s.render.use_persistent_data=True;s.cycles.samples=int(os.getenv('SAMPLES',6))
s.cycles.max_bounces=2;s.cycles.glossy_bounces=1;s.cycles.use_denoising=True;s.cycles.use_adaptive_sampling=False
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=94;s.render.filepath='//archive_'
args=sys.argv[sys.argv.index('--')+1:]
if 'write' in args:
    b.context.preferences.filepaths.save_version=0
    b.ops.wm.save_as_mainfile(filepath=str(DEPT['04']/'ST12_旧带源镜头.blend'),compress=True)
c=b.context.preferences.addons['cycles'].preferences;dev=os.getenv('DEVICE','METAL')
try:
    c.compute_device_type=dev
    for di in c.get_devices_for_type(dev):di.use=di.type==dev
    s.cycles.device='GPU'
except (TypeError,ValueError):s.cycles.device='CPU'
def render(f):
    file=d/f'{f:04d}.jpg'
    if os.getenv('RESUME') and file.exists() and file.stat().st_size>2100:return
    if (d/'PAUSE').exists():sys.exit()
    s.frame_set(f);s.render.filepath=str(file)
    if 'FINISHED' not in b.ops.render.render(write_still=True):raise RuntimeError(file)
    print('TAPE',f,s.camera.name,flush=True)
if 'plate' in args:
    s.frame_set(cut+12)
    for r in crew.values():
        if r.animation_data:r.animation_data_clear()
        r.location.z=-16
    s.render.filepath=str(d/'plate.jpg');b.ops.render.render(write_still=True)
if 'test' in args:
    for j in [1,101,217,253,397,469,534,625,717,783,cut+40,cut+172,cut+230,cut+251,cut+257,cut+288]:render(j)
if 'render' in args:
    for j in range(1,end+1):render(j)

