
"""Auxiliary visitor and cycle library for the live browser blocking view.
Motion envelopes here describe a viewing aid. No root change ever enters the
timed marks. Support soles follow an approximately linear ground stroke."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).absolute().parent))
args=sys.argv[sys.argv.index('--')+1:]
if args[0]=='make':import publish as pub
from atelier import *
import people as pp,extract as ex
from collections import defaultdict
R=TEMP/'gpu/players'
R.mkdir(exist_ok=True,parents=True)
GUEST=D['04']/'实习生_视线标样.blend'
def poseflat(a):return np.stack([np.array(x,dtype='f')for x in ex.bones(a)])
def ik(arm,side,y,z,roll=0):
    # Forward/back pitch in local YZ plane. Nonzero measured thigh and
    # calf offsets are taken from each armature, with the soles held flat.
    bn=arm.data.bones
    lv=[bn[n+side].head_local for n in('thigh','calf','foot')]
    A,B,C=lv
    a=B-A;c=C-B
    la=math.hypot(a.y,a.z);lb=math.hypot(c.y,c.z)
    dz=z+C.z-A.z;dy=y+C.y-A.y
    q=min(la+lb-.000004,math.hypot(dz,dy));q=max(q,abs(la-lb)+.000004)
    elev=math.atan2(dy,-dz)
    p1=elev-math.acos(max(-1,min(1,(q*q+la*la-lb*lb)/(2*q*la))))
    p2=elev+math.acos(max(-1,min(1,(q*q+lb*lb-la*la)/(2*q*lb))))
    a1=math.degrees(p1-math.atan2(a.y,-a.z))
    a2=math.degrees(p2-math.atan2(c.y,-c.z))
    return (a1,a2-a1,roll-a2)
def sub(arm,j=0,phase='idle',v=0,animate=False):
    tag=arm['tag'];std=tag in 'VNG';g=tag=='G';crypt=tag=='U'
    off={'M':.59,'U':.23,'L':.716,'V':.82}.get(tag,1)
    w=(v*2*pi)
    f=j if animate else None
    pp.idle(arm,f)
    d={};bb=arm.pose.bones['root']
    if crypt:bb.location=(0,-.105,0)
    else:bb.location=(0,0,0)
    if phase=='step' and not crypt:
        # 0..1 full left/right gait cycle. Forward is negative Y.
        bounce=(.016+.018*(cos(w)**2))*off
        bb.location.y=-bounce
        d['spine']=(4 if std else 8,1.4*sin(w),2.3*cos(w))
        d['chest']=(2.8+1.22*cos(w*2),.9*sin(w),3.2*cos(w))
        d['head']=(-3.8+1.29*math.sin(w*2+.33),-.75*math.sin(w),-2.9*cos(w))
        for sign,side in [(1,'.L'),(-1,'.R')]:
            u=(v+(.5 if sign<0 else 0))%1
            p=(u*4-1. if u<.5 else math.cos(2*pi*(u-.5)))
            y=p*.196*off;rise=(max(0.,-math.sin(u*2*pi))**.867)*.078*off
            a,beta,c=ik(arm,side,y,rise+bounce)
            d['thigh'+side]=(a,0,0);d['calf'+side]=(beta,0,0);d['foot'+side]=(c,0,0)
            r=cos(w)*sign
            d['upper'+side]=((7 if std else -7)+r*12.3*off,(5.17 if g else 3.1)*sign,0)
            d['fore'+side]=(-13.1+5.3*r*off if std else -6.,sign*1.2,0.)
    elif phase=='seat'and g:
        # First plant feet beneath the knees, then fold at hips and knees.
        sink=.368*v
        h=math.sin(v*pi)
        bb.location=(0,-sink,-.051*h)
        for sign,side in [(1,'.L'),(-1,'.R')]:
            lean=.362*v-.052*h
            a,beta,c=ik(arm,side,-lean,sink)
            d['thigh'+side]=(a,0,0);d['calf'+side]=(beta,0,0);d['foot'+side]=(c,0,0)
            d['upper'+side]=(4-22*v-28*h,5.3*sign,1.21*sign)
            d['fore'+side]=(-16-27*v+3*h,0,-18*sign*v)
            d['hand'+side]=(13*v,6*sign*v,0)
        d['spine']=(1+8*v+19*h,0,0)
        d['head']=(-4.4*v-9*h,0,0)
    elif phase=='step'and crypt:
        d['chest']=(21+4*sin(w),2*cos(w),6)
        d['head']=(-39+8*cos(w),0,6)
        d['upper.R']=(-82+13*cos(w),9,0);d['upper.L']=(-67-13*cos(w),0,0)
    elif phase=='idle':
        if not crypt:
            d['head']=((1.64 if std else 9)+2.59*math.sin(w),1.34*math.sin(w),3.97*math.sin(w))
            d['spine']=(1.+.83*math.sin(w),0,0)
            d['chest']=(1.13*cos(w),.172,1.54*math.sin(w))
            if g:
                for sign,side in [(1,'.L'),(-1,'.R')]:
                    d['upper'+side]=(7.3+1.41*cos(w),5.3*sign,0)
                    d['fore'+side]=(-14.73+2*math.sin(w),0,0)
        else:d['head']=(-39+5.76*math.sin(w),0,6+8.05*math.cos(w))
    elif phase in ('touch','left','beckon','crouch','block','look') and not crypt:
        # Restrained reads, with no hand or other moving article attached.
        side='.R' if phase!='left'else '.L'
        z=-1 if side=='.R'else 1
        d['head']=(19*v,1.9*v,7*v*z)
        d['spine']=(9*v,1.77*v,4*v*z)
        if phase=='crouch':
            extent=.247*v;bb.location.y=-extent
            for sign,end in [(1,'.L'),(-1,'.R')]:
                a,beta,c=ik(arm,end,0,extent)
                d['thigh'+end]=(a,0,0);d['calf'+end]=(beta,0,0);d['foot'+end]=(c,0,0)
            d['spine']=(31*v,0,0)
            d['head']=(20*v,1.77*v,3*v)
        if phase=='look':
            d['head']=(-14*v,4.8*v,8*v)
            d['spine']=(-4*v,0,0)
        elif phase=='block':
            d['head']=(14*v,0,-14*v)
            for sign,end in [(1,'.L'),(-1,'.R')]:
                d['upper'+end]=(-17*v,-66*sign*v,6*sign*v)
                d['fore'+end]=(-9*v,-7*sign*v,0)
        elif phase=='beckon':
            d['upper'+side]=(-46*v,12*v,0);d['fore'+side]=(-48*v,-3*v,3*v)
        else:
            d['upper'+side]=(-56*v,-4*v*z,6*v*z);d['fore'+side]=(-31*v,0.,-7*v*z)
    if f is not None:bb.keyframe_insert(data_path='location',frame=f)
    pp.pose(arm,d,f)
def generate():
    mat('visitorCoat','517f79',0,.76,'cloth',.569,.00084)
    mat('visitorTrim','363c42',0,.67,'cotton',.581,.00071)
    b.context.preferences.filepaths.save_version=0
    root,arm=pp.cast('G',(0,0,0),0,zone='Z')
    arm.data.name='SKL-G'
    pp.idle(arm,0)
    for j,act in enumerate(('step','seat','idle')):
        first=j*60+1
        m=s.timeline_markers.new(['01 · 双步循环','02 · 落座','03 · 站定'][j],frame=first)
        for i in range(0,49,2):sub(arm,first+i,act,i/48,True)
    b.context.view_layer.update()
    s.frame_start=0;s.frame_end=169
    s.frame_set(0)
    camera=cam('实习生 / 检查',(1.61,-2.34,1.241),(0,0,.893),38)
    s.camera=camera
    for p,c,g in [((1.12,-2.06,2.53),(1,.81,.67),118),((-2.18,-1.52,1.67),(.71,.83,1.),73),((-.737,1.43,2.21),(.43,.907,1.),168)]:
        light(str(p),p,(0,0,1),g,c,1.93)
    s.name='G · 学生视线样人'
    s.render.resolution_x=1080;s.render.resolution_y=1240;s.render.filepath='//renders/G_'
    s.render.film_transparent=True
    s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA'
    tx=b.data.texts.new('00 阅读.txt');tx.use_fake_user=True
    tx.write('G · 没有专属角色信息。七个学生都可复用。\\n视线与占位的辅助样人，不计入演员编制或道具数。\\n0 帧为导出静止，1–49 双步，61–109 落座，121–169 等待。\\n四肢采用同步关节分段。走位仍由路径表决定。'.replace('\\n','\n'))
    b.data.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
    pub.mapfiles('embed');pub.viewport((0,0,.874),1.621,True)
    b.ops.wm.save_as_mainfile(filepath=str(GUEST),relative_remap=False,compress=True)
    print('GUEST',GUEST.stat().st_size,len(arm.pose.bones),flush=True)
def guestdata():
    assert s.frame_end==169 and len(s.timeline_markers)==3
    arm=next(o for o in s.objects if o.type=='ARMATURE')
    assert arm['tag']=='G'and len(arm.pose.bones)==37
    ex.ROOT=R;ex.CHAR='G'
    meta={'G':dict(title='实习生视线样人',zone='Z',category='视线检查',anchor=[0,0,0],yaw=0)}
    db=ex.export(meta)
    db['bones']={'G':[o.name for o in arm.pose.bones]}
    savej(R/'header.json',db)
    start=poseflat(arm)
    inv=np.linalg.inv(start)
    moves={}
    for act,i in [('step',1),('seat',61),('idle',121)]:
        aa=[]
        for idx in range(0,49,2):
            s.frame_set(i+idx);b.context.view_layer.update()
            m=poseflat(arm)@inv
            aa.append(m.transpose(0,2,1))
        moves[act]=aa
    np.savez(R/'G.npz',**moves)
    print('G CYCLES',s.name,db['ni']//3,flush=True)
def skeletons():
    s.frame_set(0);b.context.view_layer.update()
    for k in 'VNLMU':
        arm=next(o for o in s.objects if o.type=='ARMATURE'and o['tag']==k)
        inv=np.linalg.inv(poseflat(arm));arm.animation_data_clear()
        moves={}
        for act in ['idle','step','touch','left','beckon','crouch','look','block']:
            group=[]
            for j in range(25 if act in ('idle','step')else 3):
                sub(arm,phase=act,v=(j/24 if act in ('idle','step')else j/2))
                arm.update_tag(refresh={'OBJECT'})
                b.context.view_layer.update()
                m=poseflat(arm)@inv
                group.append(m.transpose(0,2,1))
            moves[act]=group
        print(k,len(moves),np.array(moves['step']).shape,np.max(np.abs(moves['step'][0]-moves['step'][12])),flush=True)
        np.savez(R/(k+'.npz'),**moves)
def preview():
    s.render.resolution_x=531;s.render.resolution_y=772
    s.render.use_persistent_data=True;s.cycles.samples=9;s.cycles.device='CPU';s.render.threads_mode='FIXED';s.render.threads=2
    s.render.image_settings.file_format='JPEG';s.render.film_transparent=False
    for j in (0,6,21,85,109,135):
        s.frame_set(j);s.render.filepath=str(R/f'pose{j}.jpg')
        b.ops.render.render(write_still=True)
if args[0]=='make':generate()
if args[0]=='guest':guestdata()
if args[0]=='cast':skeletons()
if args[0]=='test':preview()
