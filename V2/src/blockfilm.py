"""70-minute floor blocking in Blender. Load the *published* packed scene, not
the working file. All performer tracks use the same exact route pivots as JSON.
No 3D stand-in here represents a swept volume for approval."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).absolute().parent))
from atelier import *
import cinema as ci
import people as pp
from book import ROLES,get
from cues import *
import rigging as rig
P=D['04']
mode=next((v for v in ['北侧','内循环'] if v in sys.argv),'')
prepend=mode+'_'if mode else ''
folder=D['02']/'走位'
POS=json.loads((folder/(prepend+'轨迹.json')).read_text())['paths']
LOOK=json.loads((folder/(prepend+'视线与朝向.json')).read_text())
BOOK=json.loads((folder/(prepend+'时间轴.json')).read_text())if mode else get()
uid=lambda v:round(float(v)*24,4)+1
def linear(ob):
    a=ob.animation_data.action if ob.animation_data else None
    if not a:return
    for layer in a.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for f in bag.fcurves:
                    for p in f.keyframe_points:p.interpolation='LINEAR'
                    f.update()
def tag(k,root):
    c={'M':'ochre2','V':'offgold','N':'ruby2','L':'ivory2','U':'violet'}.get(k,'east' if k>'P3'else 'west')
    loc=group('00 · 顶视编号 / 剧务')
    mark=simple('MARK',k,loc,par=root)
    # keep tag horizontal in the north-up view with a copy location constraint
    mark.parent=None
    cons=mark.constraints.new('COPY_LOCATION');cons.target=root;cons.use_z=False
    mark.location.z=3.613
    g=Geo(mark)
    g.stem((0,0,.02),.207,.021,'edge',24)
    g.stem((0,0,.036),.193,.022,c,24)
    g.end()
    label=b.data.curves.new('标记 '+k,'FONT');label.body=k;label.align_x='CENTER';label.align_y='CENTER'
    label.size=.182 if k.startswith('P')else .231
    label.materials.append(MATS['edge'])
    ob=simple('ID',k,loc,label,loc=(0,0,.052),par=mark)
def guest(k):
    c=group('90 · 观众体块 / '+('A'if k<'P4'else'B'))
    main=simple('BASE',k,c)
    swatch='west'if k<'P4'else'east'
    body=simple('GUEST',k,c,par=main)
    g=Geo(body)
    g.ell((0,0,.993),(.156,.122,.158),swatch,24,11)
    g.ell((0,.013,1.221),(.193,.12,.259),swatch,24,11)
    g.ell((0,.003,1.356),(.202,.11,.087),swatch,24,11)
    g.stem((0,0,1.449),.047,.109,'edge')
    g.ell((0,-.013,1.553),(.102,.104,.131),'ivory2',20,12)
    g.box((0,-.096,1.548),(.172,.038,.052),'edge',.019)
    g.end()
    for i in (-1,1):
        q=simple('ARM',k+str(i),c,par=body,loc=(i*.193,0,1.337));g=Geo(q)
        g.stem((0,0,-.131),.046,.266,swatch,14)
        g.ell((0,0,-.264),.05,'edge',14,8)
        g.line([(0,0,-.26),(-.012*i,-.062,-.383),(-.035*i,-.117,-.503)],.04,swatch,10)
        g.ell((-.038*i,-.126,-.541),(.04,.04,.064),'ivory2',16,9)
        g.end()
        leg=simple('FEMUR',k+str(i),c,par=body,loc=(i*.086,.003,.93));g=Geo(leg)
        g.stem((0,0,-.209),.067,.424,swatch,14)
        g.ell((0,0,-.425),.074,swatch,16,10);g.end()
        shin=simple('TIBIA',k+str(i),c,par=leg,loc=(0,0,-.425));g=Geo(shin)
        g.stem((0,0,-.222),.054,.414,'edge',12)
        g.box((0,-.059,-.461),(.112,.232,.084),'edge',.032)
        g.end()
        for t,u in LOOK['sitting'][k]:
            for j,f in [(t-1.65,0),(t+.93,1),(u-.59,1),(u+1.62,0)]:
                turn(leg,uid(j),(rad(-90*f),0,0));turn(shin,uid(j),(rad(90*f),0,0))
                turn(q,uid(j),(rad(-19*f),0,0))
        for p in [leg,shin,q]:linear(p)
    for a,m in LOOK['sitting'][k]:
        for j,f in [(a-1.65,0),(a+.93,1),(m-.59,1),(m+1.62,0)]:put(body,uid(j),(0,.006*f,-.421*f))
    linear(body)
    return main
def animate():
    s.frame_set(0);b.context.view_layer.update();s.timeline_markers.clear()
    b.context.preferences.filepaths.save_version=0
    for ob in s.objects:
        if ob.get('asset'):ROOTS[ob.get('asset')]=ob
        ob.animation_data_clear()
        if ob.data and hasattr(ob.data,'animation_data') and ob.data.animation_data:ob.data.animation_data_clear()
    ci.dim('B')
    for c in b.data.collections:
        if c.name.startswith(('95 ','96 ')):
            for ob in c.all_objects:
                if ob.type in ['MESH','LIGHT']:ob.hide_render=True;ob.hide_viewport=True
    for m in b.data.materials:
        if m.name.startswith('MAT-'):MATS[m.name[4:]]=m;SZ[m.name[4:]]=.71
    for k,z in [('west','f7cc72'),('east','8dded0'),('offgold','ffeaca'),('ivory2','fcffea'),('violet','bfb1d2'),('ochre2','f2a065'),('ruby2','eb7559'),('edge','162324'),('strip','304347')]:
        mat(k,z,em=.15 if k in('strip','edge')else .534)
    ground=geo('OUTER','场地方外围工作带示意',family='90 · 外廊示意',review=False)
    ground.box((8.40,5.,-.086),(18.042,14.05,.142),'strip',.012)
    for side in [-1,1]:
        for i in range(34):ground.box((i*.5,5+6.951*side,.001),(.232,.024,.008),'offgold')
    for i in range(25):ground.box((17.298,i*.5-.86,.001),(.024,.225,.008),'offgold')
    ground.end()
    for k,rows in POS.items():
        main=guest(k)if k.startswith('P')else ROOTS[k]
        for t,x,y in rows:put(main,uid(t),(x,y,0))
        for t,d in LOOK['yaw'][k]:turn(main,uid(t),rz(d))
        linear(main);tag(k,main)
    # Same object transforms as the action camera timelines for the major eight beats.
    active={}
    for n,(_,_,time0,_,_)in enumerate(CUTS,1):
        t=sec(time0)
        for f in list(range(0,239,2))+[239]:rig.mechanic(uid(t)+f,n,f/24)
    # Lower and recover the first layer in advance of the second shutter.
    for t,h in [(0,.007),(2571,.007),(2583,1),(2817,1),(2829,.007)]:
        key(rig.sub('J2-White'),uid(t),'scale',(1,1,h))
    # G3 and G4 remain stowed except to portray the view from inside the well.
    for g0 in ('G3','G4'):
        for i in [0,1]:
            w=gaps[g0]['w']/2-.028
            p=rig.sub('Flap-'+g0+str(i))
            windows=[(635,1),(639,0)] if g0=='G3' else ([(1955,1),(1959,0),(1968,0),(1973,1)] if mode=='内循环' else [])+[(3695,1),(3698,0)]
            for t,u in [(0,0),(451,0),(455,1),*windows,(3759,0),(3762,1),(3829,1),(3835,0)]:
                put(p,uid(t),((i-.5)*w*(2-u),0,0));key(p,uid(t),'scale',(.048+.952*u,1,1))
    for k in ['C02','C08','C07']:
        p=ROOTS[k];q=p.location.copy()
        put(p,uid(3196),q);put(p,uid(3198),V((q.x,q.y,-4)))
    # A stage prop is stowed and the camera appears at the bench in the last act.
    p=ROOTS['C03'];a=p.location.copy()
    put(p,uid(3176),a);put(p,uid(3178),(a.x,a.y,-4));put(p,uid(3883),(.349,1.793,-4));put(p,uid(3885),(.349,1.793,.448))
    for q in BOOK['cues']:
        m=s.timeline_markers.new(q['id']+'  '+q['title'],frame=int(uid(q['start'])))
    c=cam('排演 / 正北',(8.21,5,25),(8.21,5,0),32,20.963)
    s.camera=c;s.frame_start=1;s.frame_end=100800;s.frame_set(1)
    s.render.filepath='//renders/blocking_';s.render.resolution_x=2100;s.render.resolution_y=1400
    s.render.fps=24;s.name='全程走位  /  70 min'
    for screen in b.data.screens:
        for ar in screen.areas:
            if ar.type=='VIEW_3D':
                v=ar.spaces.active;v.camera=c
                v.region_3d.view_perspective='CAMERA';v.region_3d.view_camera_zoom=7
                v.shading.color_type='MATERIAL';v.overlay.show_overlays=False
    tx=b.data.texts.get('00 打开阅读.txt')
    if tx:
        tx.clear();tx.write('十二号站 / 第二版 / 全程走位\\n00:00 开始，24 帧每秒。时间 × 24 + 1 = 帧号，末帧 100800。\\nP1–P3 西侧，P4–P7 东侧。全员头顶 ID 可关闭“顶视编号”集合。\\n7 个体块只表达坐立和地面位置，5 位演员保留骨架，以待机姿态指示动线。动作细节见总装八段。\\n外廊灰色区为场地接口，未计入主题。设备时刻仅作视觉示意。'.replace('\\n','\n'))
    if mode:
        s.name=mode+' / 70 min'
        if tx:tx.write('\n备选方案 · '+mode+'。全本位于 02/走位。切换时须整套复排。')
    dest=P/('走位全程_'+prepend+'02.blend')
    b.ops.wm.save_as_mainfile(filepath=str(dest),relative_remap=False,compress=True)
    print('BLOCK',dest.stat().st_size,len(s.timeline_markers))
if __name__=='__main__':animate()
