"""STATION 12 • 70-minute tabletop. Four separate editable playback scenes.
XY, timing, theatre wings and labelled tokens are read from the exported blocking table.
No Python callbacks, external data or audio drivers are needed to inspect the file.
"""
from pathlib import Path
import sys,json,gzip,math,os
from itertools import groupby
from math import pi,cos,sin,degrees,radians,hypot,atan2
import bpy as b
from mathutils import Vector as V
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from plan import DEPT,BUILD
from meshstream import layout
b.ops.wm.read_factory_settings(use_empty=True)
b.context.preferences.filepaths.save_version=0
d=json.loads((DEPT['03']/'走位点列.json').read_text())
labels=json.loads((BUILD/'labels.json').read_text())
meshdir=BUILD/'mesh';proj=json.loads((meshdir/'manifest.json').read_text())
bytes3d=np.frombuffer(gzip.decompress((meshdir/'data.gz').read_bytes()),dtype=layout)
s=b.context.scene
FPS=24
def F(t):return 1+t*FPS
def collection(k,tree=None):
    a=b.data.collections.new(k);(tree or s.collection).children.link(a)
    return a
base=collection('01 · shared / 方位与刻度')
units=collection('02 · shared / 现场模型')
hinges=collection('03 · shared / 人工门扇')
display=collection('04 · shared / 跟随时钟')
angles=collection('05 · shared / 正投与轴测')
def mat(name,h,em=0.,rough=.68,metal=0.):
    c=tuple((v/255)**2.2 for v in bytes.fromhex(h))+(1.,)
    m=b.data.materials.new('12 / '+name);m.use_nodes=True;m.diffuse_color=c
    q=m.node_tree.nodes.get('Principled BSDF');q.inputs['Base Color'].default_value=c
    q.inputs['Roughness'].default_value=rough;q.inputs['Metallic'].default_value=metal
    if em:q.inputs['Emission Color'].default_value=c;q.inputs['Emission Strength'].default_value=em
    return m
ink=mat('Ink','102226');basecol=mat('Base','0e1d23',.065);rail=mat('Rail','304448',.15)
field=mat('Stone','afb9b5');fieldB=mat('Stone alternate','b4beb4');aisle=mat('Service lane','90a8a9')
roof=mat('Walls','3d5255');cap=mat('Cut face','e4d9be',.12);plate=mat('Plinth','53635e')
white=mat('Letters','f3ebdc',.39);dark=mat('Markers','132426',.09);mute=mat('Secondary','a3b6b0',.3)
blind=mat('Screens','33555c');glass=mat('View','65b3af',.23);wood=mat('Fixtures','867a66')
copper=mat('Trim','c8834c');chassis=mat('Panels','657877');slate=mat('Seats','3b5358')
tape=mat('Deck','728586');slip=mat('Station letters','5b6d68');exit=mat('Exit','64cab1',.26)
moving=mat('Manual door','cf774a');lip=mat('Door edge','ffc16a',.26)
red=mat('Marker','fa7041',.32);off=mat('Marker dim','405756',.05);steel=mat('Helmet','b2b8b4',.04,.22,.68)
palette={'P':mat('Marat','2860ae',.16),'V':mat('Viktor','edd191',.22),'F':mat('Anya','e74f32',.15),'A':mat('A','1c8682',.13),'B':mat('B','e7a334',.2),'T':mat('Spotter','9168a3',.2),'M':mat('Patient','603e5a',.11),'L':mat('Lida','a7ded3',.24)}
def obj(co,name,db=None,p=(0,0,0),par=None):
    z=b.data.objects.new(name,db);co.objects.link(z)
    z.location=p
    if par:z.parent=par
    if db is None:z.empty_display_type='PLAIN_AXES';z.empty_display_size=.04
    return z
def mesh(v,f,name,m):
    q=b.data.meshes.new(name);q.from_pydata(v,[],f);q.materials.append(m);q.update();return q
def cube(c,n,p,size,m,par=None,ed=0.,angle=0.):
    x,y,z=[i/2 for i in size]
    v=[(a*x,h*y,j*z) for j in [-1,1] for a,h in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    f=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    o=obj(c,n,mesh(v,f,n,m),p,par);o.rotation_euler.z=angle
    if ed:
        mod=o.modifiers.new('Round edge','BEVEL');mod.width=ed;mod.segments=3;mod.harden_normals=True
    return o
cache={}
def roundcut(c,n,p,r,h,m,par=None,inner=0.,N=40):
    tag=(r,h,m,inner,N)
    if tag not in cache:
        v=[(cos(i*2*pi/N)*a,sin(i*2*pi/N)*a,z)for a in ([r,inner]if inner else [r])for z in [-h/2,h/2]for i in range(N)]
        faces=[]
        for a in range(N):
            k=(a+1)%N
            faces.append((a,k,N+k,N+a))
            if inner:
                faces.extend([(N+a,N+k,N*3+k,N*3+a),(N*2+a,N*3+a,N*3+k,N*2+k),(a,N*2+a,N*2+k,k)])
        if not inner:faces.extend([tuple(reversed(range(N))),tuple(range(N,2*N))])
        cache[tag]=mesh(v,faces,n,m)
    return obj(c,n,cache[tag],p,par)
def label(c,key,x,y,z,sz,m=white,par=None,flat=False,rot=0.):
    name,curves=labels[key];tag=('label',key,m,sz)
    if tag not in cache:
        geo=b.data.curves.new('Outline / '+name,'CURVE');geo.dimensions='2D';geo.resolution_u=1;geo.fill_mode='BOTH';geo.materials.append(m)
        allpoints=np.asarray([p for curve in curves for p in curve],dtype=float);center=(allpoints.max(0)+allpoints.min(0))*.5
        for curve in curves:
            sp=geo.splines.new('POLY');sp.points.add(len(curve)-1)
            a=np.zeros((len(curve),4),dtype=np.float32);a[:,3]=1;a[:,:2]=(np.asarray(curve)-center)*sz*.001
            sp.points.foreach_set('co',a.ravel());sp.use_cyclic_u=True
        cache[tag]=geo
    o=obj(c,'字 · '+name,cache[tag],(x,y,z),par);o.rotation_euler.z=rot;o.visible_shadow=False
    return o
def asset(k,m,height=1.,align=False):
    token=('ITEM',k,m,height,align)
    if token not in cache:
        r=proj[k];v=bytes3d['p'][r['first']:r['first']+r['total']].astype(np.float32)*r['r']/32767+np.array(r['c'])
        if align:v[:,:2]-=(v[:,:2].min(0)+v[:,:2].max(0))*.5
        v[:,2]*=height
        # Use the survey mesh with shared indexed positions for a light, offline maquette.
        coords,ids=np.unique(np.round(v,5),axis=0,return_inverse=True);ids=ids.reshape(-1,3)
        ids=ids[np.all(ids!=np.roll(ids,1,axis=1),axis=1)]
        cache[token]=mesh(coords.tolist(),ids.tolist(),'ST12 / '+k,m)
    return cache[token]
def locate(o,k):
    a=proj[k]['matrix']
    o.location=a[12:15];o.rotation_euler.z=atan2(a[1],a[0]);o['reference']=k
    assert 0<o.location.x<15 and 0<o.location.y<10
def key(o,field,t,value,idx=None):
    if idx is not None:
        getattr(o,field)[idx]=value;o.keyframe_insert(data_path=field,index=idx,frame=F(t))
    else:setattr(o,field,value);o.keyframe_insert(data_path=field,frame=F(t))
def size(o,t,v):
    key(o,'scale',t,(v,)*3)
def span(o,a,e):
    if a>0:size(o,0,0)
    size(o,a,1);size(o,e,0)
def pos(o,t,p):key(o,'location',t,p)
def blink(c,name,k,p,sz,material,a,e):
    o=label(c,k,*p,sz,material);o.name=name+' '+labels[k][0];span(o,a,e);return o
cube(base,'Base / 150 m²',(7.5,5,-.265),(18.85,13.16,.34),basecol,ed=.092)
cube(base,'Ground',(7.5,5,-.077),(15.06,10.06,.109),roof,ed=.024)
for i in range(31):
    for y in [-.08,10.07]:
        cube(base,'500 mm',(i*.5,y,-.088),(.012,.055 if i%2 else .105,.012),mute if not i%2 else rail)
for j in range(21):
    for x in [-.13,15.13]:
        cube(base,'500 mm',(x,j*.5,-.088),(.109 if not j%2 else .053,.011,.012),mute if not j%2 else rail)
for x in [-1.63,16.63]:
    for y in [-1.29,11.29]:
        roundcut(base,'Pin',(x,y,-.085),.065,.018,steel)
        cube(base,'Slot',(x,y,-.074),(.084,.017,.012),dark,angle=.6)
for n,(_,x,y,u,v) in d['rooms'].items():
    mx=(x+u)*.5;my=(y+v)*.5
    cube(base,'Floor / '+n,(mx,my,-.042),(u-x,v-y,.084),aisle if n=='K' else field if n in ('R1','R3','R5')else fieldB)
    label(base,'zone'+n,mx if n!='K' else 2.4,my,.0047,.241,slip)
for name,x,y,u,v,w in d['walls']:
    wh=(u-x or w,v-y or w);ctr=((x+u)/2,(y+v)/2)
    cube(base,'Partition / '+name,(*ctr,.211),(*wh,.422),roof,ed=.005)
    cube(base,'Coping / '+name,(*ctr,.432),(*wh,.02),cap,ed=.004)
for n,(x,y,w,side) in d['windows'].items():
    cube(base,'Glass / '+n,(x,y,.14),(w,.11,.28),blind)
    cube(base,'Sight '+n,(x,y,.285),(w-.033,.045,.013),glass)
    label(base,n,x,y+(.211 if y<5 else -.211),.008,.150,dark)
for n,(x,y,w,side) in d['doors'].items():
    ext=n in ['E0','W0'] or n.startswith('E')
    along=side in 'NS'
    if ext:
        sx,sy={'S':(0,-.232),'N':(0,.232),'E':(.31,0),'W':(-.31,0)}[side]
        cube(base,'Exterior / '+n,(x,y,-.012),((w-.13) if along else .16,.16 if along else (w-.13),.036),exit)
        label(base,n,x+sx,y+sy,-.056,.146,exit)
    else:
        label(base,n,x if along else x-.226,y-.226 if along else y,.007,.117,dark,rot=0 if along else pi/2)
for n,rect in d['geom'].items():
    x,y,u,v=rect
    if n not in proj or n=='H10':
        cube(units,'H10 / rest',((x+u)/2,(y+v)/2,.139),(u-x,v-y,.278),wood,ed=.03);continue
    if n.startswith('T'):continue
    if n.startswith('G'):
        ob=obj(units,'Cut · '+n,asset(n,blind,.148))
    else:
        ob=obj(units,'Cut · '+n,asset(n,chassis if n in ['P16','P19','P20','P27','P05']else wood if n in ('P01','P04','P17','P28') else plate,.42))
    locate(ob,n)
    ob.location.z*=.42 if n[0]=='P' else .148
    if n.startswith('G') and n!='G5A':label(units,n,(x+u)/2-.72,(y+v)/2,.50,.166,cap)
for k in ['P02','P03','P07','P14','P15','P21','P22','P24','P26','P29','P30','P31']:
    z=obj(units,'Cut · '+k,asset(k,cap if k.startswith('P') and k in ['P03','P21','P26','P31'] else blind,.42))
    locate(z,k);z.location.z*=.42
    if k=='P26':
        for t,x,y,h in d['basin']:pos(z,t,(x,y,h*.42))
for k in ['T1A','T1B','T1F','T2A','T2B','T2F']:
    o=obj(units,'Seat · '+k,asset(k,slate if k[-1]!='F'else copper,.81))
    locate(o,k)
    x,y,_=o.location;label(units,k[:2] if k[-1]!='F' else 'FIX',x,y+(.566 if y<5 else -.566),.016,.157,slip)
for k,d0 in d['leaves'].items():
    for idx,p in enumerate(d0['wings']):
        u,v=p['origin'];vx,vy=p['ax'];nx,ny=p['normal'];l=p['span']
        h=obj(hinges,'HINGE / '+k+'-'+str(idx+1),p=(u,v,0))
        h['portal']=k;h['leaf']=idx;h['reach_m']=l;h['manual_only']=True
        cube(hinges,k+' leaf',(l*.5,0,.227),(l,d0['width'],.442),moving,h,.007)
        cube(hinges,k+' edge',(l*.5,0,.453),(l,d0['width'],.011),lip,h)
        roundcut(hinges,k+' turn',(0,0,.237),.036,.481,steel,h)
        rest=atan2(vy,vx);turn=(vx*ny-vy*nx)*pi*.5
        h.rotation_euler.z=rest
        for a1,a2,b1,b2 in d0['t']:
            for t,angle in [(a1,0),(a2,turn),(b1,turn),(b2,0)]:key(h,'rotation_euler',t,rest+angle,2)
print('MAQUETTE build',len(s.objects),flush=True)
# Mechanical flip clock, two lanes when the group is divided.
label(display,'title',.338,11.01,-.04,.427,white)
label(display,'minor',2.04,11.01,-.04,.185,mute)
label(display,':',4.561,11.01,-.03,.434,red)
for di,x in enumerate([3.885,4.264,4.858,5.237]):
    cube(display,'Clock case',(x,11.01,-.068),(.344,.608,.028),rail,ed=.011)
    digit=[label(display,'clock'+str(v),x,11.01,-.03,.445,white)for v in range(10)]
    current=None
    for t in range(4201):
        new=int(('%02d%02d'%divmod(t,60))[di])
        if current==new:continue
        if current is None:
            for j,item in enumerate(digit):size(item,0,int(j==new))
        else:size(digit[current],t,0);size(digit[new],t,1)
        current=new
    for j,z in enumerate(digit):z.name='Clock %d = %d'%(di,j)
cube(display,'Cue',(7.07,11.01,-.071),(1.35,.526,.032),rail,ed=.013)
for t,rows in groupby(d['cues'],lambda e:e[0]):
    rr=list(rows);k=str(t)
    blink(display,'Marker ','id'+k,(7.07,11.01,-.02),.275,red,t,rr[0][1])
    cue=blink(display,'Cue ','q'+k,(11.727,11.01,-.02),.307,white,t,rr[0][1])
    cue['at_s']=t;cue['track']='ALL' if len(rr)==1 else 'A + B'
for t,a0,b0,desc in d['passes']:
    blink(display,'Hand-off ','hand'+str(t),(12.35,10.55,-.031),.159,lip,t-2,t+3)
for i in range(71):
    x=.5+.2*i
    cube(display,'Minute',(x,-.381,-.073),(.016,.097 if i%5 else .176,.021),off if i%5 else mute)
    if i%5==0:label(display,('tick'+str(i)if 0<i<70 else '00'if not i else'70'),x,-.604,-.05,.138,mute)
cursor=cube(display,'Show time',(.5,-.366,-.047),(.054,.274,.024),red,ed=.005)
pos(cursor,0,(.5,-.366,-.047));pos(cursor,4200,(14.5,-.366,-.047))
for i,(n,m) in enumerate(zip(['P','F','V','L','M','T','A','B'],range(1,9))):
    x=-.26+2.127*i
    roundcut(display,'Legend',(x-.391,-1.03,-.061),.132,.03,palette[n])
    label(display,n if n not in ('M','T')else'M1' if n=='M'else'TA',x-.391,-1.03,-.028,.131,white if n in 'PFAMT'else dark)
    label(display,'line'+str(m),x+.21,-1.03,-.036,.189,white)
# Camera safe default and a higher-resolution angle for an optional second view.
def camera(tag,p,t,scale):
    db=b.data.cameras.new(tag);db.type='ORTHO';db.ortho_scale=scale;db.clip_start=.03;db.clip_end=200
    o=obj(angles,tag,db,p)
    if t:o.rotation_euler=(V(t)-V(p)).to_track_quat('-Z','Y').to_euler()
    return o
over=camera('00 / Metric · 正射',(7.5,5,22),None,19.6)
axon=camera('01 / Rehearsal · 西南轴测',(-2.3,-13,28),(7.5,5,.57),23.9)
close=camera('02 / S5 + D45 · 合流门口',(8.115,7.23,14),None,8.3)
north=camera('03 / V6 · 北闸',(2.33,7.03,10),None,8.9)
for x,y,l,w,col in [(1,2,1280,8,(1,.953,.872)),(12.8,9.1,1260,8,(.819,.911,1.)),(10,2.11,650,5,(1,.94,.844))]:
    db=b.data.lights.new('Softbox','AREA');db.energy=.74*l;db.shape='DISK';db.size=w;db.color=col
    obj(angles,'Softbox',db,(x,y,13.1))
world=b.data.worlds.new('ST12 / Blocking');world.use_nodes=True
bg=world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.425,.492,.502,1);bg.inputs[1].default_value=.66
# A dark camera background without removing the soft indirect ambient.
nd=world.node_tree.nodes;wire=world.node_tree.links
sky=nd.new('ShaderNodeBackground');sky.inputs[0].default_value=(.0028,.006,.0069,1)
lp=nd.new('ShaderNodeLightPath');mix=nd.new('ShaderNodeMixShader')
wire.new(lp.outputs['Is Camera Ray'],mix.inputs[0]);wire.new(bg.outputs[0],mix.inputs[1]);wire.new(sky.outputs[0],mix.inputs[2])
wire.new(mix.outputs[0],next(q for q in nd if q.type=='OUTPUT_WORLD').inputs['Surface'])
def sequence(sc,n):
    sc.name='ST12 · '+str(n)+' 人  /  '+{4:'2 + 2',5:'2 + 3',6:'3 + 3',7:'3 + 4'}[n]
    sc.frame_start=1;sc.frame_end=100800;sc.render.fps=24;sc.sync_mode='FRAME_DROP'
    sc.unit_settings.system='METRIC';sc.unit_settings.length_unit='METERS';sc.camera=over
    sc.world=world;sc.render.engine='CYCLES';sc.cycles.samples=10;sc.cycles.use_denoising=True;sc.cycles.max_bounces=2
    sc.render.resolution_x=2352;sc.render.resolution_y=1656;sc.render.resolution_percentage=100;sc.render.filepath='//renders/block_'+str(n)+'_';sc.render.image_settings.file_format='PNG'
    sc.view_settings.view_transform='Standard'
    sc['readme']='每秒 24 帧，00:00 为第 1 帧。点列在 走位点列.json。123 秒对应第 2953 帧。上排秒表实时跟随。场景切换人数。'
    sc['purpose']='演出平面排练，内扇跟门侧交接表，外门只画边界。人物为示意站标，XY 按排位中心，Z 轴布景为缩高模型。未模拟动态身体。'
    sc['guests']=n
    sc['rate']='24 fps | 4200 s | [1, 100801) | 14 内扇 · 12 次让门 · 101 演出窗口'
    sc['legend']='TA/TB 为两次转场的跟尾位置。LA 为早期软臂。M1、M2 由同一人分时。L 在 64:13 后经 W0 离开。'
    for t,items in groupby(d['cues'],lambda q:q[0]):
        z=list(items);sc.timeline_markers.new(' + '.join(m[2]+' '+m[4]for m in z),frame=F(int(t)))
    sc.frame_set(F(2070))
def orient(track,role):
    p=track['p'];u={'A','B'}
    keys=[]
    for i,(t,x,y) in enumerate(p):
        if i+1<len(p):
            tt,a,b=p[i+1]
            if (abs(a-x)+abs(b-y))>.032 and (tt-t)<21:
                ang=atan2(a-x,-(b-y))
                keys.append((t,ang));keys.append((tt,ang));continue
        if role in ['L','臂','M1','M2']:
            ang=pi if 1680<=t<3881 and role!='臂' else 0
            if role=='M1' and 1525<t<1630:ang=0
            if role=='臂':ang=0
        elif 600<t<1030 or 1320<t<1650 and y<4.24:ang=pi
        elif y>5:ang=0
        elif y<4:ang=pi if t<1090 else 0
        else:ang=0
        keys.append((t,ang))
    return keys
def mobile(c,pin,color,name,role,track):
    h=track['r'];key1=role[:1]
    o=obj(c,'Facing · '+name,par=pin)
    if role in ['L','M1','M2']:
        suit=obj(c,'Suit · '+name,asset(role,color,1.,True),(0,0,.036),o)
        if role=='M1':
            roundcut(c,'Aluminium',(0,-.035,2.287),.141,.499,steel,o)
            roundcut(c,'Lid',(0,-.035,2.54),.148,.023,dark,o)
    else:
        # An actor mark stands, sits or changes rooms. No detailed acting in this planning view.
        top=obj(c,'Torso · '+name,par=o)
        legs=obj(c,'Feet · '+name,par=o)
        cube(c,'Jacket',(0,0,1.157),(.365,.224,.556),color,top,.075)
        cube(c,'Belt',(0,0,.932),(.374,.231,.048),ink,top,.007)
        cube(c,'Head',(0,-.014,1.589),(.205,.218,.245),cap,top,.068)
        roundcut(c,'Cap',(0,-.014,1.689),.128,.075,ink if role!='V' else cap,top)
        cube(c,'Direction',(0,-.142,1.652),(.168,.084,.042),color,top,.019)
        for i in [-1,1]:
            cube(c,'Sleeve',(i*.182,0,1.21),(.094,.158,.432),color,top,.041)
            cube(c,'Glove',(i*.19,-.053,.978),(.081,.089,.135),cap,top,.031)
            cube(c,'Leg',(i*.094,0,.502),(.134,.161,.853),plate,legs,.042)
            cube(c,'Shoe',(i*.094,-.032,.094),(.14,.236,.117),ink,legs,.023)
        if key1 in 'AB' and role!='臂':
            seat=obj(c,'Seat pose · '+name,par=o)
            for i in [-1,1]:
                cube(c,'Seated',(i*.094,-.158,.583),(.138,.44,.14),plate,seat,.047)
                cube(c,'Knee',(i*.094,-.334,.379),(.134,.148,.45),plate,seat,.042)
                cube(c,'Shoe',(i*.094,-.356,.149),(.14,.212,.12),ink,seat,.023)
            size(seat,0,0);size(legs,0,1)
            intervals=[]
            for y0 in [.994,9.006]:
                values=[e for e,x,y in track['p'] if abs(y-y0)<.0001]
                if len(values)>=2:intervals.append([min(values),max(values)])
            assert len(intervals)==2,(role,intervals)
            for a1,a2 in intervals:
                size(seat,a1,1);size(legs,a1,0);size(seat,a2,0);size(legs,a2,1)
                for t,v in [(a1-.85,0),(a1,-.34),(a2,-.34),(a2+.85,0)]:key(top,'location',t,v,2)
            top['seat_times']=str(intervals)
    # Shortest rotation with a bounded transition at a new heading. Angles are illustrative.
    last=None;then=-100
    for t,angle in orient(track,role):
        if last is not None:
            angle=last+(angle-last+pi)%(2*pi)-pi
            if t>then+.85:key(o,'rotation_euler',t-.85,last,2)
        key(o,'rotation_euler',t,angle,2);last=angle;then=t
    # Keep seat posture directed to the appropriate window, not the direction of entry.
    if key1 in 'AB' and role!='臂':
        for n,(a1,a2) in enumerate(intervals):
            if n==0:ang=pi
            else:ang=0
            first=[i for lay in o.animation_data.action.layers for st in lay.strips for bag in st.channelbags for fc in bag.fcurves for i in fc.keyframe_points]
            base=next(i.co.y for i in first if abs(i.co.x-F(a1))<.09)
            ang=base+(ang-base+pi)%(2*pi)-pi
            for marker in first:
                if F(a1)-.02<=marker.co.x<=F(a2)+.02:marker.co.y=ang
    emblem=2.64 if role=='M1'else 2.084 if role=='L'else 1.85
    roundcut(c,'Label rim',(0,0,emblem),.159,.017,white,pin)
    roundcut(c,'Label',(0,0,emblem+.014),.148,.016,color,pin)
    label(c,name,0,0,emblem+.025,.163,dark if name[:1] in 'BLV'else white,pin)
    roundcut(c,'Footprint · '+name,(0,0,.02),h,.018,color,pin,h-.021)
    return o
print('MAQUETTE common',len(s.objects),flush=True)
for n in [7,6,5,4]:
    scene=s if n==7 else b.data.scenes.new('Rehearsal')
    if n!=7:
        for layer in [base,units,hinges,display,angles]:scene.collection.children.link(layer)
    people=collection(str(n)+'P / 演员与观众',scene.collection)
    marks=collection(str(n)+'P / 交接',scene.collection)
    label(people,'people'+str(n),5.879,11.01,-.038,.179,lip)
    sequence(scene,n)
    run=d['runs'][str(n)]
    print('TRACKS',n,len(run['tracks']),flush=True)
    for id_,track in run['tracks'].items():
        a=track['actor'];r=track['role']
        name={'臂':'LA','尾A':'TA','尾B':'TB'}.get(r,r)
        col=palette[name[0]]
        root=obj(people,str(n)+'P / '+id_+' · '+name)
        root['track']=id_;root['role']=r;root['name']=a;root['radius_m']=float(track['r'])
        if id_ in run['mapping']:root['room_marks']=str(run['mapping'][id_])
        for t,x,y in track['p']:pos(root,t,(x,y,0))
        span(root,track['p'][0][0],track['p'][-1][0]+1/48)
        mobile(people,root,col,name,r,track)
    for t,an,bn,desc in d['passes']:
        def at(k):
            z=run['tracks'][k]['p']
            for (p,x,y),(q,u,v) in zip(z,z[1:]):
                if p<=t<=q:
                    r=(t-p)/(q-p)
                    return (x+(u-x)*r,y+(v-y)*r)
        u,v=at(an);x,y=at(bn);dist=hypot(x-u,y-v)
        hi=obj(marks,'Near · '+desc,p=((x+u)*.5,(y+v)*.5,1.882))
        hi.rotation_euler.z=atan2(y-v,x-u)
        cube(marks,'Pair',(0,0,0),(dist-.33,.035,.018),red,hi,.005)
        for sig in [1,-1]:roundcut(marks,'Contact',(sig*dist/2,0,0),.193,.017,red,hi,.172)
        span(hi,t-2,t+3)
        hi['clock_s']=t
    scene.frame_set(F(2070))
for action in b.data.actions:
    for layer in action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    kind='CONSTANT' if fc.data_path=='scale'else'LINEAR'
                    for k in fc.keyframe_points:k.interpolation=kind
                    fc.update()
for ar in b.context.screen.areas:
    if ar.type=='VIEW_3D':
        sp=ar.spaces.active;sp.overlay.show_overlays=False
        sp.shading.type='SOLID';sp.shading.color_type='MATERIAL';sp.shading.light='STUDIO';sp.shading.studio_light='paint.sl'
        sp.shading.show_cavity=True;sp.shading.cavity_type='WORLD';sp.shading.show_object_outline=False
        sp.region_3d.view_location=V((7.5,5,.0));sp.region_3d.view_rotation=over.rotation_euler.to_quaternion()
        sp.region_3d.view_distance=11;sp.region_3d.view_perspective='CAMERA';sp.region_3d.view_camera_zoom=9
b.context.window.scene=s
s.frame_set(F(2070));b.context.view_layer.update()
file=DEPT['04']/'ST12_走位排演.blend'
print('SCENES',[(sc.name,len(sc.objects),len(sc.timeline_markers)) for sc in b.data.scenes],flush=True)
if 'save' in sys.argv:b.ops.wm.save_as_mainfile(filepath=str(file),compress=True,relative_remap=False)
if 'proof' in sys.argv:
    for tm,shot in [(2070,over),(1587,axon),(2580,over),(146,over),(2490,over),(2068,close),(3795,north)]:
        s.frame_set(F(tm));s.camera=shot;s.render.resolution_percentage=62;s.cycles.samples=4;s.render.threads_mode='FIXED';s.render.threads=3
        s.render.filepath=str(BUILD/('block-'+str(tm)+'.png'));b.ops.render.render(write_still=True)

