# coding: utf-8
"""STATION 12 | procedural Blender stage / run with Blender 5.2 -b --factory-startup"""
import bpy as b, math, os, sys, random, time, json, traceback
from math import pi,cos,sin,radians,sqrt
from mathutils import Vector, Euler, Quaternion, Matrix
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import louvres as fins
from plan import BASE,BUILD,DEPT,rooms,mids,walls,doors,windows,props,H,service_marks
random.seed(12)
t0=time.time()
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.name='ST12 | 8 POV + Survey'
s.unit_settings.system='METRIC'
s.unit_settings.scale_length=1.
s.world=b.data.worlds.new('Cold overcast')
s.world.use_nodes=True
nodes=s.world.node_tree.nodes
bg=next(n for n in nodes if n.type=='BACKGROUND')
bg.inputs[0].default_value=(.13,.18,.21,1)
bg.inputs[1].default_value=.16
s.render.engine='CYCLES'
s.render.film_transparent=False
s.render.fps=24
s.render.resolution_percentage=100
s.render.resolution_x=1600;s.render.resolution_y=900
s.cycles.samples=16;s.cycles.use_denoising=True;s.cycles.max_bounces=4
s.cycles.diffuse_bounces=2;s.cycles.glossy_bounces=2
s.view_settings.view_transform='AgX'
try:s.view_settings.look='AgX - Medium High Contrast'
except TypeError:pass
b.context.preferences.filepaths.save_version=0
D=DEPT['04'] if not os.getenv('AUDITION') else BUILD/'audition'
D.mkdir(exist_ok=True)
lib=D/'道具';lib.mkdir(exist_ok=True)
dl=D/'演员';dl.mkdir(exist_ok=True)
def col(name,par=None):
    a=b.data.collections.new('COL-'+name)
    (par or s.collection).children.link(a)
    return a
arch=col('01 Architecture');deco=col('02 Pipework & fittings');pr=col('03 Prop assemblies');actors=col('04 Cast');lgt=col('05 Light');cams=col('06 Cameras');live=col('07 Stage FX')
ceiling=col('08 Ceiling · toggle for plan')
pc={};cur=arch;parent=None
def switch(coll,root=None):
    global cur,parent
    cur=coll;parent=root
def obj(name,data=None,loc=(0,0,0),rot=(0,0,0),m=None):
    o=b.data.objects.new(name,data);cur.objects.link(o)
    if parent is not None:o.parent=parent
    o.location=loc;o.rotation_euler=rot
    if m and not data.materials:data.materials.append(m)
    return o
def empty(name,p=(0,0,0),a=0):
    o=obj(name,None,p,(0,0,radians(a)));o.empty_display_size=.12;return o
def linear(h):
    if isinstance(h,tuple):return h
    return tuple((int(h[i:i+2],16)/255)**2.2 for i in (0,2,4))
def mat(name,h,metal=0,rough=.62,noise=0,glow=0,scale=4):
    m=b.data.materials.new('MAT-'+name);m.use_nodes=True;c=linear(h)
    m.diffuse_color=(*c,1);m.metallic=metal;m.roughness=rough
    tr=m.node_tree;ns=tr.nodes;link=tr.links.new
    bs=next(n for n in ns if n.type=='BSDF_PRINCIPLED');bs.inputs['Base Color'].default_value=(*c,1)
    bs.inputs['Metallic'].default_value=metal;bs.inputs['Roughness'].default_value=rough
    if glow:
        bs.inputs['Emission Color'].default_value=(*c,1);bs.inputs['Emission Strength'].default_value=glow
    if noise:
        tex=ns.new('ShaderNodeTexCoord');tex.location=(-920,100)
        n=ns.new('ShaderNodeTexNoise');n.location=(-720,100)
        n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=4;n.inputs['Roughness'].default_value=.75
        link(tex.outputs['Object'],n.inputs['Vector'])
        ramp=ns.new('ShaderNodeValToRGB');ramp.location=(-470,180)
        v=ramp.color_ramp.elements
        v[0].position=.32;v[0].color=(*[f*(1-noise) for f in c],1)
        v[1].position=.65;v[1].color=(*[min(1,f*(1+noise*.52)) for f in c],1)
        link(n.outputs['Fac'],ramp.inputs[0]);link(ramp.outputs[0],bs.inputs['Base Color'])
        a=ns.new('ShaderNodeBump');a.location=(-250,-180);a.inputs['Strength'].default_value=noise*.36;a.inputs['Distance'].default_value=.015
        link(n.outputs[0],a.inputs['Height']);link(a.outputs[0],bs.inputs['Normal'])
    return m
wall=mat('Watermarked mineral plaster','a59e83',noise=.91,scale=2)
green=mat('Oil paint · hospital turquoise','357974',noise=.76)
iron=mat('Hammerite','37484a',1,.44,.48)
sea=mat('Teal lacquer','326061',noise=.48)
dark=mat('Carbon','151b22',0,.69,.26)
black=mat('Void','06090c')
rust=mat('Oxide','a44829',0,.73,.89,scale=13)
red=mat('Red lead','b42917',noise=.44)
off=mat('Chalk','e7d9b0',noise=.24)
mustard=mat('Hazard ochre','dda342',noise=.5)
rubber=mat('Rubber','212429',0,.87,.40)
nickel=mat('Satin aluminium','c0c6c6',1,.34,.19,scale=19)
steel=mat('Rail steel','657074',1,.53,.49)
brass=mat('Brass','e59946',1,.39,.34)
enamel=mat('Enamel','dfdfcf',0,.24)
navy=mat('Ink border','243e52')
slab=mat('Dusty concrete','686a64',noise=.67,scale=2.3)
wood=mat('Walnut','704431',noise=.51)
leather=mat('Seat vinyl','5a332a',0,.48,.43)
vinyl=mat('Rescue padding','526767',0,.45,.39)
tile=mat('Porcelain wall','90a39b',0,.34,.22)
linen=mat('Canvas','b5b098',0,.95,.45)
flesh=mat('Clay','c88762',0,.67,.18)
lumen=mat('Caged bulbs','ffc27a',glow=.46)
ice=mat('Tube glass','c1eaed',glow=.28)
amber=mat('Amber lens','ff751a',glow=2.1)
signal=mat('Signal','ff3512',glow=2.0)
screen=mat('P31 CRT','65be9e',glow=.55)
escape=mat('Exit','168957',glow=.82)
phos=mat('Letter','def5dd',glow=.63)
def mesh(name,vs,fs,m,sm=False):
    d=b.data.meshes.new(name);d.from_pydata(vs,[],fs);d.update()
    if m:d.materials.append(m)
    if sm:
        for f in d.polygons:f.use_smooth=True
    return d
cache={}
def box(name,p,size,m,bev=0,rot=(0,0,0)):
    key=('b',*map(lambda n:round(n,5),size),m.name)
    if key not in cache:
        x,y,z=(k/2 for k in size)
        cache[key]=mesh(name,[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
    o=obj('GEO-'+name,cache[key],p,rot)
    if bev:
        md=o.modifiers.new('Soft milled edge','BEVEL');md.width=min(bev,min(size)*.42);md.segments=2;md.harden_normals=True
    return o
def loft(name,profiles,m,p=(0,0,0),n=18,rot=(0,0,0),wrinkle=0):
    vs=[];fs=[]
    for j,(z,xr,yr,*offset) in enumerate(profiles):
        ox,oy=offset if offset else (0,0)
        for i in range(n):
            t=i*2*pi/n;f=1+wrinkle*(sin(i*6+j*2)+.6*cos(j*11-i*3.3))
            vs.append((ox+xr*cos(t)*f,oy+yr*sin(t)*f,z))
        if j:
            for i in range(n):
                a=(j-1)*n+i;c=(j-1)*n+(i+1)%n
                fs.append((a,c,c+n,a+n))
    fs.extend([tuple(reversed(range(n))),tuple(range(len(vs)-n,len(vs)))])
    d=mesh(name,vs,fs,m,True)
    d.polygons[-1].use_smooth=False;d.polygons[-2].use_smooth=False
    return obj('GEO-'+name,d,p,rot)
def cy(name,p,r,h,m,axis='z',n=20,r2=None):
    if r2==None:r2=r
    ang={'x':(0,pi/2,0),'y':(pi/2,0,0),'z':(0,0,0)}
    key=('c',round(r,5),round(h,5),round(r2,5),m.name,n)
    if key not in cache:
        o=loft(name,[(-h/2,r,r),(h/2,r2,r2)],m,p,n,ang[axis])
        cache[key]=o.data;return o
    return obj('GEO-'+name,cache[key],p,ang[axis])
def rod(name,a,bb,r,m,r2=None,n=14):
    a=Vector(a);bb=Vector(bb);v=bb-a;o=cy(name,(a+bb)*.5,r,max(.0001,v.length),m,n=n,r2=r2)
    o.rotation_euler=v.to_track_quat('Z','Y').to_euler();return o
def ball(name,p,rs,m,rot=(0,0,0),n=16):
    if type(rs) in (float,int):rs=(rs,rs,rs)
    key=('s',tuple(rs),m.name,n)
    if key not in cache:
        x,y,z=rs
        o=loft(name,[(z*sin(t),x*cos(t),y*cos(t)) for t in [-1.56+j*3.12/10 for j in range(11)]],m,p,n,rot)
        cache[key]=o.data;return o
    return obj('GEO-'+name,cache[key],p,rot)
def path(name,coords,r,m,smooth=True,cycle=False):
    c=b.data.curves.new(name,'CURVE');c.dimensions='3D';c.resolution_u=6;c.bevel_depth=r;c.bevel_resolution=2;c.use_fill_caps=True
    sp=c.splines.new('BEZIER' if smooth else 'POLY');sp.use_cyclic_u=cycle
    if smooth:
        sp.bezier_points.add(len(coords)-1)
        for pt,v in zip(sp.bezier_points,coords):pt.co=v;pt.handle_left_type=pt.handle_right_type='AUTO'
    else:
        sp.points.add(len(coords)-1)
        for pt,v in zip(sp.points,coords):pt.co=(*v,1)
    c.materials.append(m);return obj('GEO-'+name,c)
def ring(name,p,r,tube,m,axis='y',n=36):
    a=[(r*cos(i*2*pi/n),r*sin(i*2*pi/n)) for i in range(n)]
    coords=[Vector(p)+Vector((u,0,v) if axis=='y' else (u,v,0) if axis=='z' else (0,u,v)) for u,v in a]
    return path(name,coords,tube,m,False,True)
font=b.data.fonts.load(os.getenv('ST12_FONT','/System/Library/Fonts/Supplemental/Arial Bold.ttf'))
def bake_type():
    # Deliver self-contained stencil outlines without embedding a commercial font file.
    b.context.view_layer.update()
    dg=b.context.evaluated_depsgraph_get()
    for o in list(s.objects):
        if o.type!='FONT':continue
        data=o.data
        mesh=b.data.meshes.new_from_object(o.evaluated_get(dg),depsgraph=dg)
        name=o.name
        obj=b.data.objects.new(name+' outlines',mesh)
        obj['legend']=data.body
        for c in o.users_collection:c.objects.link(obj)
        obj.parent=o.parent;obj.matrix_parent_inverse=o.matrix_parent_inverse.copy();obj.matrix_basis=o.matrix_basis.copy()
        b.data.objects.remove(o,do_unlink=True);obj.name=name
        if data.users==0:b.data.curves.remove(data)
    b.context.view_layer.update()
def letters(txt,p,h,m,rot=(pi/2,0,0),limit=0):
    f=b.data.curves.new('Stencil · '+txt,'FONT');f.body=txt;f.font=font;f.size=h;f.align_x='CENTER';f.align_y='CENTER';f.extrude=.0006;f.resolution_u=3;f.materials.append(m)
    o=obj('GEO-Type '+txt,f,p,rot)
    if limit:o.scale.x=min(1,limit/(len(txt)*h*.64))
    return o
def key(o,attr,t,val):
    setattr(o,attr,val);o.keyframe_insert(attr,frame=t)
def at(o,t,p):key(o,'location',t,p)
def turn(o,t,a):key(o,'rotation_euler',t,a)
def uv(h):return (round(h[0],4),round(h[1],4),round(h[2],4))
def marker(k,pt):
    o=empty('PT-'+k,pt);o['cue']=k;return o
# Treat the performance windows as open optical surfaces; frame, guard, dirt and mullions modelled around them.
switch(arch)
box('Foundation',(7.5,5,-.105),(15,10,.19),dark)
for id,(label,x,y,u,v) in rooms.items():
    fm=slab if id not in ('R2','R5','K') else iron
    nx,ny=(max(1,round((u-x)/1.1)),max(1,round((v-y)/1.05)))
    for i in range(nx):
        for j in range(ny):
            a=(u-x)/nx;d=(v-y)/ny
            box('Floor '+id,(x+(i+.5)*a,y+(j+.5)*d,-.01),(a-.006,d-.006,.02),fm,.003)
    if id!='K':
        cx,cyy=mids[id];z=.003
        for xx in [x+.27,u-.27]:
            box('Perimeter stripe',(xx,cyy,z),(.022,v-y-.42,.005),mustard)
        for yy in [y+.28,v-.28]:
            box('Perimeter stripe',(cx,yy,z),(u-x-.52,.022,.005),mustard)
        if id in ('R2','R5'):
            for k in range(29):
                box('Hatch serration',(5.09+.135*k,1.61 if id=='R2' else 8.39,.006),(.062,.15,.007),mustard,rot=(0,0,-.4))
    switch(ceiling)
    box('Roof '+id,((x+u)/2,(y+v)/2,3.48),(u-x,v-y,.16),iron)
    switch(arch)
for id,x,y,u,v,th in walls:
    hor=abs(y-v)<.001;ll=(u-x)+(v-y);a=(x+u)/2;d=(y+v)/2
    def bar(name,z,h,w,m,bev=0):
        box(name,(a,d,z),(ll,w,h) if hor else (w,ll,h),m,bev)
    bar('Plinth',.09,.18,th+.03,iron)
    bar('Dado',.77,1.18,th,green)
    bar('Shadow line',1.389,.058,th+.012,off)
    bar('Painted plaster',2.409,1.982,th,wall)
    bar('Cornice',3.22,.20,th+.04,iron)
    if ll>1.7:
        for i in range(int(ll/1.2)):
            xx=x+(i+.5)*ll/int(ll/1.2) if hor else x
            yy=y if hor else y+(i+.5)*ll/int(ll/1.2)
            box('Pilaster',(xx,yy,1.64),(.055,th+.04,3.28) if hor else (th+.04,.055,3.28),steel)
# door clear openings; exterior leaves parked outward, access wings folded into wall returns.
for k,(x,y,w,side) in doors.items():
    ang=dict(N=0,S=180,E=-90,W=90)[side]
    if k.startswith('S'):ang+=180
    switch(arch);rt=empty('Threshold '+k,(x,y,0),ang);switch(arch,rt)
    h=2.88 if k.startswith('S') or k in ('W0','E0') else 2.4
    for side in [-1,1]:
        box('Jamb '+k,(side*(w/2-.026),0,h/2),(.052,.21,h),iron,.007)
        for z in [.23,1.5,h-.22]:
            cy('Anchor',(side*(w/2-.026),-.109,z),.014,.014,nickel,'y',8)
    box('Header '+k,(0,0,(H+h)/2),(w,.155,H-h),green)
    box('Top frame',(0,0,h), (w,.22,.08),iron,.01)
    if k[0] in 'EW':
        box('Exit housing',(0,-.121,h+.15),(.46,.065,.185),escape,.012)
        letters('EXIT  '+k,(0,-.158,h+.15),.091,phos)
        # Physical exit in its usual closed, unlocked state. The survey drawing shows the opening swing.
        yaw=empty('Free outward swing '+k,(w*.5-.053,0,0));switch(arch,yaw)
        yy=(w-.105)/2
        box('Outward leaf '+k,(0,yy,h/2-.018),(.053,2*yy,h-.047),sea,.01)
        for z in [.68,1.74]:box('Leaf inset',(-.036,yy,z),(.021,w-.22,.85),green,.006)
        box('Panic bar',(-.073,yy,1.05),(.066,w-.20,.055),nickel,.01)
        for f,rot in [(1,pi/2),(1920,pi/2),(1921,0),(2160,0),(2161,pi/2),(2736,pi/2)]:
            turn(yaw,f,(0,0,rot))
    else:
        box('Track sign',(0,-.115,h+.128),(.62,.032,.175),dark)
        letters(k,(0,-.138,h+.127),.12,off)
        if k.startswith('D'):
            mask=empty('Acoustic portal optical state '+k)
            switch(arch,mask)
            box('D sealing field',(0,0,1.177),(w-.106,.081,2.352),green,.017)
            for j in [-1,1]:
                box('D lining',(0,j*.049,1.60),(w-.26,.018,.95),sea,.009)
                box('D plate',(-j*.30,j*.062,1.15),(.133,.019,.36),steel,.013)
                box('D sill',(0,j*.049,.25),(w-.24,.02,.28),iron,.009)
                for z in (.51,2.10):
                    box('D surround',(0,j*.052,z),(w-.12,.024,.037),steel)
            for f,sz in [(1,1),(1920,1),(1921,.00001),(2160,.00001),(2161,1),(2736,1)]:key(mask,'scale',f,(sz,)*3)
for k,(x,y,w,_) in windows.items():
    switch(arch)
    box('Window sill '+k,(x,y,.19),(w,.155,.38),iron)
    box('Window soffit '+k,(x,y,3.1),(w,.155,.60),iron)
    for j in [-1,1]:box('Frame reveal',(x+j*w/2,y,1.61),(.066,.196,2.52),steel)
    for z in [.38,2.8]:box('Frame reveal',(x,y,z),(w,.198,.056),steel)
# Detailing on side walls
for idx in range(1,7):
    k='R'+str(idx);nm,x,y,u,v=rooms[k]
    switch(deco)
    cx,yy=mids[k];sn=1 if idx<4 else -1
    st=empty('Trunk '+k,(cx,yy,0),0 if idx<4 else 180)
    switch(deco,st)
    length=u-x-.33
    for j in range(3):
        Y=1.38-.175*j; Z=3.18 if j!=2 else 3.22;r=(.073,.05,.035)[j]
        cy('Steam return',(0,Y,Z),r,length,(red,steel,brass)[j],'x')
        for t in [-.40,-.16,.22,.40]:
            cy('Pipe collar',(length*t,Y,Z),r+.018,.064,iron,'x')
    for t in [-.4,.22]:box('Carrier',(length*t,1.18,3.06),(.062,.72,.07),steel)
    path('Black cable',[(-length/2,1.49,2.96),(-1,1.45,2.86),(0,1.4,3.07),(1,1.5,2.96),(length/2,1.42,3.06)],.018,dark)
    for j in range(2):
        X=-length/2+.096+j*.114
        path('Riser',[(X,-1.68,.08),(X,-1.68,2.71),(X,-1.59,2.92),(X,-.19,2.98)],.035,(rust,iron)[j],False)
        for h in [.28,1.35,2.33]:cy('Coupling',(X,-1.68,h),.054,.07,steel)
    if idx!=3:
        box('Station ID plate',(-.18,-1.891,2.34),(1.90,.035,.58),sea,.015)
        letters('0'+str(idx)+'   /   '+['ВЕТЕР','ЮГ','СВЯЗЬ','БЛОК','СЕВЕР','ШЛЮЗ'][idx-1],(-.18,-1.869,2.34),.268,off,(pi/2,0,pi),1.75)
    for sign in [-1,1]:
        xx=sign*(length/2-.056)
        for j in range(5):box('Service tile',(xx,-1.35+.28*j,.72),(.025,.264,1.),green if k!='R4' else tile)
    # service ribs support upper trusses
    for dx in [-1.6,1.6]:box('Ceiling joist',(dx,0,3.32),(.112,4.05,.12),steel)
    if idx in (2,5,3):
        for dx in [-1,1]:
            wallx=dx*(length*.5-.045)
            for step in range(3):
                yj=.02+.14*step
                cy('Trunk bend',(wallx,yj,2.97),.041,.80,iron,'z')
# actor lane remains clear, blackout screens behind each portal (keyed per shot)
switch(deco)
for j in [0,1]:
    for i in range(19):box('K flush paint',(i*.76+.57,4.36+j*1.28,.002),(.65,.044,.002),mustard)
for i in range(14):
    cy('K cable',(7.5,4.54+i*.07,3.22),.024,14.8,rust if i%3==1 else steel,'x',10)
# Auxiliary architectural reservations share A04 coordinates. Local Z datum is center.
tech=col('09 Services · A04')
for i in range(1,7):
    x,y=mids['R'+str(i)]
    bank=col('A04 · R'+str(i),tech)
    for name,u,v,z,group,title in service_marks(i):
        if name[0]=='Q' or name[0]=='L' and not name.startswith('LX'):continue
        switch(bank)
        azi=math.degrees(math.atan2(x-u,v-y))
        if name[0]=='X':azi=(90 if i in [1,6] else -90)
        if group=='AIR':azi=0
        anchor=empty('REF-'+name,(u,v,z),azi);anchor['note']=title+' / reservation';switch(bank,anchor)
        if group=='AUDIO':
            box('Rear horn',(0,0,0),(.243,.17,.291),iron,.025)
            for spk_z,r in ((-.032,.082),(.091,.026)):
                cy('Sound cone',(0,-.089,spk_z),r,.014,rubber,'y')
                cy('Driver',(0,-.098,spk_z),r*.41,.013,steel,'y')
            for xx in [-.084,.084]:box('Guard',(xx,-.101,0),(.008,.019,.254),steel)
        if group=='LIGHT':
            cy('Room practical',(0,0,0),.081,.228,iron,'y')
            cy('Optic',(0,-.113,-.014),.054,.016,steel,'y')
            for d in [-1,1]:box('Shutter side',(.084*d,-.132,-.01),(.007,.095,.137),iron,.003)
        if group=='MEDIA':
            box('Camera bracket',(0,.067,.112),(.066,.045,.26),steel)
            ball('Observation',(0,0,0),(.095,.091,.087),iron)
            cy('Lens',(0,-.082,-.024),.038,.042,navy,'y')
        if group=='AIR':
            box('Vent body',(0,0,.032),(.5,.292,.094),iron,.016)
            for j in range(10):box('Slotted register',(-.20+.044*j,0,-.018),(.019,.254,.026),steel,.003,(0,.312,0))
        if group=='CALL':
            box('Stop call',(0,0,0),(.131,.053,.184),mustard,.008)
            cy('Help request',(0,-.037,0),.044,.039,red,'y')
            box('Location',(0,-.032,.069),(.091,.009,.013),off)
for i in range(3):
    switch(tech);obj0=empty('REF-K'+str(i+1),(2.5+5*i,5.,2.95));switch(tech,obj0)
    cy('K bracket',(0,0,.12),.022,.27,steel)
    ball('Coverage',(0,0,0),(.106,.106,.071),navy)


# Modular set inventory · each module is built in local coordinates looking down -Y
moving={};fans=[];meterNeedles=[];skin=[]
def gauge(x,y,z,r,m=off):
    cy('Seal',(x,y,z),r,.047,iron,'y',32)
    cy('Meter face',(x,y-.024,z),r*.85,.008,m,'y',32)
    ring('Nickel bezel',(x,y-.034,z),r*.91,r*.052,nickel)
    for i in range(13):
        t=-2.2+i*4.4/12
        box('Index',(x+r*.66*sin(t),y-.032,z+r*.66*cos(t)),(.035*r,.006,.16*r),red if i>9 else black,rot=(0,t,0))
    meterNeedles.append(rod('Pointer',(x,y-.04,z),(x+.21*r,y-.04,z+.56*r),.039*r,red))
    cy('Boss',(x,y-.041,z),.087*r,.012,iron,'y',12)
def dial(x,y,z,r,clr=iron):
    cy('Potentiometer',(x,y,z),r,.049,clr,'y',14)
    box('Notch',(x,y-.026,z+r*.53),(.006,.004,r*.63),off)
def vent(x,y,z,lenx,h,n):
    box('Air intake',(x,y,z),(lenx,.019,h),black)
    for i in range(n):box('Slat',(x,y-.012,z-h*.42+.84*h*i/(n-1)),(lenx*.96,.019,h*.32/n),steel)
def tube(name,a,bb,r,m):
    rod(name,a,bb,r,m)
    for p in [a,bb]:ball('End cap',p,r,m,n=10)
def smallbase(w,d,h,m,leg=.019):
    for i in [-1,1]:
        for j in [-1,1]:
            x=i*(w*.5-.048);y=j*(d*.5-.048)
            box('Square leg',(x,y,h*.5),(2*leg,2*leg,h),m,.004)
            cy('Foot',(x,y,.022),leg*1.4,.044,rubber,n=12)
        box('Brace',(0,i*(d*.5-.048),h*.26),(w-.047,.029,.04),m)
def controls(w,d,h):
    box('Central plate',(0,-d/2,h*.55),(w*.93,.024,h*.72),sea,.021)
    for i in range(3):
        gauge((i-1)*w*.298,-d/2-.017,h*.664,min(w*.106,h*.155))
    for i in range(8):
        xx=(i-3.5)*w*.104
        if i<5:dial(xx,-d/2-.039,h*.34,.028)
        else:cy('Indicator',(xx,-d/2-.043,h*.34),.023,.041,[amber,screen,signal][i-5],'y')
def pressurewheel(x,y,z,r):
    ring('Wheel',(x,y,z),r,.016,red)
    for j in range(3):
        a=j*2*pi/3
        rod('Spoke',(x,y,z),(x+r*cos(a),y,z+r*sin(a)),.012,red)
    cy('Hub',(x,y+.01,z),.032,.1,brass,'y')
def cushion(w,m):
    box('Seat pan',(0,.094,.427),(w,.464,.142),m,.058)
    box('Back bolster',(0,.302,.856),(w,.145,.797),m,.056,(-.115,0,0))
    box('Head pad',(0,.29,1.17),(w*.85,.168,.213),m,.063,(-.11,0,0))
    for j in range(3):box('Seam',(0,.222+.012*j,.73+.10*j),(w*.91,.015,.022),dark,.004)
    for j in [-1,1]:
        box('Arm post',(j*w*.515,.127,.502),(.031,.052,.34),steel,.01)
        box('Armrest',(j*w*.515,.066,.659),(.046,.351,.057),rubber,.017)
    box('Toe plate',(0,-.287,.129),(w,.32,.062),iron,.017)
    for j in range(4):box('Grip',(0,-.40+j*.063,.164),(w-.06,.018,.01),rubber,.003)
def bench(n,w,d,h,typ):
    three=typ!='fixed'
    box('Chassis',(0,.132,.058),(w-.034,.411,.116),iron,.019)
    # Continuous lower plinth, recessed from moving toe plates.
    box('Plinth',(0,.028,.021),(w-.042,d-.084,.042),dark,.009)
    for sign in [-1,1]:
        for side in [-1,1]:
            cy('Foundation bolt',((w/2-.09)*side,.114+.163*sign,.119),.019,.024,nickel,n=6)
    if three:
        if typ=='roll':
            cy('Longitudinal bearing',(0,.09,.237),.079,.587,steel,'y')
            for xx in [-.49,.49]:
                cy('Actuator base' if xx<0 else 'Passive damper',(xx,.077,.173),.061,.128,iron)
                ram=cy('Pushrod' if xx<0 else 'Follower',(xx,.077,.244),.029,.075,nickel)
                moving[n+('Ram-' if xx<0 else 'Ram+')]=ram
        else:
            for xx in [-.59,.59]:
                cy('Guide post',(xx,.103,.19),.062,.14,steel)
                rodtop=cy('Guide plunger',(xx,.103,.215),.039,.13,nickel)
                moving[n+('Guide-' if xx<0 else 'Guide+')]=rodtop
            cy('Central lift column',(0,.11,.18),.09,.128,brass)
            moving[n+'Lift']=cy('Braked drive',(0,.11,.215),.061,.128,nickel)
        box('Accordion guard',(0,.054,.207),(w-.095,.533,.146),rubber,.02)
        for z in [.16,.19,.22,.25]:box('Bellows fold',(0,.054,z),(w-.055,.562,.013),steel,.005)
    before=parent
    q=empty(n+' · seat carriage',(0,0,.237));moving[n]=q
    switch(cur,q)
    box('Carrier',(0,.09,.078),(w-.032,.488,.075),steel,.013)
    for i in range(3 if three else 1):
        loc=empty('Seat %d'%(i+1),(((i-1)*.523 if three else 0),0,-.237))
        switch(cur,loc);cushion(.461,leather if typ=='roll' else vinyl if three else dark)
        box('Number plate',(0,.194,1.176),(.144,.019,.086),mustard)
        letters(('F' if not three else str((i+1)+(3 if n[-1]=='B' else 0))),(0,.181,1.179),.077,dark)
        switch(cur,q)
    switch(cur,before)
def portal(n,w,d,h,kind):
    for side in [-1,1]:
        x=side*(w/2-.074)
        box('Portal jamb',(x,0,h/2),(.141,d,h),sea,.014)
        box('Portal liner',(x,-d/2-.005,h/2),(.068,.029,h-.055),iron,.012)
        for i in range(9):cy('Flange bolt',(x,-d/2-.023,.13+i*.307),.018,.027,brass,'y',6)
    box('Beam',(0,0,.20),(w-.13,d-.011,.245),sea,.017)
    hh=.11 if kind=='blind' else .245
    box('Beam',(0,0,h-(hh*.5 if kind=='blind' else .122)),(w-.13,d-.011,hh),sea,.017)
    box('Kickplate',(0,-d*.43,.199),(w-.19,.024,.192),iron)
    for sign in [-1,1]:
        for i in range(5):
            box('Striped panel',(sign*(w/2-.33-i*.116),-d*.51,.192),(.055,.018,.159),mustard,rot=(0,-.38,0))
    box('Portal tag',(0,-d/2-.012,h-.119),(1.50,.03,.17),dark)
    letters(dict(vent='ВЕНТ.  /  12',shaft='ЮГ  •  01',blind='БЛОК  12',glass='ПАЛАТА  02',cage='СЕВЕР  •  02',gate='ЗАТВОР  12')[kind],(0,-d/2-.031,h-.118),.109,off)
    if kind=='gate':
        for sign in [-1,1]:
            for j in range(3):
                x=sign*(w/2-.327+j*.015)
                q=empty('Fold '+str(sign)+' '+str(j),(x,.122-j*.118,0));moving['gate'+str(sign)+'_'+str(j)]=q
                rt=parent;switch(cur,q)
                box('Shutter',(0,0,1.476),(.39,.072,2.31),green,.011)
                box('Vertical band',(-sign*.16,-.041,1.476),(.049,.022,2.30),iron)
                for z in [.48,.94,1.40,1.86,2.32]:
                    box('Slab rib',(0,-.043,z),(.37,.016,.056),steel)
                    for a in [-.119,.119]:cy('Stud',(a,-.054,z),.012,.018,nickel,'y',6)
                for i in range(4):
                    box('Shutter hazard',(0,-.043,1.13+i*.11),(.329,.009,.041),mustard,rot=(0,sign*.24,0))
                switch(cur,rt)
    elif kind=='blind':
        for j in range(12):
            o=box('Louver',(0,0,.45+fins.pitch*j),(fins.leaf_width,fins.depth,fins.leaf_height),steel,.009,(1.24,0,0))
            moving['blind%d'%j]=o
    elif kind=='vent':
        for sign in [-1,1]:
            for i in range(14):
                box('Vent slat',(sign*(w/2-.316),-.01,.41+.164*i),(.367,.097,.096),iron,.013,(.34,0,0))
        for z in [.52,2.36]:cy('Edge rail',(0,-.05,z),.037,w-.36,steel,'x')
        box('Catch screen',(0,-.02,2.51),(w-.32,.05,.139),iron)
    elif kind=='shaft' or kind=='cage':
        for sign in [-1,1]:
            q=empty('Moving indicators',(sign*(w/2-.289),-.022,0))
            for j in range(8):
                z=.48+.29*j
                box('Number tape',(q.location.x,.016,z),(.227,.055,.325),dark)
                o=box('Tick',(q.location.x,-.04,z),(.184,.034,.061),mustard,rot=(0,sign*.18,0))
                moving[n+'tape'+str(sign)+'_'+str(j)]=o
            for z in [.59,2.41]:cy('Spool',(q.location.x,-.016,z),.079,.256,iron,'x')
            cy('Running rail',(sign*(w/2-.48),-.04,1.5),.023,2.36,steel)
        for z in [.49,2.37]:cy('Crash rail',(0,-.031,z),.032,w-.76,steel,'x')
        for i in range(9):
            box('Signal',(i*.105-.42,-.095,.35),(.073,.019,.04),signal if i==0 else amber)
        if n=='G5':
            # Fixed window pocket. Player and performer never enter the drop envelope.
            box('Cap receiver',(.056,.093,.524),(.730,.305,.038),iron,.009)
            box('Black felt',(.056,.093,.548),(.709,.295,.010),leather,.003)
            box('Well return',(.056,-.054,.558),(.73,.021,.052),sea,.005)
            for q in (-.24,.35):
                box('Pad cleat',(q,.068,.422),(.046,.163,.168),steel,.007)
            # The T-section beside the receiver masks the pivot. The post stays in the glazing cassette.
            box('Control upright',(.43,-.030,.956),(.075,.048,.862),dark,.007)
            for j in [-1,1]:
                box('Channel fold',(.43+.034*j,-.061,.956),(.007,.025,.856),iron,.003)
            box('Signal box pad',(.43,.026,1.294),(.072,.049,.192),rubber,.007)
            box('Counter plate',(.43,-.069,1.311),(.067,.020,.152),sea,.007)
            for j in [-1,1]:cy('Rivet',(.43+.021*j,-.082,1.361),.008,.008,brass,'y',10)
            cy('Cable shield',(.43,-.032,1.859),.008,1.006,rubber,'z')
    elif kind=='glass':
        for sign in [-1,1]:
            for j in range(6):
                cy('Glass clamp',(sign*(w/2-.23),-.043,.55+.356*j),.042,.12,steel,'y',8)
        for x in [-.94,.94]:cy('Glass bar',(x,0,1.53),.021,2.36,nickel)
    # Construction geometry for optically clear fixed pane; wire in viewport, omitted from beauty passes to avoid false reflections
    pane=box('Clear guard · technical only',(0,-d/2-.038,1.50),(w-.24,.012,2.40),navy)
    pane.display_type='WIRE';pane.hide_render=True;pane['note']='virtual isolation envelope, specify on site'
def model(n,prp):
    w,d,h=[prp[i] for i in 'wdh'];k=prp['kind']
    if k in ('lift','roll','fixed'):bench(n,w,d,h,k)
    elif k in ('shaft','gate','blind','vent','glass','cage'):portal(n,w,d,h,k)
    elif k=='table':
        smallbase(w,d,h-.047,iron)
        box('Worktop',(0,0,h-.027),(w,d,.054),wood,.017)
        box('Apron',(0,-d/2+.06,h-.12),(w-.14,.052,.136),green,.015)
        for i in [-1,1]:box('Drawer pull',(i*w*.23,-d/2+.001,h-.114),(.131,.055,.025),brass,.01)
    elif k=='lamp':
        cy('Lamp base',(0,0,.019),.115,.038,iron)
        rod('Shaft',(0,0,.038),(.075,.015,.284),.016,nickel)
        rod('Stem',(.075,.015,.284),(-.055,0,.45),.012,iron)
        ball('Hinge',(.075,.015,.284),.031,brass)
        cy('Shade',(-.055,0,.461),.116,.124,sea,r2=.052)
        cy('Reflector',(-.055,0,.393),.108,.011,lumen)
    elif k=='enamel':
        loft('Dished basin',[(0,.142,.142),(.021,.155,.155),(h-.009,w/2,w/2),(h,w/2-.004,w/2-.004),(h-.007,w/2-.013,w/2-.013),(.023,.139,.139)],enamel,n=48)
        ring('Blue enamel lip',(0,0,h),w/2-.003,.009,navy,'z',56)
        for i in range(3):ball('Chip',(.013+i*.018,-w/2+.01,h-.004),(.013,.009,.009),rust)
    elif k=='fan':
        box('Fan surround',(0,0,h/2),(w,d*.34,h),iron,.038)
        cy('Shaft darkness',(0,-.039,h/2),w*.45,.023,black,'y',48)
        ring('Fan frame',(0,-.067,h/2),w*.44,.051,steel)
        f=empty('AIR impeller',(0,-.071,h/2));rt=parent;switch(cur,f)
        for i in range(7):
            a=2*pi*i/7
            box('Blade',(.323*cos(a),0,.323*sin(a)),(.544,.043,.148),sea,.019,(.24,-a,0))
        cy('Bearing',(0,0,0),.134,.097,brass,'y')
        fans.append(f);switch(cur,rt)
        for i in range(4):ring('Mesh guard',(0,-.125,h/2),.19+.115*i,.008,steel)
        for i in range(8):
            a=i*pi/4
            rod('Strut',(0,-.127,h/2),(.632*cos(a),-.127,h/2+.632*sin(a)),.008,steel)
    elif k in ('locker','cabinet'):
        box('Cabinet',(0,0,h/2),(w,d-.055,h),sea,.024)
        for i in [-1,1]:
            x=i*w*.245
            box('Panel',(x,-d/2+.008,h/2),(w*.468,.044,h-.073),green,.012)
            if k=='locker':
                vent(x,-d/2-.021,h-.29,w*.349,.28,6)
                vent(x,-d/2-.021,.257,w*.349,.21,5)
            else:gauge(x,-d/2-.012,h*.65,.107)
            box('Hasp',(x-i*w*.158,-d/2-.029,h*.48),(.029,.045,.16),nickel,.009)
            box('Tag',(x,-d*.5-.018,h*.68 if k=='locker' else h*.29),(.152,.014,.07),off)
            letters('A-12' if i<0 else 'B-12',(x,-d*.5-.028,h*.68 if k=='locker' else h*.29),.041,black)
        if n=='P04':
            # Pull-away cloth tab on the cabinet. Never fix the coat to the swing door.
            box('Red keeper',(.505,-.286,1.330),(.091,.014,.119),leather,.006)
            path('Soft loop',[(.468,-.293,1.352),(.473,-.306,1.319),(.503,-.308,1.292),(.534,-.306,1.319),(.542,-.293,1.352)],.007,red,False)
    elif k=='meter':
        box('Manifold',(0,0,h/2),(w,d*.845,h),iron,.024)
        gauge(0,-d*.434,h*.7,w*.247)
        pressurewheel(-w*.142,-d*.50-.025,.28*h,h*.108)
        for j in range(3):
            x=w*.30
            box('Legend',(x,-d*.436,h*.21+j*h*.11),(.11,.014,.055),off)
        letters('АТМ',(0,-d*.435-.05,h*.595),.056,black)
    elif k=='radio':
        box('Wood enclosure',(0,0,h*.5),(w,d,h),wood,.024)
        box('Receiver',(0,-d/2,h*.5),(w-.046,.022,h-.051),iron,.01)
        vent(-.131,-d/2-.015,.19,.25,.18,9)
        for i in range(2):dial(.067+.129*i,-d*.5-.024,.097,.045)
        box('Frequency scale',(.129,-d*.5-.016,.218),(.226,.025,.074),lumen)
        for i in range(19):box('MHz',(.03+i*.011,-d*.5-.032,.218),(.002,.002,.03 if i%3 else .058),dark)
        path('Handle',[(-.158,0,h),(-.143,0,h+.067),(.143,0,h+.067),(.158,0,h)],.013,rubber,False)
    elif k=='case':
        box('Trunk',(0,0,h/2),(w,d,h),navy,.033)
        for i in [-.21,.21]:
            box('Latch',(i,-d/2,h*.7),(.061,.034,.119),steel,.01)
            box('Band',(i,0,h+.005),(.057,d,.015),steel)
        box('Lid edge',(0,0,h*.73),(w+.014,d+.01,.014),brass)
        box('Handle',(0,-d/2-.025,h*.53),(.168,.047,.034),dark,.01)
    elif k=='console':
        box('Deck',(0,0,h/2),(w-.12,d-.14,h-.052),iron,.046)
        box('Desk ledge',(0,-.06,h-.035),(w,d-.12,.07),green,.017)
        controls(w-.18,d-.115,h)
        for i in [-1,1]:vent(w*.367*i,-d*.5-.004,.131,w*.135,.11,4)
    elif k=='crt':
        box('CRT case',(0,0,h*.5),(w,d,h),dark,.042)
        box('Inside lip',(-.055,-d*.5,h*.51),(w*.721,.041,h*.779),iron,.016)
        box('Picture tube',(-.055,-d*.5-.027,h*.51),(w*.65,.035,h*.71),screen,.017)
        for i in range(20):box('Scan',(-.055,-d*.5-.045,h*.193+h*.033*i),(w*.641,.001,.0017),sea)
        for i in range(2):dial(.292,-d/2-.015,.16+i*.12,.035,steel)
        vent(.29,-d/2-.018,h*.77,.089,.121,6)
        letters('12    ВИДЕО',(-.061,-d*.5-.046,h*.55),.049,black)
    elif k=='vhs':
        box('Tape',(0,0,h/2),(w,d,h),rubber,.004)
        for i in [-1,1]:cy('Reel',(i*.053,0,h),.019,.004,linen)
        box('Sticker',(0,0,h),(.049,.063,.003),off)
        letters('Л-2',(0,0,h+.002),.013,dark,(0,0,0))
    elif k=='mic':
        box('Talk button base',(0,0,.035),(.211,.173,.07),iron,.02)
        cy('PTT',(0,-.03,.076),.029,.022,signal)
        path('Gooseneck',[(0,.034,.063),(0,.043,h-.178),(.02,-.013,h-.087),(.02,-.096,h-.06)],.009,nickel)
        ball('Cardioid',(.02,-.129,h-.057),(.042,.078,.043),rubber)
    elif k=='reel':
        box('Reel chassis',(0,0,h/2),(w,d,h),sea,.043)
        for i in [-1,1]:
            x=w*.237*i;z=h*.769
            cy('Tape roll',(x,-d/2,z),w*.184,.081,rubber,'y',36)
            ring('Reel rim',(x,-d/2-.054,z),w*.195,.014,nickel)
            cy('Spool centre',(x,-d/2-.054,z),.067,.041,brass,'y')
            for j in range(3):
                a=j*pi*2/3
                rod('Spool arm',(x,-d/2-.05,z),(x+w*.188*cos(a),-d/2-.05,z+w*.188*sin(a)),.025,steel)
            gauge(x,-d/2-.01,.64,.142)
        path('Mag tape',[(-.486,-.28,1.34),(-.249,-.28,1.018),(.264,-.28,1.018),(.486,-.28,1.34)],.01,dark,False)
        vent(0,-d/2-.015,.248,w*.76,.31,8)
        box('Head',(0,-.28,1.01),(.323,.109,.124),dark,.021)
    elif k in ('cart','bed'):
        smallbase(w-.06,d-.04,.48,steel)
        for i in [-1,1]:
            for j in [-1,1]:
                p=((w/2-.082)*i,(d/2-.068)*j,.078)
                cy('Castor',p,.075,.052,rubber,'y');cy('Castor hub',p,.044,.061,nickel,'y')
        if k=='bed':
            box('Frame',(0,0,.483),(w-.056,d-.06,.083),sea,.017)
            box('Ticking',(0,0,.568),(w-.115,d-.081,.157),linen,.053)
            box('Pillow',(-.69,0,.70),(.51,.738,.153),enamel,.056,(0,.083,0))
            for i in [-1,1]:
                x=i*(w/2-.023)
                path('Bed rail',[(x,-.427,.31),(x,-.427,.976),(x,-.396,1.04),(x,.396,1.04),(x,.427,.976),(x,.427,.31)],.018,off,False)
                for j in range(6):cy('Bed spindle',(x,-.31+.124*j,.76),.012,.53,off)
            # The south side of the bed carries the mute call pad and the wristband pocket.
            for x in [-.879,.083]:
                cy('Guard post',(x,-.409,.686),.015,.416,sea)
                cy('Soft collar',(x,-.409,.864),.019,.04,leather)
            rod('Bedside rail',(-1.034,-.409,.876),(.096,-.409,.876),.018,sea)
            box('Call pad shell',(-.934,-.421,.91),(.126,.063,.089),iron,.011)
            cy('Silent call',(-.931,-.458,.918),.027,.014,red,'y')
            box('Wrist holder',(-.169,-.381,.885),(.269,.146,.022),leather,.007)
            box('Cloth seam',(-.169,-.451,.901),(.262,.009,.025),red,.003)
            box('Rear tab',(-.169,-.312,.925),(.272,.009,.102),linen,.003)
        else:
            for z in [.23,h-.019]:box('Tray',(0,0,z),(w,d,.038),nickel,.012)
            for i in [-1,1]:
                for j in [-1,1]:cy('Upright',((w/2-.048)*i,(d/2-.048)*j,.52),.018,.81,nickel)
    elif k=='iv':
        cy('Pole',(0,0,h/2),.019,h,nickel)
        cy('T',(0,0,h-.034),.014,.43,iron,'x')
        for i in range(4):
            a=i*pi/2;rod('Stand',(0,0,.13),(.23*cos(a),.23*sin(a),.041),.023,iron)
        box('Bag',(.16,0,h-.209),(.145,.051,.318),linen,.02)
        path('Line',[(.16,0,h-.352),(.18,.04,1.2),(.134,.07,.86),(.04,.02,1.1)],.005,rubber)
    elif k=='tube':
        box('Housing',(0,0,.137),(w,d,.079),iron,.012)
        for i in [-1,1]:cy('Frost tube',(0,i*.062,.078),.033,w-.118,ice,'x')
        for j in range(9):box('Cage',(-.77+j*.192,0,.035),(.009,d,.013),steel)
    elif k=='speaker':
        cy('Horn',(0,0,.175),.083,.232,sea,'y',28,.167)
        cy('Inside',(0,-.123,.175),.146,.015,black,'y')
        ring('Horn lip',(0,-.138,.175),.165,.014,steel)
        cy('Driver',(0,-.136,.175),.048,.086,iron,'y')
    elif k=='lever':
        box('Toggle',(0,0,h/2),(w,.112,h),iron,.018)
        box('Slot',(0,-.062,.285),(.07,.034,.39),black)
        rod('Shaft',(0,-.065,.17),(0,-.175,.383),.022,nickel)
        cy('Bakélite grip',(0,-.175,.383),.04,.19,red,'x')
    else:raise ValueError(k)
for n,p in props.items():
    pc[n]=col(n+' '+p['kind'],pr);switch(pc[n])
    rt=empty('ITEM-'+n,(p['x'],p['y'],p['z']),p['a']);rt['label']=p['label'];rt['room']=p['room']
    switch(pc[n],rt);model(n,p)
print('stage props',len(props),'objects',len(b.data.objects),round(time.time()-t0,2),flush=True)
# Additional narrative inserts, separate library objects. Resting positions for the survey.
clay=mat('Parchment','b1a485',noise=.68)
handprops={
'H1':('电台与肩咪','R1',(2.953,.52,.801),180),'H2':('黄铜通行钥匙','R1',(2.55,.334,.7972),180),
'H3':('红色棉衣','R1',(4.03,.67,.479),180),'H4':('一对病区腕带','R4',(11.841,8.740,.893),0),
'H5':('短电筒','R6',(2.850,9.29,1.244),0),'H6':('警帽替身','R5',(8.094,5.895,.590),180),
'H7':('软袖拖影','R1',(3.08,4.36,1.27),0),'H8':('送电弹柄','R4',(14.076,9.42,.889),0),
'H9':('警袖垂手替身','R5',(7.720,5.897,.634),0),'H10':('莉达托袖与隐架','R6',(2.04,6.496,1.13),0),
'H11':('换线窗背柄','R5',(7.720,5.885,1.225),0),'H12':('泵台空载复位杆','R6',(3.77,9.06,1.24),0),
'H13':('调度送电弹柄','R3',(12.27,.96,1.24),180),'H14':('旧衣袋病签','R1',(4.03,.68,.686),180)}
alternates=col('11 Stand-ins and cue-specific hand props')
alternates.hide_render=True
alternates['use']='H9–H14 · review with camera off. Onstage only at individual rehearsal cues.'
for n,(label,r,p,a) in handprops.items():
    pc[n]=col(n+' · handheld',pr if int(n[1:])<=8 else alternates);switch(pc[n]);rt=empty('ITEM-'+n,p,a);switch(pc[n],rt)
    rt['label']=label;rt['room']=r
    if n=='H1':
        box('Radio',(0,0,.091),(.085,.057,.184),rubber,.014)
        vent(0,-.032,.12,.068,.07,5);cy('Whip',(-.023,0,.26),.006,.174,dark);cy('Button',(.015,0,.191),.011,.025,red)
    if n=='H2':
        ring('Key bow',(0,0,.009),.029,.006,brass,'z');cy('Key shaft',(.078,0,.009),.006,.12,brass,'x')
        for j in range(3):box('Tooth',(.099+j*.015,-.009,.009),(.009,.024+.004*j,.006),brass)
    if n=='H3':
        box('Coat',(0,0,.069),(.32,.372,.136),red,.051)
        for j in [-1,1]:ball('Folded sleeve',(j*.091,0,.146),(.066,.174,.061),red,(0,0,j*.22))
    if n=='H4':
        for i in [-1,1]:
            ring('Wrist tag',(.056*i,0,.014),.041,.011,off,'z')
            box('ID plate',(.056*i,-.046,.024),(.046,.014,.022),navy)
    if n=='H5':
        cy('Torch barrel',(0,0,.05),.031,.196,rubber,'x')
        cy('Reflector',(.105,0,.05),.032,.054,nickel,'x',24,.054);cy('Lens',(.134,0,.05),.048,.006,ice,'x')
    if n=='H6':
        ball('Dress cap',(0,0,.062),(.136,.109,.059),navy)
        ball('Visor',(0,-.067,.031),(.115,.070,.014),dark)
        cy('Red band',(0,0,.045),.116,.032,red)
    if n=='H7':
        loft('Stunt sleeve',[(-.42,.085,.055),(-.26,.093,.07),(.02,.096,.082),(.30,.112,.089)],rust,wrinkle=.063)
        cy('Cuff',(0,0,-.38),.088,.047,leather)
    if n=='H8':
        box('Start box',(0,0,.081),(.153,.146,.16),sea,.009)
        cy('Spring plunger',(0,0,.166),.041,.065,red)
    if n=='H9':
        loft('Police cuff',[(.143,.067,.056),(.17,.072,.065),(.30,.083,.07),(.42,.109,.067),(.451,.103,.084)],navy,wrinkle=.11)
        cy('Buttoned turnup',(0,0,.191),.077,.052,navy)
        cy('Brass boss',(.023,-.08,.196),.011,.008,brass,'y')
        ball('Loose glove',(0,0,.108),(.062,.03,.083),rubber)
        for k in range(4):
            x=(k-1.5)*.026;z=.017+abs(k-1.4)*.011
            rod('Soft finger',(x,0,.074),(x*1.08,-.017,z),.014,rubber,.011)
            rod('Curved tip',(x*1.08,-.017,z),(x*1.07,-.037,z-.009),.011,rubber,.008)
        rod('Thumb',(.046,0,.133),(.079,-.037,.082),.021,rubber,.013)
        cy('View slot return',(0,.068,.446),.048,.038,iron,'y',24)
        cy('Hinge stub',(0,.091,.446),.022,.009,brass,'y',16)
    if n=='H10':
        # Concealed presentation cradle, never supports the performer.
        box('Recess backer',(0,-.130,-.116),(.185,.034,.251),dark,.012)
        rod('Cradle arm',(0,-.13,-.17),(.112,0,-.115),.018,iron)
        for a in [.016,.164]:
            path('Lined cradle',[(a,-.098,.03),(a,-.104,-.071),(a,0,-.115),(a,.105,-.072),(a,.104,.018)],.018,rubber)
        rod('Sleeve',(-.158,0,.024),(.283,0,.015),.093,clay,.063)
        cy('Old band',(.176,0,.017),.078,.047,red,'x')
        cy('Stitch',(.177,0,.017),.079,.01,linen,'x')
        wrist=empty('H10 · passive wrist',(.219,0,.017))
        beforePalm=set(pc[n].objects)
        ball('Light shell palm',(.366,.003,.014),(.125,.084,.037),clay)
        for k in range(4):
            y=(k-1.5)*.039;tip=(.665-.028*abs(k-1.39),y*1.44,-.035)
            rod('Finger',(.43,y,.014),(.53,y*1.2,-.008),.021,clay,.017)
            rod('Finger tip',(.53,y*1.2,-.008),tip,.016,clay,.005)
        rod('Soft thumb',(.357,-.061,.015),(.432,-.129,-.014),.028,clay,.016)
        for piece in set(pc[n].objects)-beforePalm:
            piece.parent=wrist;piece.location-=wrist.location
    if n in ('H11','H12','H13'):
        body=(.183,.104,.224) if n=='H11' else (.178,.166,.163)
        box('Non operational enclosure',(0,0,body[2]*.5),body,sea,.012)
        box('Faceplate',(0,-body[1]/2-.004,body[2]*.5),(.144,.012,body[2]*.75),iron,.006)
        for k in [-1,1]:
            for j in [-1,1]:cy('Screw',(k*.056,-body[1]/2-.013,body[2]*(.5+j*.27)),.006,.009,nickel,'y',8)
        if n=='H11':
            box('Blind slot',(0,-.064,.119),(.043,.013,.161),black,.005)
            rod('Soft handle',(0,-.066,.078),(0,-.114,.168),.018,nickel)
            cy('Flexible grip',(0,-.114,.168),.022,.136,mustard,'x')
        elif n=='H12':
            cy('Fulcrum',(0,0,.161),.035,.08,iron,'x')
            rod('Disconnected shift lever',(0,0,.168),(0,-.065,.323),.013,nickel)
            ball('Knob',(0,-.065,.323),(.037,.037,.037),red)
            letters('12',(0,-.093,.078),.049,off)
        else:
            cy('Spring boot',(0,0,.169),.047,.034,rubber)
            cy('Amber dummy',(.0,0,.203),.054,.043,mustard)
            letters('A',(0,-.096,.078),.046,off)
    if n=='H14':
        box('Paper tag',(0,0,.001),(.112,.071,.002),linen,.0005)
        box('Printed stripe',(.04,0,.00215),(.007,.069,.00025),rust)
        ring('Eyelet',(-.044,0,.003),.004,.001,brass,'z')
        path('Cotton cord',[(-.044,0,.005),(-.102,-.012,.002),(-.132,.035,.002),(-.108,.042,.002),(-.044,0,.005)],.0013,linen)
        letters('02',(-.004,.007,.0025),.023,navy,(0,0,0))
        letters('ЛИДА',(0,-.017,.0025),.009,navy,(0,0,0))
# Extra architectural linings. Their shallow faces are against the solid exterior walls.
assembly=BASE/'production/scripts/dressing.py'
exec(compile(assembly.read_text(),str(assembly),'exec'))
# rigs: rigid-segment bone parent with rest matrix inversion, no skinning needed
spec={
'P':('马拉特','officer',1.81,navy),'F':('阿妮娅','anya',1.68,red),'V':('维克托','viktor',1.754,wood),
'L0':('莉达录像形象','lida',1.54,linen),'L':('莉达异变','keeper',2.07,mat('Keratin','80604a',noise=.81,scale=9)),
'M1':('铝罐','canister',2.5,mat('Chemical suit','656b70',noise=.84,scale=5)),
'M2':('伏行体','stooper',1.623,mat('Coal hide','343133',noise=.72,scale=12))}
hair=mat('Hair','2d1e19',noise=.56,scale=8)
rigs={};rc={};rests={}
def cast(n,name,typ,Ht,m):
    cc=col(n+' '+typ,actors);rc[n]=cc;switch(cc)
    dat=b.data.armatures.new(typ+' bones');rig=obj('ARM-'+typ,dat)
    rig['role']=name;rig['id']=n;rig['reference_m']=Ht;rig.show_in_front=False;rigs[n]=rig;rig.data.display_type='STICK'
    odd=n in ('M1','L','M2');tin=n=='M1';large=n=='L';fold=n=='M2'
    sc=Ht/1.8 if not odd else 1.
    hipZ=1.16 if tin else 1.02 if large else .82 if fold else .91*sc
    shZ=1.878 if tin else 1.665 if large else 1.225 if fold else Ht-.335*sc
    shY=-.175 if large else -.285 if fold else 0
    wd=.223 if tin else .345 if large else .275 if fold else .202*sc
    head=(0,shY-(.147 if odd and not tin else .033), 2.204 if tin else 1.804 if large else 1.318 if fold else Ht-.153*sc)
    hip=(0,0,hipZ); neck=(0,shY,shZ+.055)
    parts=[('root',(0,0,.02),(0,0,.28),None),('pelvis',hip,(0,shY*.35,hipZ+.21),'root'),('spine',(0,shY*.35,hipZ+.21),neck,'pelvis'),('head',neck,head,'spine')]
    for sign,side in [(1,'.L'),(-1,'.R')]:
        shoulder=(sign*wd,shY,shZ)
        elbow=(sign*(wd+.062),shY+.032,shZ-(.505 if tin else .478 if large else .418 if fold else .315*sc))
        wrist=(sign*(wd+.082),shY-(.11 if tin else .29 if large else .22 if fold else .067),elbow[2]-(.46 if tin else .466 if large else .336 if fold else .253*sc))
        fingers=(wrist[0],wrist[1]-.033,wrist[2]-(.288 if odd else .155)*sc)
        th=(sign*.103,0,hipZ);knee=(sign*.119,-.057 if not fold else -.19,hipZ*.523)
        ankle=(sign*.130,.036,.102); toe=(sign*.130,-.18,.074)
        parts.extend([('upperarm'+side,shoulder,elbow,'spine'),('forearm'+side,elbow,wrist,'upperarm'+side),('palm'+side,wrist,fingers,'forearm'+side),
                      ('thigh'+side,th,knee,'pelvis'),('shin'+side,knee,ankle,'thigh'+side),('foot'+side,ankle,toe,'shin'+side)])
    b.context.view_layer.objects.active=rig;rig.select_set(True);b.ops.object.mode_set(mode='EDIT')
    for bn,a,z,pa in parts:
        eb=dat.edit_bones.new(bn);eb.head=a;eb.tail=z
        if pa:eb.parent=dat.edit_bones[pa]
    b.ops.object.mode_set(mode='OBJECT');rig.select_set(False)
    rests[n]={bone.name:bone.matrix_local.to_quaternion() for bone in dat.bones}
    def joint(bn):
        switch(cc)
        link=empty(n+'-'+bn)
        bone=dat.bones[bn];link.parent=rig;link.parent_type='BONE';link.parent_bone=bn
        link.matrix_parent_inverse=(bone.matrix_local @ Matrix.Translation((0,bone.length,0))).inverted()
        switch(cc,link)
    joint('pelvis')
    ball('Hip',(0,0,hipZ-.016),(.179*sc,.125,.129),m if odd else navy)
    joint('spine')
    waist=.142*sc if not large else .159
    prof=[(hipZ-.069,waist*1.20,.136),(hipZ+.055,waist*1.16,.126),(hipZ+.10,waist,.121),(hipZ+.22,waist*1.08,.140,0,shY*.4),
          (shZ-.159,wd*.90,.152,0,shY*.82),(shZ-.078,wd*1.087,.176 if odd else .146,0,shY),(shZ+.025,wd*1.034,.135,0,shY),(shZ+.094,wd*.51,.112,0,shY)]
    if fold:prof=sorted(prof)
    loft('Torso • '+typ,prof,m,n=24,wrinkle=.072 if odd else .021)
    if not odd:
        cy('High collar',(0,shY,shZ+.071),.118*sc,.131*sc,m)
        box('Coat seam',(0,-.143,shZ-.204),(.014,.014,.493*sc),dark)
        for j in [-1,1]:
            box('Pouch',(j*.113*sc,-.134,shZ-.109),(.106*sc,.046,.125),m,.014)
            box('Flap',(j*.113*sc,-.162,shZ-.076),(.108*sc,.014,.038),m,.006)
        for i in range(4):cy('Stud',(0,-.156,shZ-.051-i*.089),.009,.013,brass,'y',10)
        ball('Belt',(0,.002,hipZ+.069),(.19,.145,.037),dark)
        box('Buckle',(0,-.147,hipZ+.069),(.082,.011,.043),steel)
        if n=='P':
            for j in [-1,1]:box('Patrol piping',(j*.11,-.142,shZ-.013),(.117,.014,.026),off)
            box('Radio',(-.14,-.159,shZ-.11),(.066,.04,.138),dark,.009)
            cy('Aerial',(-.14,-.16,shZ+.012),.005,.128,rubber)
        if n=='F':
            ring('Scarf',(0,-.01,shZ+.083),.112,.034,mustard,'z')
            box('Scarf end',(.079,-.172,shZ-.047),(.073,.026,.204),mustard,.007,(0,-.17,0))
        if n=='V':
            for j in [-1,1]:rod('Lapel',(j*.072,-.118,shZ+.071),(j*.028,-.139,shZ-.245),.037,linen,.012)
    if large or fold:
        for sign in [-1,1]:
            for i in range(5):
                z=shZ-.061*i
                path('Costal ridge',[(sign*.036,shY-.15+i*.008,z-.034),(sign*(wd-.011*i),shY-.048,z+.011),(sign*.126,shY+.128,z+.073)],.022 if large else .015,clay)
        for j in range(7):
            x=(j-3)*.085
            z=shZ+.064+.032*sin(j*4)
            ball('Cowl scar',(x,shY+.049,z),(.104,.144,.112),m)
            rod('Spine',(x,shY+.067,z),(x*1.18,shY+.198,z+.20-.03*abs(j-3)),.064,clay,.008)
    if tin:
        for j in [-1,1]:
            rod('Suspender',(j*.103,-.136,hipZ+.096),(j*.142,-.167,shZ+.028),.021,dark)
            path('Seal hose',[(j*.129,-.102,shZ+.092),(j*.175,-.182,shZ-.02),(j*.157,-.189,shZ-.283),(j*.128,-.123,hipZ+.226)],.024,rubber)
        cy('Seal',(0,-.04,1.975),.146,.063,iron)
        box('Medical patch',(.013,-.177,1.706),(.166,.014,.085),linen)
        letters('12-08',(.013,-.188,1.706),.044,dark)
        for j in range(15):
            x=random.uniform(-.117,.117);z=random.uniform(1.48,1.62)
            ball('Seep mark',(x,-.139,z),(.012,.018,random.uniform(.033,.096)),rust)
    joint('head')
    if tin:
        cy('Aluminium can / 500mm',(0,-.04,2.25),.133,.50,nickel,'z',56)
        for z in [2.01,2.04,2.473,2.489]:ring('Hem',(0,-.04,z),.133,.008,steel,'z',48)
        for j in range(8):cy('Gasket bolt',(.137*cos(j*pi/4),-.04+.137*sin(j*pi/4),2.008),.009,.022,brass,n=7)
    elif large or fold:
        x,y,z=head
        ball('Brow',(0,y,z),(.146,.153,.169),m)
        ball('Jaw',(0,y-.078,z-.075),(.116,.104,.138),m)
        for j in [-1,1]:
            ball('Hollow',(.063*j,y-.139,z+.017),(.064,.021,.029),black,(0,.32*j,0))
            for k in range(3):rod('Jaw guard',(j*(.044+k*.021),y-.158,z-.03),(j*.041,y-.177,z-.149-k*.015),.012,clay,.004)
        if large:
            for sign in [-1,1]:
                for ii in range(4):
                    px=sign*(.09+.045*ii)
                    path('Carapace seam',[(px,-.11,1.69),(px*1.3,.079,1.55),(px*.9,.118,1.27),(px*.71,.135,1.08)],.011,clay)
            path('Thread',[(.11,y-.084,z),(.146,y,z-.15),(.17,y+.117,z-.19)],.015,red)
    else:
        x,y,z=head
        cy('Neck',(0,y+.01,z-.128*sc),.062*sc,.14*sc,flesh)
        loft('Face',[(a*sc,xr*sc,yr*sc,0,dy*sc) for a,xr,yr,dy in [(-.119,.039,.047,-.038),(-.078,.076,.083,-.021),(-.021,.092,.095,0),(.036,.093,.103,.006),(.089,.072,.079,.009),(.118,.043,.05,.012)]],flesh,head,20)
        hm=linen if n=='V' else hair
        ball('Hair',(0,y+.023,z+.064*sc),(.101*sc,.106*sc,.073*sc),hm)
        if n in ('F','L0'):
            ball('Bob',(0,y+.092,z-.035),(.103*sc,.076,.145),hm)
            if n=='F':ball('Bun',(.018,y+.162,z-.046),(.077,.084,.084),hm)
        for j in [-1,1]:
            ball('Ear',(j*.09*sc,y+.002,z-.023),(.018,.019,.034),flesh)
            ball('Eye',(j*.041*sc,y-.089*sc,z+.004),(.014,.007,.006),dark)
            if n=='V':
                ring('Spectacles',(j*.043,y-.098,z+.005),.036,.004,dark)
                rod('Temple',(j*.083,y-.098,z+.005),(j*.094,y+.016,z-.003),.004,dark)
        ball('Nose',(0,y-.094*sc,z-.026),(.017,.021,.029),flesh)
        if n=='V':ball('Beard',(0,y-.071,z-.092),(.072,.038,.059),linen)
        if n=='P':
            cy('Band',(0,y,z+.071),.116,.07,navy);cy('Red band',(0,y,z+.069),.117,.024,red)
            ball('Patrol cap',(0,y,z+.115),(.148,.157,.049),navy);ball('Visor',(0,y-.087,z+.048),(.116,.092,.012),rubber)
            cy('Cockade',(0,y-.121,z+.08),.023,.012,brass,'y')
    for bn,a,z,pa in parts[4:]:
        joint(bn)
        leg=bn.startswith(('thigh','shin'))
        sign=1 if bn.endswith('.L') else -1
        if bn.startswith('foot'):
            ball('Boot',(a[0],-.037,.078),(.082*sc,.159*sc,.077),rubber)
            box('Outsole',(a[0],-.041,.021),(.157*sc,.296*sc,.04),dark,.016)
        elif bn.startswith('palm'):
            clr=dark if tin or fold or n=='P' else m if large else flesh
            ball('Palm',(a[0],a[1],a[2]-.057),(.056 if odd else .043,.036,.079),clr)
            for j in range(4):
                sp=(j-1.5)*(.029 if odd else .019)
                end=(z[0]+sp*1.39,z[1]-.044 if odd else z[1],z[2]+abs(sp)*.96-(.089 if large else 0))
                mid=(a[0]+sp*1.22,a[1]+.012,(end[2]+a[2]-.086)*.5)
                rod('Digit',(a[0]+sp,a[1],a[2]-.085),mid,.014 if odd else .010,clr,.012 if odd else .009,9)
                rod('Finger tip',mid,end,.012 if odd else .009,clr,.004,9)
            rod('Thumb',(a[0],a[1]-.019,a[2]-.036),(a[0]-.04*sign,a[1]-.071,a[2]-.11),.016,clr,.01)
        else:
            upper=bn.startswith(('upper','thigh'))
            radius=(.103 if leg else .078) * (1.21 if large else .86 if tin else sc) * (1.0 if upper else .84)
            material=m if not leg or odd else (navy if n!='V' else dark)
            ball('Joint',a,radius*.987,material)
            vec=Vector(z)-Vector(a);length=vec.length
            loft('Segment',[(length*t,radius*f,radius*f) for t,f in [(-.035,.94),(.28,1),(.58,.88),(.80,.79),(.86,.86),(.93,.70),(1.037,.76)]],material,a,14,vec.to_track_quat('Z','Y').to_euler(),.07 if odd else .028)
            if large and bn=='forearm.R':
                rod('Patient ID',Vector(z)-vec*.26,Vector(z)-vec*.14,radius*.947,red)
                rod('Tag',Vector(z)-vec*.236,Vector(z)-vec*.201,radius*.96,off)
            if not upper:rod('Cuff',Vector(z)-vec*.099,Vector(z)-vec*.015,radius*.801,rubber if tin else material)
    return rig
for n,info in spec.items():cast(n,*info)
b.context.view_layer.update()
print('rigged',len(rigs),len(b.data.objects),round(time.time()-t0,2),flush=True)
# Self-contained libraries. All geometry is local and editable, the assembly does not rely on external linked paths.
def bounds(col):
    coords=[o.matrix_world@Vector(co) for o in col.all_objects if o.type in {'MESH','FONT','CURVE'} for co in o.bound_box]
    mi=Vector(tuple(min(c[i] for c in coords) for i in range(3)))
    ma=Vector(tuple(max(c[i] for c in coords) for i in range(3)))
    return mi,ma
bake_type()
inv={}
def write_asset(c,folder,n,label,anchor):
    loc=anchor.location.copy();rot=anchor.rotation_euler.copy()
    anchor.location=(0,0,0);anchor.rotation_euler=(0,0,0)
    b.context.view_layer.update();mi,ma=bounds(c);center=(mi+ma)/2
    inv[n]={'name':label,'objects':len(c.all_objects),'size_m':uv(ma-mi),'origin_m':uv(loc),'room':anchor.get('room','CAST'),'file':folder.name+'/'+n+'_'+label+'.blend'}
    scene=b.data.scenes.new(n+' '+label);scene.collection.children.link(c);scene.world=s.world
    scene.render.resolution_x=1000;scene.render.resolution_y=1000
    dist=(ma-mi).length
    ca=b.data.cameras.new('Asset viewer');ca.type='ORTHO';ca.ortho_scale=dist*1.12
    cam=b.data.objects.new('CAM-Turn',ca);scene.collection.objects.link(cam)
    cam.location=center+Vector((.6,-1,.57))*max(dist,1)
    cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler();scene.camera=cam
    lampobjects=[]
    for pos,e in [((.52,-.76,1),18),((-.74,.51,.65),28)]:
        li=b.data.lights.new('Asset softbox','AREA');li.energy=dist**2*e;li.shape='DISK';li.size=.72*dist
        ob=b.data.objects.new('LGT-Softbox',li);scene.collection.objects.link(ob);ob.location=center+Vector(pos)*dist
        ob.rotation_euler=(center-ob.location).to_track_quat('-Z','Y').to_euler();lampobjects.append(ob)
    scene.view_layers[0].update()
    if not os.environ.get('FAST') or n in os.getenv('REWRITE','').split(','):
        b.data.libraries.write(str(D/inv[n]['file']),{scene},compress=True,fake_user=True)
    b.data.scenes.remove(scene)
    b.data.objects.remove(cam,do_unlink=True)
    for o in lampobjects:b.data.objects.remove(o,do_unlink=True)
    anchor.location=loc;anchor.rotation_euler=rot
for n,c in pc.items():write_asset(c,lib,n,b.data.objects['ITEM-'+n]['label'],b.data.objects['ITEM-'+n])
for n,c in rc.items():write_asset(c,dl,n,spec[n][0],rigs[n])
(D/'inventory.json').write_text(json.dumps(inv,ensure_ascii=False,indent=2))
print('library ready',round(time.time()-t0,2),flush=True)
switch(live)
# A blackout drop fits behind the active inspection window. Scenic mullions and layers are isolated inside the bay.
blinds={}
for k in ('R1','R2','R3','R4','R5','R6'):
    i=int(k[-1]);x=windows['V'+k[-1]][0];y=5.57 if i<4 else 4.43
    root=empty('K backcloth '+k,(x,y,0));blinds[k]=root;switch(live,root)
    sign=-1 if i<4 else 1
    box('Distant baffle',(0,0,1.54),(3.94,.046,3.08),navy)
    for dx in [-1.58,-1.46,1.46,1.58]:
        cy('Drain',(dx,.04*sign,1.35),.071,2.7,steel)
    for j in range(3):
        box('Baffle fin',(0,.042*sign,.7+j*.8),(3.83,.028,.083),iron)
    # Each room has a different scenic reverse. These baffles are optical scenery, never a real wall in K.
    depth=.09*sign
    if i in (2,5):
        for j in range(11):
            xx=(j-5)*.279
            cy('Well cable',(xx,depth,1.44),.045 if j%4==0 else .016,2.86,iron if j%4 else steel)
    if i in (1,6):
        for q in range(14):
            zz=.25+q*.192
            box('Laminates',(0,depth,zz),(3.26,.043,.119),iron if i==1 else green,.01,(.31*sign,0,0))
        for xx in [-1.28,-.97,.98,1.29]:
            cy('Conduit',(xx,.14*sign,1.46),.041,2.82,brass if xx<0 else rust)
        if i==6:
            for xx in [-.59,.59]:
                cy('Retaining strut',(xx,.15*sign,1.49),.055,2.81,steel)
    if i==3:
        for xx in [-.92,-.55,.55,.92]:
            box('Service rib',(xx,depth,1.42),(.081,.065,2.78),iron,.01)
        for xx in [-.94,.94]:
            letters('08',(xx,.135*sign,1.99),.45,green)
    if i==4:
        for j in range(15):
            for rr in range(6):
                box('Isolation tile',((j-7)*.218,depth,.16+.218*rr),(.209,.038,.209),tile,.008)
        for xx in [-.74,.74]:
            box('Ward curtain',(xx,depth,2.017),(.72,.035,1.18),sea)
            for j in range(6):cy('Accordion fold',(xx+(j-2.5)*.111,depth*1.2,2.014),.06,1.2,green)
    for xx in [-1.13,1.18]:
        path('Wiring loom',[(xx,depth,2.87),(xx*.95,depth*1.31,2.26),(.5*xx,depth*1.23,2.45),(.21*xx,depth,3.)],.021,rubber)
    for z in [.77,1.41,2.52]:
        for xx in [-1.36,1.36]:
            cy('Pipe union',(xx,depth,z),.083,.047,steel)
    switch(live)
# Moving photographic set for G2 / G5. World-space marker strips behind isolated viewing slot, reset just outside masks.
for sn,origin,sy,start in [(1,8.15,5.27,241),(-1,8.15,4.73,961)]:
    switch(live);root=empty('Moving shaft '+str(sn),(origin,sy,0));switch(live,root)
    for j in range(7):
        rt=empty('Strip '+str(j),(0,0,0));switch(live,rt)
        box('Steel strip',(0,0,0),(3.22,.081,.712),iron,.027)
        for xx in (-.925,.975):
            for z in [-.233,.23]:
                cy('Service lamp',(xx,0,z),.053,.146,ice if j%2 else amber,'y')
        for l in [-1,1]:box('Cross brace',(l*.57,-.069*sn,0),(.81,.037,.072),rust,.008,(0,l*.54,0))
        for xx in [-1.41,1.41]:
            box('Beam band',(xx,-.026*sn,0),(.15,.12,.747),mustard)
        if sn==1:
            letters(('ЮГ' if j%3==1 else 'II'),(0,-.052,0),.27,off)
        else:
            box('Return plate',(0,.051,0),(2.15,.025,.59),sea)
            for sign in [-1,1]:
                box('Lift arrow',(sign*.229,.075,0),(.548,.026,.097),off,rot=(0,sign*.51,0))
                box('Ladder',(sign*.825,.081,0),(.083,.034,.744),steel)
            for z in [-.257,.259]:box('Panel clamp',(0,.076,z),(2.11,.026,.04),iron)
        # Wrap at top/bottom behind sightline. Paired keyframes prevent interpolation through the slot.
        end=0
        for f in range(240):
            z=-1.19+((.75*j+sn*12.57*(.10*(f/239)+.90*((f/239)**2*(3-2*f/239))))%5.25)
            at(rt,start+f,(0,0,z))
        switch(live,root)
    for f,sz in [(1,.0001),(start-1,.0001),(start,1),(start+239,1),(start+240,.0001)]:
        key(root,'scale',f,(sz,)*3)
switch(live)
for idx,(xx,yy) in enumerate([(1.16,4.16),(1.16,5.84),(5.64,4.16),(5.64,5.84),(14.06,4.16),(14.06,5.84)]):
    # Black mask and an unlatched handle on the service return; open on scenes with actual transit
    ret=box('Acoustic return',(xx,yy,1.411),(1.03 if idx<2 else 1.09,.04,2.82),dark,.014)
    for f,size in [(1,1),(1920,1),(1921,.00001),(2160,.00001),(2161,1)]:
        key(ret,'scale',f,(size,)*3)
# Rigid mechanisms; time t in frames on a 24 fps timeline
def smooth(x):
    t=min(1,max(0,x));return t*t*(3-2*t)
def curve(t,pts):
    if t<=pts[0][0]:return pts[0][1]
    for (i,vi),(j,vj) in zip(pts,pts[1:]):
        if t<=j:return vi+(vj-vi)*smooth((t-i)/(j-i))
    return pts[-1][1]
def roll(t):return radians(curve(t,[(0,0),(1.2,0),(2.6,1.55),(4.55,-1.6),(6.5,1.25),(8.5,0)]))
def lift(t):return curve(t,[(0,0),(1.25,0),(4.55,.054),(5.28,.054),(6.50,.008),(7.65,.022),(9,0)])
for k,o in moving.items():
    pt=o.location.copy()
    if 'Ram' in k:
        for f in range(241,481,2):
            a=roll((f-241)/24);x=pt.x
            at(o,f,(x*math.cos(a),pt.y,pt.z-x*math.sin(a)))
        continue
    if 'Guide' in k or 'Lift' in k:
        for f in range(961,1201,2):at(o,f,(pt.x,pt.y,pt.z+lift((f-961)/24)))
        continue
    if k[:2]=='T1' and not k.endswith('F'):
        for f in range(241,481,2):turn(o,f,(0,roll((f-241)/24),0))
    if k[:2]=='T2' and not k.endswith('F'):
        for f in range(961,1201,2):at(o,f,(0,0,.237+lift((f-961)/24)))
    if k.startswith('blind'):
        for f,x in [(1,1.38),(480,1.38),*((481+t,fins.angle(t)) for t in range(240)),(721,1.46)]:
            turn(o,f,(x,0,0))
    if 'tape' in k:
        start=241 if k.startswith('G2') else 961
        sign=1 if start==241 else -1
        for off in range(0,241):
            z=.34+((pt.z-.34+sign*2.32*(smooth(off/240)*2))%2.32)
            at(o,off+start,(pt.x,pt.y,z))
    if k.startswith('gate'):
        j=int(k[-1]);sign=1 if pt.x>0 else -1
        at(o,1681,pt);at(o,1823,pt)
        at(o,1908,(sign*(.203+(2-j)*.370),pt.y,0))
        at(o,1920,(sign*(.203+(2-j)*.370),pt.y,0));at(o,1921,pt)
for o in fans:
    for t,a in [(1,0),(241,8*pi),(1921,9*pi),(2900,25*pi)]:turn(o,t,(0,a,0))
for e in rc['L'].objects:
    if e.type=='EMPTY' and e.name.startswith('L-') and 'arm.L' not in e.name and 'palm.L' not in e.name:
        for fr,sz in [(1,.00001),(240,.00001),(241,1)]:
            key(e,'scale',fr,(sz,sz,sz))
sleeve=b.data.objects['ITEM-H7']
for f,p in [(1,(3,4.39,-2)),(111,(3,4.39,-2)),(112,(3.33,4.39,1.15)),(117,(3.40,4.39,1.21)),(135,(3.93,4.39,1.90)),(144,(4.16,4.39,2.20)),(145,(3,4.39,-2)),(1920,(3,4.67,-2)),(1921,(3.08,4.36,1.27))]:at(sleeve,f,p)
for f,ang in [(1,0),(111,0),(115,-.17),(128,.34),(144,.69),(145,0)]:turn(sleeve,f,(0,ang,0))
hat=b.data.objects['ITEM-H6']
# Restrained lightweight double drops between the two faces of V5. Seat and cast are separate.
for f,p in [(1,(8.094,5.895,-4)),(1576,(8.094,5.895,-4)),(1592,handprops['H6'][2]),(1680,handprops['H6'][2]),(1681,(8.094,5.895,-4)),(1920,(8.094,5.895,-4)),(1921,handprops['H6'][2]),(2736,handprops['H6'][2])]:at(hat,f,p)
for j in range(12):
    t=j/24
    at(hat,1577+j,(8.094,5.895,.590+.5*9.81*((11/24)**2-t*t)))
for j,h in [(1,.018),(2,.024),(3,.014),(4,0)]:at(hat,1588+j,(8.094,5.895,.59+h))
for item in list(pc['H6'].all_objects):
    if item.type=='EMPTY':continue
    for fr,hide in [(1,True),(1576,True),(1577,False),(1680,False),(1681,True),(1920,True),(1921,False)]:
        key(item,'hide_render',fr,hide);key(item,'hide_viewport',fr,hide)
# Dial-safe character action helpers; local rotations specified in stage rest axes
def pose(n,bn,f,x=0,y=0,z=0):
    pb=rigs[n].pose.bones[bn];q=rests[n][bn];pb.rotation_mode='QUATERNION'
    key(pb,'rotation_quaternion',f,q.inverted() @ Euler((radians(x),radians(y),radians(z))).to_quaternion() @ q)
def action(n,shot,bn,pts):
    for pt in pts:pose(n,bn,(shot-1)*240+1+pt[0],*pt[1:])
def stage(n,f,x,y,yaw,z=0):
    ob=rigs[n];at(ob,f,(x,y,z));turn(ob,f,(0,0,radians(yaw)))
# actor positions keyed by shot; y- is forward
places=[
{'V':(2.91,4.79,-8),'P':(1.50,2.87,148),'L':(4.9,5.26,-60)},
{'P':(5.77,3.17,28),'F':(9.16,3.27,-28)},
{'P':(10.97,2.94,133),'M1':(12.43,4.89,-12)},
{'F':(12.406,6.974,-42),'L':(11.74,5.08,166),'V':(10.81,7.24,48)},
{'F':(9.56,6.66,-162),'P':(6.10,6.63,165),'V':(5.27,7.32,130)},
{'F':(9.52,6.93,-74),'L':(7.40,5.06,108),'M1':(8.83,5.07,-104)},
{'F':(6.73,6.88,21),'P':(8.12,5.08,181),'M2':(9.75,4.96,-122)},
{'F':(4.21,6.989,-51),'L':(2.95,5.05,174),'V':(1.10,7.25,76)}]
for i,ps in enumerate(places):
    f=1+i*240
    for n,rig in rigs.items():
        p=ps.get(n,(0,0,0,-15))
        stage(n,f,*p);stage(n,f+239,*p)
        for bn in rests[n]:
            pose(n,bn,f);pose(n,bn,f+239)
        if n in ps:
            for k in (16,78,127,176,225):
                phase=(k+i*7)%37/37
                pose(n,'spine',f+k,-2-2.1*sin(phase*pi*2),sin(phase*pi*2)*1.34,0)
                pose(n,'head',f+k,-4.1+sin(phase*pi*2)*4,0,8*sin(phase*pi*2))
            # elbow flexion at rest
            pose(n,'forearm.L',f+74,-12);pose(n,'forearm.R',f+83,-15)
def route(n,shot,steps):
    for a in steps:stage(n,(shot-1)*240+a[0]+1,*a[1:])
def lost(n,shot,t):
    route(n,shot,[(t,0,0,0,-15),(239,0,0,0,-15)])
# Frame 1-240 is an arm-only stage double. Keep its torso behind the return.
route('V',1,[(12,2.91,4.79,-8),(74,3.02,4.77,14),(106,3.01,4.73,21),(118,3.20,4.84,44,-.12),(138,4.07,4.99,47,-.28),(147,4.44,5,47,-.33)])
lost('V',1,148)
action('V',1,'head',[(60,4,0,11),(84,28,0,50),(105,22,0,49),(120,-16,0,20)])
action('V',1,'upperarm.R',[(45,-42),(99,-58),(117,-120,35),(140,-118,62)])
action('P',1,'upperarm.R',[(30,-23),(100,-46),(140,-85,24),(209,-34)])
action('L',1,'upperarm.L',[(43,0),(70,-28,-28),(99,-63,-65),(127,-35,-55),(153,0)])
action('L',1,'forearm.L',[(65,-8),(96,-65,-19),(130,-28)])
route('L',1,[(55,4.74,5.27,-60),(101,4.23,5.21,-73),(112,4.23,5.23,-73),(152,4.89,5.26,-53),(239,4.96,5.25,-53)])
action('P',2,'upperarm.R',[(29,-26),(102,-96,22),(166,-89,17),(202,-32)])
action('F',2,'upperarm.L',[(36,-6),(76,-73,-37),(161,-55,-12),(206,-21)])
action('P',2,'upperarm.L',[(35,-22),(71,-117,8),(138,-109),(211,-25)])
action('F',2,'forearm.R',[(14,-22),(74,-78),(188,-58)])
route('M1',3,[(12,12.52,4.924,-29),(110,12.19,4.892,-4),(147,12.05,4.82,-2),(195,11.81,4.79,-61),(239,11.12,4.84,-87)])
action('M1',3,'upperarm.R',[(55,-3),(160,-18,14),(218,-28,11)])
action('M1',3,'spine',[(32,-1,2,8),(80,-4,5,15),(117,-5,2,22),(142,4,0,-12),(166,3,-3,-27),(199,1,0,-18)])
action('P',3,'upperarm.L',[(10,-24),(82,-74,-22),(191,-32)])
action('F',4,'upperarm.L',[(12,-42),(48,-81,-8),(138,-72),(204,-33)])
action('F',4,'forearm.L',[(25,-36),(54,-64),(79,-48),(116,-59),(192,-21)])
action('L',4,'upperarm.L',[(38,0),(97,-42,-19),(148,-63,-12),(190,-31),(226,-3)])
action('L',4,'forearm.L',[(38,0),(117,-64),(155,-85),(182,-54),(231,-3)])
route('L',4,[(0,10.51,4.91,126),(88,11.77,4.99,169),(180,12.03,5.02,157),(239,11.72,4.97,137)])
action('P',5,'upperarm.L',[(51,-44),(130,-82),(197,-32)])
action('F',5,'upperarm.L',[(45,-40,-12),(134,-87,-31),(164,-66,-11),(221,-18)])
action('F',5,'upperarm.R',[(37,-53),(125,-80,22),(200,-51)])
route('M1',6,[(30,9.30,4.87,-89),(109,8.68,4.93,-110),(137,8.63,4.91,-128),(198,9.53,4.98,-113),(239,9.98,4.96,-94)])
route('L',6,[(22,6.87,5.0,116),(95,7.44,5.06,124),(131,7.73,5.04,134),(216,7.82,5.06,134)])
action('L',6,'upperarm.L',[(0,-5),(51,-51),(110,-84,-31),(132,-93,-44),(177,-80,-18),(221,-8)])
action('L',6,'forearm.L',[(6,-16),(92,-29),(140,-5),(182,-19)])
action('M1',6,'upperarm.R',[(61,-26),(122,-55,8),(166,-18),(225,-7)])
action('P',7,'upperarm.L',[(22,-18),(72,-86),(114,-68),(152,-128)])
action('P',7,'forearm.R',[(27,-34),(103,-82),(166,-14)])
route('P',7,[(65,8.04,5.19,183),(108,8.11,5.05,142),(133,8.01,5,108),(149,7.35,5.01,86,-.27),(161,6.74,5.01,75,-.5)])
lost('P',7,162)
route('M2',7,[(30,9.85,4.94,-102),(92,9.16,4.87,-99),(144,8.40,4.91,-122),(173,8.46,4.89,-156),(239,9.88,4.96,-163)])
action('M2',7,'upperarm.R',[(55,-23),(121,-61),(151,-94),(181,-26)])
action('F',7,'upperarm.L',[(94,-38),(152,-76,-35),(201,-54)])
action('L',8,'upperarm.R',[(9,-27),(57,-65),(86,-58),(104,-71),(155,-19)])
action('L',8,'forearm.R',[(20,-21),(63,-63),(94,-81),(122,-32)])
route('L',8,[(75,2.95,5.05,174),(102,2.91,4.98,197),(131,2.02,5.0,244)])
lost('L',8,132)
action('F',8,'upperarm.R',[(23,-46),(85,-72,30),(148,-41),(213,-22)])
action('V',8,'upperarm.L',[(116,-32),(141,-81),(177,-44)])
# micro step flexion on moving silhouettes
for n,shot,a0,a1 in [('M1',3,130,232),('L',4,20,89),('M1',6,149,226),('L',6,24,96),('M2',7,60,130),('L',8,98,177)]:
    for j in range(7):
        i=a0+int((a1-a0)*j/6);ss=sin(j*pi*.66)
        for d,mul in [('.L',1),('.R',-1)]:
            pose(n,'thigh'+d,(shot-1)*240+i+1,ss*mul*14)
            pose(n,'shin'+d,(shot-1)*240+i+1,abs(ss)*12)
# The isolated extension is driven in stage coordinates. The palm finishes its cue at the glass.
def arm_path(shot,side,knots,pole,who='L'):
    rig=rigs[who];names=('upperarm.'+side,'forearm.'+side,'palm.'+side)
    # Use only the controlled bones. Clear the old FK poses in the overlapping window.
    for layer in rig.animation_data.action.layers:
        for strip in layer.strips:
            for cb in strip.channelbags:
                for fc in cb.fcurves:
                    if any('["'+bn+'"]' in fc.data_path for bn in names):
                        for kf in list(fc.keyframe_points)[::-1]:
                            if 1+(shot-1)*240<kf.co.x<shot*240:fc.keyframe_points.remove(kf,fast=True)
                        fc.update()
    pbs=[rig.pose.bones[k] for k in names];l1,l2=[rig.data.bones[k].length for k in names[:2]]
    last={}
    for off in list(range(0,240,4))+[239]:
        f=(shot-1)*240+1+off;s.frame_set(f);inv=rig.matrix_world.inverted()
        xyz=[curve(off,[(pt[0],pt[k]) for pt in knots]) for k in range(1,7)]
        base=pbs[0].head.copy()
        goal=inv@Vector(xyz[:3])-base;d=min(l1+l2-.012,max(abs(l1-l2)+.01,goal.length));v=goal.normalized()
        dot=(l1*l1-l2*l2+d*d)/(2*d);bnd=inv.to_3x3()@Vector(pole)
        bend=(bnd-v*v.dot(bnd)).normalized();el=base+v*dot+bend*sqrt(max(l1*l1-dot*dot,.00001))
        hand=base+v*d;direction=inv.to_3x3()@Vector(xyz[3:])
        for pb,targ in zip(pbs,(el-base,hand-el,direction)):
            rest=rig.data.bones[pb.name].matrix_local.to_quaternion()
            basis=pb.parent.matrix.to_quaternion()@rig.data.bones[pb.parent.name].matrix_local.to_quaternion().inverted()@rest
            rot=(basis@Vector((0,1,0))).rotation_difference(targ.normalized())@basis
            q=basis.inverted()@rot
            if pb.name in last and q.dot(last[pb.name])<0:q.negate()
            last[pb.name]=q
            key(pb,'rotation_quaternion',f,q);b.context.view_layer.update()
arm_path(1,'L',[(0,4.82,4.66,.81,.1,0,-1),(48,4.70,4.66,1.05,-.18,0,-1),(74,4.17,4.63,1.63,-1,-.18,-.38),(95,3.67,4.50,1.77,-1,0,-.53),(111,3.42,4.49,1.47,-1,.02,-.17),(125,3.77,4.47,1.64,-.82,.1,-.43),(142,4.35,4.54,2.14,-.75,0,-.59),(161,4.85,4.70,1.08,.07,0,-1),(239,4.85,4.70,1.08,.07,0,-1)],(.09,-.05,1))
arm_path(4,'L',[(0,10.33,5.27,.68,0,0,-1),(72,11.34,5.43,.95,.4,.2,-1),(103,11.32,5.41,1.23,.39,.05,.68),(123,11.42,5.52,1.47,.11,.09,1),(143,11.48,5.62,1.50,-.05,.02,1),(151,11.47,5.59,1.48,-.04,.07,1),(178,11.56,5.51,1.43,.09,.03,1),(209,11.79,5.38,1.16,.71,.02,-.50),(239,11.42,5.35,.73,.19,0,-1)],(-.16,-.17,-.91))
arm_path(6,'L',[(0,7.29,5.29,.76,.4,.08,-1),(55,7.63,5.42,1.19,.98,.11,.02),(94,8.04,5.41,1.47,.94,.09,.59),(115,8.32,5.40,1.71,.79,.03,.49),(129,8.49,5.43,1.75,.88,.04,.51),(144,8.43,5.43,1.70,.85,.07,.44),(175,8.31,5.35,1.50,.88,.04,.07),(200,8.07,5.41,1.02,.36,.15,-.98),(239,7.97,5.30,.63,.21,0,-1)],(0,-.17,-1))
arm_path(8,'R',[(0,3.31,5.33,.79,-.3,.1,-1),(37,3.28,5.45,1.18,-1,.11,-.1),(59,3.34,5.45,1.43,-.78,.08,.64),(82,3.42,5.51,1.46,-.22,.08,1),(99,3.45,5.64,1.51,-.13,.03,.98),(112,3.10,5.41,1.32,-.26,.03,.92),(124,2.60,5.35,1.02,-.6,.15,-.66),(154,1.65,5.17,.87,.07,.24,-1),(239,1.46,5.07,.81,.17,.13,-1)],(.19,-.24,-1))

episode=BASE/'production/scripts/relay.py'
exec(compile(episode.read_text(),str(episode),'exec'))
episode=BASE/'production/scripts/silence.py'
exec(compile(episode.read_text(),str(episode),'exec'))
# survey positions
survey={'P':(1.71,2.65,99),'F':(12.96,7.52,-42),'V':(11.34,8.14,53),'L':(3.13,4.99,131),'M1':(11.94,4.86,-22),'M2':(8.37,4.91,140),'L0':(11.79,7.94,-7)}
for n,p in survey.items():
    stage(n,1921,*p)
    for bn in rests[n]:pose(n,bn,1921)
    if n=='L0':stage(n,1921,0,0,0,-15)
for k,root in blinds.items():
    for sh,p in enumerate(['R1','R2','R3','R4','R5','R5','R5','R6']):
        for fr in [1,240]:
            key(root,'scale',sh*240+fr,((1,1,1) if p==k else (.0001,)*3))
    key(root,'scale',1921,(.0001,)*3)
    # Close reverse sightlines in each bright room as well, and leave the plan cutaway unobstructed.
    key(root,'scale',2160,(.0001,)*3)
    for i in range(6):
        for f in [2161+i*96,2256+i*96]:
            key(root,'scale',f,((1,)*3 if k=='R'+str(i+1) else (.0001,)*3))
# Flats which were never given a theatrical light are omitted from the blackout exposure.
for c in kit.values():
    for objd in c.all_objects:
        if objd.type not in {'CAMERA','EMPTY','ARMATURE'}:
            for f,st in [(1,True),(1920,True),(1921,False)]:
                key(objd,'hide_render',f,st)
# roof and top fittings are lifted out of section camera for the plan inspection only
for o in list(ceiling.objects)+[o for o in deco.objects if any(t in o.name for t in ['joist','K cable'])]:
    for f,v in [(1,False),(1920,False),(1921,True),(2160,True),(2161,False)]:
        key(o,'hide_render',f,v);key(o,'hide_viewport',f,v)
# Cinematography: 8 separate players' eyelines, one orbit, 6 survey dollies
def aim(o,target,roll=0):
    q=(Vector(target)-o.location).to_track_quat('-Z','Y')
    angle=(q@Quaternion((0,0,1),roll))
    if o.type=='CAMERA':
        if o.rotation_quaternion.dot(angle)<0:angle.negate()
        o.rotation_quaternion=angle
    else:o.rotation_euler=angle.to_euler()
def camera(n,t,p,look,lens,ortho=0):
    switch(cams)
    c=b.data.cameras.new(n);c.lens=lens;c.sensor_width=36;c.clip_start=.035;c.clip_end=130;c.passepartout_alpha=1.
    if ortho:c.type='ORTHO';c.ortho_scale=ortho
    o=obj('CAM-'+n,c,p);o.rotation_mode='QUATERNION';aim(o,look)
    cm=s.timeline_markers.new(n,frame=t);cm.camera=o
    return o
def take(o,f,p,look,roll=0):
    at(o,f,p);aim(o,look,roll);o.keyframe_insert('rotation_quaternion',frame=f)
shots=[
('01 Air intake',(2.56,1.48,1.58),(3.06,4.78,1.39),23,1),
('02 Descent',(7.40,.91,1.24),(7.92,4.01,1.49),20,1),
('03 Canister',(12.50,1.79,1.57),(12.03,4.90,1.51),21,1),
('04 Rain',(11.65,8.13,1.56),(12.07,5.08,1.44),20,-1),
('05 North cage',(7.40,9.09,1.24),(8.04,5.90,1.37),19,-1),
('06 Interpose',(7.38,9.08,1.24),(8.12,5.05,1.38),22,-1),
('07 Silence',(8.93,8.18,1.57),(8.11,5.06,1.38),23,-1),
('08 Last leaf',(3.07,8.23,1.54),(3.03,5.19,1.39),23,-1)]
for j,(name,eye,aim0,lens,sign) in enumerate(shots):
    start=1+j*240;cam=camera(name,start,eye,aim0,lens)
    for f in list(range(0,240,2))+[239]:
        t=f/24
        x,y,z=eye;a,y2,c=aim0
        m=.007*sin(2.07*t+j);z+=m
        r=.0045*sin(t*1.23)
        x+=.019*sin(t*.92)+.007*cos(t*1.67)
        a+=.041*sin(t*1.28-.47);c+=.013*sin(t*.67)
        if j not in (1,4,5):y+=sign*(.21*smooth(t/5)-.24*smooth((t-5)/1.35))
        if j==0:
            a+=curve(t,[(0,-.39),(2,.01),(4,0),(5.78,.59),(8,.06)])
            r+=.039*math.exp(-((t-5.25)/.33)**2)*sin(t*19)
        if j==1:
            r+=roll(t);x-=sin(roll(t));c+=.13*sin(.48*t)-.15*smooth((t-6.2)/1.2)
        if j==2:
            c+=curve(t,[(0,-.38),(2,-.28),(5.6,.16),(7.78,.23),(9.9,.08)])
            a+=.22-.41*smooth((t-6)/3)
        if j==3:a+=.43*cos(t*.53)+.23
        if j==4:
            z+=lift(t);c+=lift(t)*.51+.135*sin(t*.66)-.2*math.exp(-((t-6.8)/1.02)**2)
            r+=.011*sin(4*t)*math.exp(-((t-6.12)/.67)**2)
        if j==5:a+=.395*cos(t*.51)
        if j==6:
            a+=.36*sin((t-1)*.66)
            c-=.68*smooth((t-5.8)/2)
            r-=.023*math.exp(-((t-6)/.37)**2)*sin(t*16)
        if j==7:
            x+=.135+.061*smooth((t-4.96)/.65)
            a+=.657*(1-smooth((t-4.75)/.70))
            a+=curve(t,[(0,.37),(2.85,.25),(4.82,-.19),(5.46,-.74),(5.5,-.93),(8,-.49),(10,-.31)])
            c+=curve(t,[(0,-.21),(2.26,.006),(4.27,.018),(5.46,-.18),(5.5,-.391),(8.08,-.253),(10,-.24)])
        take(cam,start+f,(x,y,z),(a,y2,c),r)
# A slight rim on the interlocked sleeve as the frame closes
surveycam=camera('09 Axonometric',1921,(2,-5,26),(7.5,5,1.4),50,23)
for f in list(range(0,240,2))+[239]:
    a=-pi/2-.47+.94*smooth(f/239)
    take(surveycam,1921+f,(7.5+12*cos(a),5+12*sin(a),27),(7.5,5,1.6))
    key(surveycam.data,'ortho_scale',1921+f,24.9-4.5*sin(pi*f/239)**2)
details=[
('10 Desk',(4.12,3.32,1.8),(.90,2.93,1.72),(2.60,.54,1.03),18),
('11 Roll',(9.44,3.30,1.87),(8.12,3.439,1.5),(6.76,.98,.71),16),
('12 Signal',(14.05,3.43,1.90),(11.83,3.42,1.65),(12.07,.74,1.16),18),
('13 Ward',(10.82,6.67,1.77),(12.39,6.71,1.72),(12.53,9.07,1.11),17),
('14 Heave',(9.47,6.63,1.71),(7.55,6.52,1.55),(6.90,8.92,.77),16),
('15 Gate',(1.47,9.05,1.77),(3.21,9.04,1.65),(3.11,6.09,1.36),17)]
for j,(name,p,q,t,lens) in enumerate(details):
    f=2161+96*j;c=camera(name,f,p,t,lens)
    for i in [0,95]:take(c,f+i,p if not i else q,t)
def light(n,p,target,kind,power,color,size=.75):
    switch(lgt)
    li=b.data.lights.new(n,kind);o=obj('LGT-'+n,li,p);li.energy=power;li.color=linear(color)
    if kind=='AREA':li.shape='DISK';li.size=size
    if kind=='SPOT':li.spot_size=size;li.spot_blend=.79;li.shadow_soft_size=.14
    if kind=='POINT':li.shadow_soft_size=size
    aim(o,target);return li
def lightplot(li,vec,high):
    for j,v in enumerate(vec):
        for f in [j*240+1,j*240+240]:key(li,'energy',f,v)
    key(li,'energy',1921,high)
def zone(inx,p):
    return [p if i+1 in inx else 0 for i in range(8)]
for id,(label,x,y,u,v) in rooms.items():
    x0,y0=mids[id]
    if id=='K':continue
    i=int(id[-1]);seq={1:[1],2:[2],3:[3],4:[4],5:[5,6,7],6:[8]}[i]
    sign=1 if i<4 else -1
    li=light('Practical '+id,(x0-.54,y0-.38*sign,2.91),(x0,y0,.12),'AREA',0,'b5dbec',2.32)
    lightplot(li,zone(seq,4.6),248)
    li=light('Softbox '+id,(x0+1.56,y0+sign*1.02,2.38),(x0-.53,y0-.46*sign,.88),'AREA',0,'ffd49f',1.37)
    lightplot(li,zone(seq,2.4),114)
    li=light('Floor '+id,(x0-1.51,y0+1.55*sign,.47),(x0,y0,0),'POINT',0,'f65222',.28)
    lightplot(li,zone(seq,2.2),4.8)
    li=light('Cut '+id,(x0-1.26,y0-.59*sign,2.44),(windows['V'+str(i)][0],5.1,1.37),'SPOT',0,'c2d4ce',.83)
    lightplot(li,zone(seq,34),29)
for idx in range(3):
    x=[3.03,8.15,11.99][idx];which=([1,8],[2,5,6,7],[3,4])[idx]
    for sign in [-1,1]:
        li=light('Side %d / %d'%(idx,sign),(x+1.20*sign,4.99,2.46),(x,5.,1.20),'AREA',0,'b6e6ec' if sign==-1 else 'ff733b',.63)
        vec=zone(which,34 if sign==-1 else 17);lightplot(li,vec,75)
        if idx==0:
            for f,v in [(60,34),(102,82),(110,4),(118,0),(143,28),(191,17)]:key(li,'energy',f,v)
        if idx==1:
            for f,v in [(1444,20),(1569,46),(1579,0),(1602,3),(1625,20)]:key(li,'energy',f,v)
    li=light('Pool '+str(idx),(x,4.99,2.93),(x,4.82,0),'POINT',0,'fff0b9',.34);lightplot(li,zone(which,5),50)
for j in range(8):
    name,eye,target,lens,sign=shots[j];x=target[0]
    li=light('Edge '+str(j),(x-.43,5+.435*sign,1.88),(x,5,1),'POINT',0,'76d8ea' if j not in (0,2,6) else 'ff542d',.24)
    lightplot(li,zone([j+1],16.),0)
    li=light('Bounce '+str(j),(x,5-.52*sign,1.04),(x,5,1),'POINT',0,'9ad9cf',.26);lightplot(li,zone([j+1],3.9),0)
    if j in [1,4]:
        for i in range(13):
            f=1+j*240+int(230*i/12)
            key(li,'energy',f,4 if i%2 else 13)
for f,v in [(1,.085),(1920,.085),(1921,.61),(2160,.61),(2161,.16)]:key(bg.inputs[1],'default_value',f,v)
li=light('Section wash',(7.4,4.8,11),(7.5,5,0),'AREA',0,'fff0d7',11.2)
for f,v in [(1,0),(1920,0),(1921,2560),(2160,2560),(2161,0)]:key(li,'energy',f,v)
# A short blackout marks the time cut from the closing rain gesture to H10.
li=light('Falling cuff',(8.364,6.523,1.368),(8.037,5.891,.819),'SPOT',0,'b7d1d5',1.15)
for f,w in [(1,0),(1599,0),(1607,15),(1622,19),(1640,16),(1673,11),(1680,9),(1681,0)]:key(li,'energy',f,w)
li=light('Felt',(8.38,6.52,1.38),(8.094,5.897,.605),'SPOT',0,'fbc58b',.59)
for f,w in [(1,0),(1579,0),(1586,4),(1590,8),(1601,4),(1650,2),(1680,2.6),(1681,0)]:key(li,'energy',f,w)
li=light('Last rain',(4.04,6.42,2.15),(3.795,6.73,1.41),'POINT',0,'feb378',.26)
for f,w in [(1,0),(1680,0),(1681,3.2),(1754,3.4),(1792,2.7),(1808,0),(2736,0)]:key(li,'energy',f,w)
li=light('Last wrist',(2.64,6.96,1.63),(2.44,6.50,1.14),'POINT',0,'f9b27d',.152)
for f,w in [(1,0),(1813,0),(1819,5.6),(1850,6.8),(1904,4.2),(1920,2.8),(1921,0)]:key(li,'energy',f,w)
for f,v in [(1,0),(1806,0),(1811,-7),(1814,-7),(1821,0),(2736,0)]:key(s.view_settings,'exposure',f,v)
s.frame_start=1;s.frame_end=2736;s.camera=surveycam
s.frame_set(2040)
s.render.image_settings.file_format='PNG'
s.render.filepath='//renders/st12_'
s['readme']='1–1920: player view, 8 x 10 s | 1921–2160: cutaway | 2161–2736: room tours. 24 fps, 1 unit = 1 m'
# Save the stage in bright section view. All cameras are bound to timeline markers.
for area in b.context.screen.areas:
    if area.type=='VIEW_3D':
        space=area.spaces.active
        space.overlay.show_overlays=False
        space.region_3d.view_perspective='CAMERA'
        space.region_3d.view_camera_zoom=4
        space.shading.type='MATERIAL';space.shading.use_scene_lights=True;space.shading.use_scene_world=True
s.render.use_persistent_data=True
bake_type()
b.data.fonts.remove(font)
from surveycast import survey as park_in_closeup
park_in_closeup(s)
b.ops.wm.save_as_mainfile(filepath=str(D/'ST12.blend'),compress=True)
((BUILD if not os.getenv('AUDITION') else D)/'assembly.json').write_text(json.dumps({'objects':len(s.objects),'materials':len(b.data.materials),'markers':len(s.timeline_markers)}))
print('done',len(s.objects),len(b.data.materials),len(s.timeline_markers),time.time()-t0)
