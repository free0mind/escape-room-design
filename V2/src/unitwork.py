"""T1+T2 virtual sections. All translations in metres. Rehearsal only."""
import sys,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from plan import *
import atelier as a
args=sys.argv[sys.argv.index('--')+1:]
tag=args[0];A=tag=='T1'
assert tag in ('T1','T2')
if 'existing' not in args:a.init()
from atelier import *
from machines import chair,stud
from rigging import at,el
dest=D['05']/('机电演示_'+tag+'.blend')
step=.578 if A else .555
W=step*3-.036;L=W*.5-.127
org={};rack={};objs={}
def build_part(code,title,parent=None,P=(0,0,0),delta=(0,0,0),cover=False):
    if code in objs:raise ValueError(code)
    coll=collect(tag+'-'+code+'  '+title,group('01   保护与遮蔽'if cover else '02   底架与动力'if not parent else '03   联动与上架'))
    o=simple('AX',tag+'-'+code+' '+title,coll,loc=P,par=parent)
    o.empty_display_size=.024;o['key']=tag+'-'+code;o['glyph']=title
    org[o]=tuple(P);rack[o]=(V(delta),cover);objs[code]=o
    return Geo(o)
def sleeve(g,p,r,ri,h,mat,axis=2,n=32,ang=(0,tau)):
    phi=np.linspace(*ang,n+1)[:-1] if ang==(0,tau) else np.linspace(*ang,n)
    def u(a,r,t):
        v=V(p);v[axis]+=t;v[(axis+1)%3]+=r*cos(a);v[(axis+2)%3]+=r*sin(a)
        return v
    ring=[(r,-h*.5),(r,h*.5),(ri,h*.5),(ri,-h*.5),(r,-h*.5)]
    base=len(g.v)
    g.ringmesh([[u(a,r,t)for a in phi]for r,t in ring],mat,caps=False,sm=False,wrap=ang==(0,tau))
    if ang!=(0,tau):
        g.face([i*n for i in range(4)],mat,base=base)
        g.face([(i+1)*n-1 for i in reversed(range(4))],mat,base=base)
def bolts(g,p,r,n,size=.007,axis=2,m='cap'):
    for j in range(n):
        v=V(p);v[(axis+1)%3]+=r*cos(tau*j/n);v[(axis+2)%3]+=r*sin(tau*j/n)
        g.stem(v,1.46*size,.0025,'edge',16,axis)
        g.stem(v,size,.009,m,6,axis,.0009)
def base():
    g=build_part('01','底梁 / 场地接口')
    g.box((0,0,.014),(W,.488,.028),'body',.006)
    for u in (-1,1):
        for v in (-1,1):
            x=L*u;y=v*.146
            g.box((x,y,.034),(.16,.121,.012),'base',.004)
            for j in (-1,1):
                for k in (-1,1):stud(g,(x+.059*j,y+.041*k,.043),.009,2,'cap')
        g.box((u*(L-.227),0,.035),(.086,.414,.014),'base',.004)
        g.box((0,.211*u,.037),(W-.04,.023,.02),'body',.005)
    g.end()
    g=build_part('02','端盒 · 反馈汇集',None,(0,0,0)if A else(-.034,0,-.022))
    g.box((.338,.019,.077 if A else .088),(.155,.201,.093 if A else .071),'bottleglass',.012)
    g.box((.338,.019,.130),(.157,.207,.013),'frame',.004)
    for i in range(7):g.box((.294+.015*i,.038,.138),(.008,.101,.005),'cap',.001)
    for x in (.277,.397):
        for y in (-.062,.106):stud(g,(x,y,.140),.006,2,'edge')
    for i in range(3):
        g.stem((.32+.026*i,.139,.084),.0105,.033,'gold',8,1)
        g.line([(.32+.026*i,.15,.084),(.32+.026*i,.171,.092),(.40+.043*i,.17,.081),(.491+.022*i,.168,.09),(.546,.162,.102+.007*i)],.0042,'black',8,2)
    g.end()
    g=build_part('03','传感器支架 / 独立位置采样')
    for x in (-.571,.571):
        y=-.159
        g.box((x,y,.13),(.031,.027,.201),'frame',.002)
        for z in ([.109,.149,.189] if A else [.132,.171]):
            g.box((x,y+.02,z),(.034,.012,.028),'spot',.003)
            g.stem((x,y+.029,z),.008,.009,'cap',14,1)
    g.end()
    for id0,v in enumerate((1,-1)):
        g=build_part('0'+str(4+id0),'外罩 · '+('前罩'if v==1 else '后罩'),None,delta=(0,.43*v,-.076),cover=True)
        g.box((0,v*.249,.137),(W,.012,.220),'body',.003)
        for z in (.074,.099,.124,.149,.174,.199):g.box((0,v*.258,z),(W-.056,.010,.011),'base',.003)
        for u in (-1,1):
            g.box((u*(W/2-.008),.122*v,.137),(.012,.244,.22),'body',.002)
            for z in (.060,.214):g.stem((u*(W/2-.019),v*.258,z),.007,.016,'gold',8,1)
        g.box((0,.266*v,.137),(.222,.012,.09),'gold',.002)
        g.card((0,.273*v,.137),.193,.069,'sign11',rz(180)if v>0 else None)
        g.end()
def seat():
    h0=0 if A else .158
    g=build_part('20','整联承架 Z'if A else '整联承架 Rx',None,(0,0,h0),(0,0,.265))
    pivot=g.root
    g.box((0,0,.305-h0),(W-.024,.476,.044),'frame',.004)
    for i in (-1,0,1):
        g.box((i*step,0,.316-h0),(step-.112,.452,.021),'base',.004)
        for v in (-1,1):
            for j in (-1,1):stud(g,(i*step+.148*v,.156*j,.321-h0),.009,2,'cap')
    for i in (-1,1):g.box((0,.198*i,.275-h0),(W-.079,.032,.016),'gold',.004)
    g.end()
    for j in (-1,1):
        g=build_part('2'+str(2+j),'随动裙边 · '+('前'if j>0 else '后'),pivot,(0,0,-h0),(0,.158*j,-.023),True)
        g.box((0,j*.232,.236),(W-.039,.007,.103),'spot',.0016)
        for u in (-1,1):g.box((u*(W/2-.023),.113*j,.236),(.007,.226,.103),'spot',.002)
        g.end()
    g=build_part('22','双侧独立靶片',pivot,(0,0,-h0))
    for x in (-.571,.571):
        g.box((x,-.119,.219),(.024,.007,.134),'edge',.001)
        g.box((x,-.119,.154),(.027,.008,.017),'gold',.001)
    g.end()
    for i in range(3):
        g=build_part('3'+str(i+1),'椅壳 '+str(i+1),pivot,((i-1)*step,0,-h0),(.148*(i-1),0,.166))
        chair(g,s=step,m='green'if A else 'seat')
        g.end()
    return pivot
def motor(g,c,l,d=0,r=.062):
    g.stem(c,r,l,'bottleglass',24,d,.007)
    for i in range(11):
        b0=V(c);b0[d]+=l*(i-5)/14
        g.stem(b0,r+.004,.006,'frame',24,d,.002)
    for i in (-1,1):
        b0=V(c);b0[d]+=(l*.5-.005)*i;g.stem(b0,r+.007,.022,'edge',24,d,.002)
        b0[d]+=.018*i;bolts(g,b0,r*.85,6,.005,d)
def heave(piv):
    g=build_part('06','四点外衬 / 导柱座',None,delta=(0,0,.039))
    for x in (-L,L):
        for y in (-.146,.146):
            sleeve(g,(x,y,.125),.044,.025,.168,'bottleglass')
            for z in (.054,.198):sleeve(g,(x,y,z),.047,.023,.022,'gold')
            sleeve(g,(x,y,.129),.046,.034,.037,'frame')
    g.end()
    g=build_part('24','活动柱芯 / 上下导向',piv,delta=(0,0,-.118))
    for x in (-L,L):
        for y in (-.146,.146):
            g.stem((x,y,.181),.022,.207,'edge',24,2,.002)
            g.stem((x,y,.268),.053,.027,'base',24,2,.002)
            bolts(g,(x,y,.253),.039,6,.0054)
    g.end()
    g=build_part('07','电机与制动 · 封装',None,delta=(.164,0,.053))
    motor(g,(.166,0,.153),.114,2,.061)
    sleeve(g,(.166,0,.084),.028,.016,.01,'frame')
    for j in (-1,1):
        g.box((.166,j*.074,.09),(.13,.012,.12),'body',.003)
        g.box((.166,j*.086,.036),(.13,.046,.015),'body',.003)
    g.end()
    g=build_part('08','下支承 / 同步传动壳',None,delta=(0,0,.022))
    g.box((.077,0,.038),(.319,.132,.018),'frame',.008)
    sleeve(g,(0,0,.089),.064,.02,.044,'bottleglass')
    bolts(g,(0,0,.111),.053,8,.005)
    for j in (-1,1):g.box((.083,j*.0435,.057),(.166,.005,.016),'black')
    g.end()
    g=build_part('09','主动轮',None,(.166,0,0),(0,0,.044))
    g.stem((0,0,.075),.014,.027,'edge')
    g.stem((0,0,.057),.040,.018,'gold',32)
    g.stem((.033,0,.0658),.004,.0008,'spot',10)
    g.end()
    g=build_part('10','丝杠 · 导程演示为 16 mm',None,delta=(0,0,.086))
    g.stem((0,0,.057),.040,.018,'gold',32)
    g.stem((.033,0,.0658),.004,.0008,'spot',10)
    g.stem((0,0,.149),.015,.191,'edge',28,2,.002)
    g.line([(.0155*cos(t),.0155*sin(t),.111+t/tau*.016)for t in np.arange(0,tau*8.001,.119)],.0029,'cap',9)
    g.end()
    g=build_part('25','防转空心推筒 / 剖口',piv,delta=(0,0,-.074))
    sleeve(g,(0,0,.218),.037,.022,.120,'spot',ang=(pi-.46,2*pi+.46))
    sleeve(g,(0,0,.156),.044,.019,.031,'gold',ang=(pi-.46,2*pi+.46))
    sleeve(g,(0,0,.271),.066,.023,.021,'body')
    bolts(g,(0,0,.261),.053,8,.005)
    g.end()
    g=build_part('11','独立承托 / 保持器的预留包络')
    for j in (-1,1):
        sleeve(g,(.458*j,0,.105),.04,.018,.151,'bottleglass')
        sleeve(g,(.458*j,0,.193),.042,.017,.023,'gold')
        g.stem((.458*j,.049,.138),.021,.03,'frame',20,1)
    g.end()
    g=build_part('26','承托杆 / 仅示受力方向',piv,delta=(0,0,-.052))
    for j in (-1,1):g.stem((.458*j,0,.188),.015,.194,'edge',18)
    g.end()
def spur(g,z,side,thick=.027):
    # Visual involute, standard 20-degree, uncorrected, small visual backlash.
    module=.004;rp=z*module/2;rb=rp*cos(rad(20));rt=rp+module;rf=rp-module*1.25
    def half(r):
        u=math.acos(min(1,rb/r))
        return pi/(2*z)+math.tan(rad(20))-rad(20)-(math.tan(u)-u)-.00043/rp
    a=[]
    for j in range(z):
        root=j*tau/z+(pi/z if side else 0)
        a.append((root-pi/z,rf))
        R=[rf]+list(np.linspace(max(rf,rb),rt,6))
        a.extend((root-half(r),r)for r in R)
        a.extend((root+half(r),r)for r in R[::-1])
    g.ringmesh([[(x,r*cos(t),r*sin(t))for t,r in a]for x in (-thick/2,thick/2)],'gold'if side else 'edge',sm=False)
    for v in (-1,1):
        g.stem((v*.016,0,0),rp*.70,.006,'frame',32,0)
        bolts(g,(v*.02,0,0),rp*.57,6,.004 if not side else .003,0,'gold'if not side else 'cap')
def pitch(piv):
    g=build_part('06','分体轴承座 / 两端承载',None,delta=(0,0,.035))
    for x in (-L,L):
        g.box((x,0,.063),(.113,.186,.068),'frame',.009)
        sleeve(g,(x,0,.158),.077,.036,.111,'bottleglass',0)
        for i in(-1,1):
            sleeve(g,(x+.047*i,0,.158),.073,.029,.024,'gold',0)
            bolts(g,(x+.063*i,0,.158),.058,8,.006,0)
            g.box((x,.1*i,.038),(.11,.04,.02),'frame',.003)
    g.end()
    g=build_part('24','通轴与键套',piv,delta=(0,0,-.106))
    g.stem((0,0,0),.028,W-.106,'edge',32,0,.002)
    for x in (-L+.138,L-.138):
        g.stem((x,0,0),.055,.076,'spot',28,0,.002)
        g.box((x,0,.079),(.070,.092,.092),'frame',.004)
        g.box((x,0,.112),(.092,.17,.028),'base',.004)
        for j in(-1,1):stud(g,(x,j*.066,.098),.012,2,'gold')
    g.end()
    g=build_part('07','预减速封装与制动',None,delta=(.137,0,.034))
    motor(g,(-.043,.108,.158),.276,0,.057)
    g.stem((-.198,.108,.158),.055,.087,'bottleglass',30,0,.005)
    sleeve(g,(-.25,.108,.158),.036,.016,.016,'edge',0)
    for x in (-.146,.062):
        g.box((x,.111,.073),(.056,.11,.09),'body',.008)
        g.box((x,.113,.036),(.097,.161,.015),'body',.004)
    g.end()
    g=build_part('09','输入 18 / 末级',None,(-.292,.108,.158),(.021,.13,.052))
    spur(g,18,True)
    g.stem((-.002,0,0),.012,.098,'spot',20,0,.003)
    g.end()
    g=build_part('10','输出 36 / 扭矩到轴',piv,(-.292,0,0),(-.108,0,-.106))
    spur(g,36,False)
    g.stem((0,0,0),.034,.074,'spot',24,0,.002)
    g.end()
    g=build_part('11','独立轴端保持预留')
    for x in (-.412,.451):
        sleeve(g,(x,0,.158),.064,.032,.048,'body',0)
        g.box((x,0,.071),(.067,.126,.082),'bottleglass',.004)
        for i in (-1,1):
            g.box((x,i*.062,.154),(.053,.029,.081),'gold',.004)
            bolts(g,(x+.026,i*.062,.154),.007,2,.003,0)
    g.end()
    g=build_part('26','制动环',piv,delta=(0,0,-.106))
    for x in(-.412,.451):sleeve(g,(x,0,0),.0315,.028,.057,'cap',0)
    g.end()
def loop(t):
    if A:return at(t,(0,0),(1,.007),(2.8,.019),(4.37,.019),(5.12,-.019),(5.87,-.013),(6.49,-.018),(9.6,0))
    return rad(at(t,(0,0),(1.15,-.75),(4.73,-1.30),(7.3,-.83),(9.89,0)))
def exploded(f):
    pct=el(f,18,89)*(1-el(f,105,169))
    guard=el(f,8,58)*(1-el(f,429,468))
    return pct,guard
def animate():
    for f in range(0,481):
        ex,gd=exploded(f)
        dt=f-180;d=loop(dt/24)
        for o,(delta,cover)in rack.items():
            name=o['key'][-2:];p=V(org[o])+delta*(gd if cover else ex)
            r=(0,0,0)
            if name=='20':
                if A:p.z+=d
                else:r=(d,0,0)
            if name=='09':
                if A:r=(0,0,-d*tau/.016)
                else:r=(-2*d,0,0)
            if name=='10'and A:r=(0,0,-d*tau/.016)
            if name=='20' or f<=181 and f%2==0 or f in (419,420,480) or cover and f>419 and f%2==0:
                if cover:
                    # Stop rendering the separated shields before the close-up.
                    p.z-=1.55*el(f,117,151)*(1-el(f,421,427))
                put(o,f,p)
            if name in ['20','09','10']:turn(o,f,r)
    aims=[
        ('01  成套',1,(-1.476,3.102,1.823),(0,0,.506),2.893),
        ('02  层次',44,(-1.054,3.205,1.768),(0,0,.66),3.764),
        ('03  传动',175,(-.376,1.11,.346)if A else (-1.19,.595,.482),(-.005,0,.183) if A else (-.308,.057,.161),.894 if A else .546),
        ('04  连动',285,(-.564,2.76,.576),(0,0,.193),1.978),
        ('05  导向'if A else'05  轴套',365,(-.958,1.46,.625),(-.607,0,.154),.98),
        ('06  复位',423,(-.965,3.31,1.67),(0,0,.506),2.87)]
    for lab,f,pos,look,l in aims:
        c=cam(tag+' · '+lab,pos,look,ortho=l)
        s.timeline_markers.new(lab,frame=f).camera=c
        if f==1:s.camera=c
    s.timeline_markers.new('动作开始 · '+('09:12'if A else '51:12'),frame=180)
    s.frame_start=1;s.frame_end=480;s.frame_set(87)
    s.render.fps=24
def save():
    # Only keep textures actually used in chair and fastener meshes.
    b.context.preferences.filepaths.save_version=0
    for m in list(b.data.materials):
        if not m.users:b.data.materials.remove(m)
    for img in list(b.data.images):
        if not img.users:b.data.images.remove(img);continue
        if img.source!='FILE' or not img.filepath:continue
        src=Path(b.path.abspath(img.filepath));fn='family.png'if src.suffix=='.png'else src.name
        raw=src.read_bytes()
        img.name='ST12-'+fn
        img.filepath_raw='//'+('x'*252)
        img.filepath_raw='//../04_Blender/贴图/'+fn
        img.pack(data=raw,data_len=len(raw))
        for it in img.packed_files:it.filepath=img.filepath
    for sc in b.data.screens:
        for ar in sc.areas:
            if ar.type=='VIEW_3D':
                sp=ar.spaces.active;sp.overlay.show_overlays=False;sp.clip_start=.002;sp.clip_end=90
                sp.shading.type='SOLID';sp.shading.color_type='MATERIAL';sp.shading.light='STUDIO'
                sp.shading.show_cavity=True;sp.shading.cavity_type='WORLD';sp.shading.show_shadows=True
                sp.region_3d.view_distance=2.45;sp.region_3d.view_location=(0,0,.651)
                sp.region_3d.view_rotation=Euler((1.13,0,-2.83)).to_quaternion()
                sp.region_3d.view_perspective='CAMERA'
    s.render.filepath='//预览/'+tag+'_'
    s.render.image_settings.file_format='PNG'
    s['NOTICE']='展示用虚拟剖开与分解，禁止施工、接线或载人。180–419 帧为十秒名义位姿。'
    s.name=tag+' / 机构展示'
    b.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)
def make():
    for k,clr,metal,rough in [('cap','364448',.73,.29),('body','1c3037',.41,.39),('edge','bdcbca',.77,.23),('base','586971',.64,.36),('bottleglass','317079',.44,.33),('frame','678084',.45,.29),('spot','e16a41',.29,.34),('gold','deb56b',.64,.29)]:mat(k,clr,metal,rough)
    base();piv=seat()
    if A:heave(piv)
    else:pitch(piv)
    animate()
    bg=next(n for n in s.world.node_tree.nodes if n.type=='BACKGROUND')
    bg.inputs[0].default_value=(.148,.231,.262,1);bg.inputs[1].default_value=.43
    light('长窗',(-1.66,1.94,3.37),(0,0,.64),196,(1,.917,.786),2.71)
    light('侧逆',(2.31,-1.475,2.14),(0,0,.6),263,(.79,.88,1),2.36)
    light('脚面',(.62,1.16,.53),(0,0,.142),24,(.836,.947,1),1.44)
    light('轴线',(-.71,-.79,.667),(0,0,.146),12,(1,.65,.38),.687)
    light('横光',(-1.66,.73,.46),(-.594,0,.147),68,(.855,.92,1),.89)
    light('小窗',(.27,.681,.169),(-.178,0,.162),8,(1,.921,.84),.479)
    save()
def snaps():
    dest1=D['05']/'分解';dest1.mkdir(exist_ok=True)
    s.cycles.device='CPU';s.cycles.samples=8;s.cycles.max_bounces=3
    s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=96
    s.render.resolution_x=1600;s.render.resolution_y=900
    for f in (1,90,246,311,392):
        s.frame_set(f)
        print('MECH',tag,f,s.camera.name, flush=True)
        s.render.filepath=str(dest1/(tag+'_%03d.jpg'%f));b.ops.render.render(write_still=True)
if 'existing' not in args:make()
if 'render' in args:snaps()
