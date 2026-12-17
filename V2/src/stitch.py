"""34:36-34:42. Keep the original J4 rag and the fixed floor coordinates.
Present the second half to the back row before N continues to S2.
Run from the work-light assembly with -- make or -- proof.
"""
from pathlib import Path
import sys,os
sys.path.insert(0,str(Path(__file__).absolute().parent))
from plan import *
P=D['04'];SPOT=TEMP/'audience';SPOT.mkdir(exist_ok=True)
Yfile=next((P/'手持与替件').glob('Y02_*.blend'))
dest=P/'回风窗_第二截灰巾.blend'
if 'clean'in sys.argv:
    import subprocess as sp,os
    raw=sp.check_output(['zstd','-qdc',str(dest)])
    assert raw.startswith(b'BLENDER')and b'ENDB'in raw[-80:]
    n=len(raw)
    for z in (Yfile,P/'十二号站_02_总装.blend',dest):
        ref=os.fsencode(z)+b'\0'
        local=b'//'+os.fsencode(z.relative_to(P))
        raw=raw.replace(ref,local+b'\0'*(len(ref)-len(local)))
    home=os.fsencode(Path.home())
    at=raw.find(home)
    if at!=-1:print(os.path.basename(raw[at:at+135].split(b'\0')[0]))
    assert at==-1 and len(raw)==n
    update=sp.check_output(['zstd','-qc','-7'],input=raw)
    dest.write_bytes(update)
    print('CLEAN',n,len(update));sys.exit(0)
from rigging import *
from complete import maps
from mathutils import Matrix as M
from bisect import bisect_right
args=sys.argv[sys.argv.index('--')+1:]
pose=json.loads((D['02']/'走位'/'轨迹.json').read_text())['paths']
times=[v[0]for v in pose['N']]
t0=2076.0;fps=24;count=144
def step(t):
    i=bisect_right(times,t)-1
    a,b=pose['N'][i:i+2]
    return V((*a[1:],0)).lerp(V((*b[1:],0)),(t-a[0])/(b[0]-a[0]))
def frame(f):return t0+(f-1)/fps
def tr(v):return M.Translation(V(v))
def rot(v,a):return M.Rotation(rad(v),4,a)
def show(f,arm):
    t=frame(f);x=t-t0;pos=step(t)
    w=el(x,.58,2.631)*(1-el(x,3.866,5.581))
    u=el(x,1.556,2.811)*(1-el(x,3.802,5.034))
    lean=el(x,.19,1.21)*(1-el(x,1.38,2.43))
    yaw=at(x,(0,-89.994),(.65,-87),(1.606,-57),(2.7,-13),(3.7,-5),(4.6,21),(5.7,86),(6,86))
    start=V((.239,-.177,.912))
    side=V((.477,-.105,1.34));O=rot(yaw,'Z')
    # Lift over the outside of the elbow instead of passing through the coat.
    wave=start.lerp(side,math.sin(w*pi*.5))
    wave.z+=.08*w
    base=pos+O@wave
    reach=base.lerp(V((8.543,8.008,1.778)),u)
    normal=(O@V((.9,.48,-.63))).normalized()
    d={'head':(13+4*lean-10*w,-6,-5-17*w),'chest':(6*lean-3*u,0,-4*w),'upper.R':(-7-8*lean,5,1),'fore.R':(-36-15*lean,9,5)}
    palm(d,'R',.29);palm(d,'L',.57+.12*w)
    walking=(1-el(x,2.08,3.16))+.43*el(x,3.0,3.55)
    v=2*pi*(.376*x+.137)
    for ss,side in [(1,'L'),(-1,'R')]:
        stride=ss*cos(v)*walking;leg=walking*max(ss*sin(v),0)
        d['thigh.'+side]=(-10*stride-5*leg,-4*ss,0)
        d['calf.'+side]=(4+16*leg,0,0)
        d['foot.'+side]=(10*stride-6*leg,0,0)
    writepose('N',f,pos,yaw,d,{'L':(reach,normal,(-34.-42*w,4,-12+26*u))})
    return w,u,yaw,reach
def grip(arm,t):
    def joint(n,r):
        p=arm.pose.bones[n]
        return p.head.lerp(p.tail,r)
    palm=arm.matrix_world@joint('hand.L',.68)
    tip=arm.matrix_world@joint('f1.L',.376)
    thumb=arm.matrix_world@joint('f4.L',.92)
    return palm.lerp(tip,.69).lerp(thumb,.31)
def basis(arm):
    return np.stack([np.array(arm.matrix_world@bn.matrix,dtype='f8')for bn in arm.pose.bones])
def make():
    b.context.preferences.filepaths.save_version=0
    s.frame_set(0);b.context.view_layer.update()
    actor=next(a for a in s.objects if a.type=='ARMATURE'and a.get('tag')=='N')
    init=np.linalg.inv(basis(actor));ARMS['N']=actor
    ROOTS.update({o.get('asset'):o for o in s.objects if o.get('asset')})
    for a in s.objects:
        a.animation_data_clear()
        if a.data and hasattr(a.data,'animation_data_clear'):a.data.animation_data_clear()
    for k in ['L','M','U','V']:
        for obj in ROOTS[k].children_recursive:
            obj.hide_viewport=obj.hide_render=True
    s.timeline_markers.clear()
    for tx in list(b.data.texts):b.data.texts.remove(tx)
    with b.data.libraries.load(str(Yfile),link=False) as (fr,to):
        to.objects=[v for v in fr.objects if 'Y02' in v]
    print('CLOTH',[(z.name, z.get('asset'))for z in to.objects],flush=True)
    bag=group('Y02 · 阿妮亚的半截灰巾')
    for a in to.objects:
        if a.type not in ('LIGHT','CAMERA'):bag.objects.link(a)
    cloth=next(a for a in bag.objects if a.get('asset')=='Y02')
    cloth.animation_data_clear();cloth.rotation_mode='QUATERNION'
    scene=cam('排练｜回风窗留巾',(7.118,6.296,1.425),(8.168,8.252,1.297),33)
    s.camera=scene
    for i in range(1,8):
        row=pose[f'P{i}'];j=bisect_right([v[0]for v in row],2079)-1
        x,y=row[j][1:];cam('观众｜P'+str(i),(x,y,1.54),(8.513,7.994,1.563),16.4)
    for old in list(b.data.objects):
        if old.type=='CAMERA' and not old.name.startswith(('CAM-排练','CAM-观众')):b.data.objects.remove(old,do_unlink=True)
    s.name='34.36   ·   阿妮亚的灰巾'
    s.frame_start=1;s.frame_end=count;s.render.fps=24;s.render.filepath='//renders/Y02_'
    s.render.use_persistent_data=True
    ct=[]
    for i in range(1,count+1):ct.append(show(i,actor))
    buf=[];maxerr=0;low=99
    # Local X follows the hanging fibre. The two pale threads cross at the
    # opposite end to the pinch. The angle follows the moving wrist.
    A=M(((0,1,0,0),(0,0,-1,0),(-1,0,0,0),(0,0,0,1)))
    for i in range(1,count+1):
        w,u,yaw,reach=ct[i-1]
        s.frame_set(i);b.context.view_layer.update()
        wrist=actor.matrix_world@actor.pose.bones['hand.L'].head
        error=(wrist-reach).length
        if u>.6:maxerr=max(maxerr,error)
        joint=grip(actor,frame(i))
        swing=9*sin(i/13+1)*(1-.81*u)
        r=rot(yaw*.512+5+(-34-8*el(frame(i)-t0,3.04,3.60)+46*el(frame(i)-t0,3.68,4.58))*w,'Z')@rot(swing,'Y')@rot(-5*(1-u),'X')@A
        mount=tr(joint)@r@tr((.148,.0,-.021))
        key(cloth,i,'location',mount.translation)
        key(cloth,i,'rotation_quaternion',mount.to_quaternion())
        key(cloth,i,'scale',(1,1,1))
        low=min(low,mount.translation.z-.253)
        if i in [1,24,48,72,79,92,121,144]:
            print('FRAME',i,round(error,4),*[tuple(round(v,3)for v in m)for m in [wrist,joint,mount.translation]],flush=True)
        M0=(basis(actor)@init).transpose(0,2,1).ravel()
        buf.append(dict(i=i,t=round(frame(i),5),bones=np.round(M0,6).tolist(),cloth=np.round(np.array(mount).T.flatten(),7).tolist(),hand=[round(v,6)for v in joint]))
    print('HAND ERROR',maxerr,'FREE EDGE',low,flush=True)
    (SPOT/'hem.json').write_text(json.dumps(buf,separators=(',',':')))
    for n,stamp in [(1,'34:36　从东侧走近'),(37,'34:37.5　松开掌心'),(66,'34:38.7　两道浅灰线'),(97,'34:40　转向东口'),(144,'34:42　接回 S2')]:
        s.timeline_markers.new(stamp,frame=n)
    tx=b.data.texts.new('00 回风窗补排.txt');tx.use_fake_user=True
    tx.write('十二号站    /    34:36–34:42    /    F-3436 的六秒近看。\\n\\n七个学生机位与一个复排机位。只看 N 接起下一个动作，不另加故事。\\n到 34:39 她松开左手，抬起断边，先让最后一排看清浅线再转向 S2。\\n第二截是 Y02，铁网上的替件属于 J4。两件分开。\\n\\n站位、同伴遮挡另见 03 的眼位复排与 04 逐人跟场。'.replace('\\n','\n'))
    b.data.orphans_purge(do_recursive=True)
    for im in list(b.data.images):
        if im.source=='FILE'and im.filepath and not im.packed_file:
            data=(P/'贴图'/Path(im.filepath).name).read_bytes()
            im.pack(data=data,data_len=len(data))
    maps(b)
    s.frame_set(73);b.context.view_layer.update()
    for screen in b.data.screens:
        for x in screen.areas:
            if x.type=='VIEW_3D':
                x.spaces.active.camera=scene;x.spaces.active.region_3d.view_perspective='CAMERA';x.spaces.active.overlay.show_overlays=False
    print('HOST',len(s.objects),len(b.data.images),flush=True)
    target=SPOT/'hem.blend'if 'test'in args else dest
    b.ops.wm.save_as_mainfile(filepath=str(target),relative_remap=False,compress=True)
if 'make'in args:make()

def verify():
    assert (s.frame_start,s.frame_end,s.render.fps)==(1,144,24)
    assert len([v for v in s.objects if v.type=='CAMERA'])==8
    assert s.camera and '排练' in s.camera.name
    assert len(s.timeline_markers)==5
    assert not [v.name for v in b.data.images if v.source=='FILE' and not v.packed_file and v.filepath]
    actor=next(a for a in s.objects if a.type=='ARMATURE'and a.get('tag')=='N')
    cloth=next(a for a in s.objects if a.get('asset')=='Y02')
    seats=[v for v in s.objects if v.type=='CAMERA'and '观众'in v.name]
    stars=[(c.name,c.matrix_world.translation)for c in seats]
    assert len(stars)==7
    probes=json.loads((SPOT/'hem.json').read_text())
    error=0;offset=0;minima={c:99 for c,v in stars};seen=0
    for row in probes:
        s.frame_set(row['i'])
        b.context.view_layer.update()
        em=np.array(cloth.matrix_world).T.flatten()
        diff=V(row['hand'])-grip(actor,row['t'])
        offset=max(diff.length,offset)
        error=max(error,np.abs(np.array(row['cloth'])-em).max())
        for c,eye in stars:minima[c]=min(minima[c],(eye-V(row['hand'])).length)
        seen+=1
    print('REOPEN',seen,'cloth matrix',round(error,7),'pinch',round(offset,7),'m')
    print('NEAREST NOMINAL EYE TO PINCH (m)',[(c,round(v,4))for c,v in sorted(minima.items())])
    assert seen==144 and error<.00005 and offset<.00005
    if 'proof'in args:
        s.render.resolution_percentage=40;s.cycles.samples=3
        s.cycles.use_denoising=True;s.render.image_settings.file_format='JPEG'
        for i in [73,1,144]:
            s.frame_set(i);s.render.filepath=str(SPOT/f'hem-{i}.jpg')
            b.ops.render.render(write_still=True)
if 'verify'in args:verify()
