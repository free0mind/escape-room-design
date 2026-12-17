"""Batched Blender mesh construction in metres. Local front looks toward -Y.
Native UVs in object space. Each moving link is a distinct transform, all of its
subparts and UV seams remain editable. No external geometry or material packs.
"""
import bpy as b, bmesh, math,random,os,sys,collections,time
from mathutils import Vector as V, Matrix as M, Quaternion as Q, Euler
from math import sin,cos,pi,sqrt,atan2,radians as rad,tau
from functools import lru_cache
from plan import *
from mathutils.geometry import tessellate_polygon
import numpy as np
s=b.context.scene
rng=random.Random(124)
tex=TEMP/'maps'
MATS={};SZ={};mdef={};ASSETS={};ROOTS={};POOLS={};groups={};parts={}
def lin(col):
    if not isinstance(col,str):return tuple(col)
    def f(i):
        u=int(col[i:i+2],16)/255
        return u/12.92 if u<.04045 else ((u+.055)/1.055)**2.4
    return f(0),f(2),f(4)
def mat(key,col='ffffff',metal=0,rough=.59,pat=None,scale=.65,height=.0018,em=0,trans=0,alpha=1):
    if key in MATS:return MATS[key]
    m=b.data.materials.new('MAT-'+key);m.use_nodes=True
    m.diffuse_color=(*lin(col),alpha)
    n=m.node_tree.nodes;l=m.node_tree.links
    bs=next(z for z in n if z.type=='BSDF_PRINCIPLED')
    ni=bs.inputs
    def socket(k):
        return next((i for i in ni if i.name==k and i.enabled),next((i for i in ni if i.name==k),None))
    def inp(k,v):
        z=socket(k)
        if z is not None:z.default_value=v
    def feed(k,o):
        if socket(k)!=None:l.new(o,socket(k))
    inp('Base Color',(*lin(col),1));inp('Metallic',metal);inp('Roughness',rough)
    inp('IOR',1.46);inp('Transmission Weight',trans);inp('Alpha',alpha)
    if pat in ('cotton','cloth'):inp('Sheen Weight',.18)
    if pat=='leather':inp('Coat Weight',.12)
    if em: inp('Emission Color',(*lin(col),1));inp('Emission Strength',em)
    def node(id,x,y):
        o=n.new('ShaderNode'+id);o.location=(x,y);return o
    src=''
    if pat:
        fp=tex/(pat+'.jpg') if isinstance(pat,str) else pat
        assert fp.is_file(),fp
        src=fp.name
        i=node('TexImage',-885,400);i.image=b.data.images.load(str(fp),check_existing=True)
        c=i.outputs[0]
        if col!='ffffff':
            d=node('MixRGB',-478,440);d.blend_type='MULTIPLY';d.inputs[0].default_value=1
            d.inputs[2].default_value=(*lin(col),1);l.new(c,d.inputs[1]);c=d.outputs[0]
        feed('Base Color',c)
        if em: feed('Emission Color',c)
        hp=tex/(str(pat)+'_h.jpg')
        if hp.is_file():
            j=node('TexImage',-885,40);j.image=b.data.images.load(str(hp),check_existing=True)
            j.image.colorspace_settings.name='Non-Color'
            sep=node('SeparateColor',-546,20);l.new(j.outputs[0],sep.inputs[0])
            if height>0:
                d=node('Bump',-220,-165);d.inputs['Strength'].default_value=.58;d.inputs['Distance'].default_value=height
                l.new(sep.outputs[0],d.inputs['Height']);feed('Normal',d.outputs[0])
            p=node('Math',-269,76);p.operation='ADD';p.inputs[1].default_value=rough-.50;p.use_clamp=True
            l.new(sep.outputs[1],p.inputs[0]);feed('Roughness',p.outputs[0])
    MATS[key]=m;SZ[key]=scale
    mdef[key]=dict(src=src,c=col,m=metal,r=rough,t=trans,a=alpha,e=em,d=height)
    return m
def palette():
    for key,sc in zip(['plaster','dark','clinic','ochre','tilewall','tile','slab','rustfloor','board','pine'],[3.4,3.4,3.4,3.4,2.45,2.83,2.12,2.51,1.59,1.75]):
        mat(key,pat=key,scale=sc,height=.009 if key not in ('board','tilewall','tile','pine') else .004,rough=.42)
    for key,col,metal,rough,pat in [
        ('iron','656668',1,.55,'rust'),('steel','a6b2b6',1,.43,'can'),('tin','dcdbcf',1,.47,'can'),('brass','e2ae68',1,.39,'metal'),
        ('bronz','b77c43',1,.51,'rust'),('silver','dce8e7',1,.32,'metal'),('black','242928',0,.46,'rubber'),('pitch','090d0f',0,.89,None),
        ('soot','414647',0,.56,'rust'),('darkmt','343437',1,.59,'rust'),('nickel','92a4a6',1,.53,'metal'),
        ('oxide','9c462b',0,.68,'rust'),('nut','2d302d',1,.41,'metal'),('ruby','a53224',0,.36,'rust'),
        ('yellow','e3a632',0,.50,'can'),('orange','c35d28',0,.41,'can'),('mint','65968b',0,.45,'rust'),
        ('ivory','e4d7af',0,.46,'can'),('enamel','e1e1cb',0,.27,'metal'),('teal','2c5c59',0,.43,'rust'),
        ('cyan','378997',0,.40,'can'),('mud','735e42',0,.62,'coarse'),('dirt','504335',0,.81,'coarse'),('sand','c1a77c',0,.68,'coarse'),
        ('brick','9e684a',0,.61,'coarse'),('cement','afa797',0,.63,'coarse'),('sage','718171',0,.56,'coarse'),
        ('umber','564235',0,.43,'leather'),('seat','70392b',0,.40,'leather'),('hide','885237',0,.45,'leather'),
        ('green','434c38',0,.58,'cloth'),('canv','aa9c7b',0,.57,'cotton'),('wrap','e3ce9c',0,.61,'cotton'),('snow','e7e4d4',0,.54,'cotton'),
        ('wine','922825',0,.54,'cotton'),('scarlet','b42a20',0,.38,'leather'),('ribbon','af2017',0,.48,'cotton'),
        ('oil','262624',0,.27,'leather'),('pulp','ceba8c',0,.61,'paper'),('paper','fbefcc',0,.57,'paper'),
        ('ink','322e28',0,.52,None),('stamp','a1271e',0,.54,None),('graphite','364344',0,.47,'can'),('velvet','561612',0,.45,'cloth'),
        ('vinyl','141918',0,.32,'metal'),('jade','27453e',0,.23,'metal'),('rust','974727',1,.66,'rust')]:
        mat(key,col,metal,rough,pat,1.03 if pat=='coarse' else .48,.0025 if pat in ('rust','coarse') else .00073)
    for k,t in enumerate(['ffcb78','b8e8ff','ef4124','c7ffcd','ff9c34','fdfdea']):
        mat('lit'+str(k),t,rough=.31,em=[3.6,2.2,2.5,1.7,4.6,3][k])
    mat('frost','80cbc2',rough=.4,trans=.12,em=.13)
    mat('glass','758887',rough=.33,trans=0,alpha=.052)
    mat('bottle','4d6957',rough=.15,trans=.27)
    mat('lens','1b3639',rough=.11,metal=1);mat('lens2','927b92',rough=.15,metal=1)
    mat('wet','161e20',rough=.17,alpha=.68)
    mat('photo',pat=D['06']/'照片/1983_合影.png')
    for i in range(19):mat('sign%02d'%i,pat='sign%02d'%i)
    for i in range(4):mat('page%d'%i,pat='page%d'%i)
    for i in range(3):mat('dial%d'%i,pat='dial%d'%i)
    mat('scope',pat='scope',em=.40)
def simple(typ,name,coll=None,data=None,loc=(0,0,0),par=None):
    ob=b.data.objects.new(typ+'-'+name,data)
    (coll or s.collection).objects.link(ob)
    if par:ob.parent=par
    ob.location=loc
    if data is None:
        ob.empty_display_type='PLAIN_AXES';ob.empty_display_size=.055
    return ob
def collect(name,p=None):
    c=b.data.collections.new(name)
    (p or s.collection).children.link(c)
    return c
def group(name):
    if name not in groups:groups[name]=collect(name)
    return groups[name]
def anchor(code,title,p=(0,0,0),yaw=0,z='H',family='道具',tag='',review=True):
    assert code not in ROOTS,code
    c=collect(code+' · '+title,group(family+' / '+z+'  '+NAMES.get(z,z)))
    ob=simple('LOC',code+' '+title,c,loc=p);ob.rotation_euler[2]=rad(yaw)
    ROOTS[code]=ob;parts[code]=c
    ob['asset']=code;ob['name_cn']=title
    if review:
        ASSETS[code]=dict(id=code,title=title,zone=z,category=family,anchor=list(p),yaw=yaw,collection=c.name,root=ob.name,notes=tag)
    return ob
def child(par,tag,p=(0,0,0),rot=(0,0,0)):
    ob=simple('LOC',tag,par.users_collection[0],loc=p,par=par)
    ob.rotation_euler=rot;return ob
def rotmat(r=None):
    return (M.Identity(3) if not r else (r.to_matrix() if hasattr(r,'to_matrix')else r if isinstance(r,M) else Euler(r).to_matrix()))
def rz(d):return (0,0,rad(d))
def units(p,q):return (V(q)-V(p)).normalized()
def ax(a,c):return (V(c)-V(a)).to_track_quat('Z','Y').to_matrix()
def basis(d):
    u=(V((1,0,0))if abs(d.x)<.91 else V((0,1,0)))
    u=(u-u.dot(d)*d).normalized()
    return u,d.cross(u)
def mix(p,q,f):return V(p).lerp(V(q),f)
@lru_cache(None)
def block(shape,e,nseg):
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=1.)
    for v in bm.verts:v.co=tuple(v.co[i]*shape[i]for i in range(3))
    if e>.00001:
        bmesh.ops.bevel(bm,geom=list(bm.edges),offset=min(e,.47*min(shape)),segments=nseg,profile=.5,affect='EDGES')
    bm.normal_update();bm.verts.index_update()
    v=[tuple(a.co)for a in bm.verts]
    f=[(tuple(p.index for p in z.verts),max(range(3),key=lambda j:abs(z.normal[j])),max(map(abs,z.normal))<.999)for z in bm.faces];bm.free()
    return v,f
def cubeuv(v,i=2):
    return ((v[1],v[2]),(v[0],v[2]),(v[0],v[1]))[i]
def flat_normal(f,verts):
    v=V(verts[f[0]])
    return (V(verts[f[1]])-v).cross(V(verts[f[2]])-v).normalized()
class Geo:
    def __init__(self,root,name=None):
        self.root=root;self.title=name or root.name[4:]
        self.v=[];self.f=[];self.uv=[];self.sm=[];self.tags=[];self.wg=collections.defaultdict(list);self.bone=None
        self.mat={}
    def add(self,vs):
        n=len(self.v)
        self.v.extend(tuple(p) for p in vs)
        if self.bone:self.wg[self.bone].extend(range(n,len(self.v)))
        return n
    def face(self,ix,m,uv=None,sm=False,base=0):
        f=tuple(i+base for i in ix)if base else tuple(ix)
        if uv is None:
            n=flat_normal(f,self.v)
            axis=max(range(3),key=lambda j:abs(n[j]))
            uv=[cubeuv(self.v[k],axis) for k in f]
        self.uv.extend(uv)
        self.f.append(f);self.tags.append(self.mat.setdefault(m,len(self.mat)));self.sm.append(sm)
    def box(self,p,size,m,e=0,r=None,k=2,seed=.173):
        shape=tuple(round(float(x),6)for x in size)
        if min(shape)<=0:raise ValueError((self.title,p,size,m))
        vs,fs=block(shape,round(e,6),k);v=V(p);R=rotmat(r)
        base=self.add(R@V(a)+v for a in vs)
        sc=SZ[m]
        for f,axis,sm in fs:
            uv=[]
            for i in f:
                u,z=cubeuv(vs[i],axis)
                vu=seed if m not in ('plaster','dark','clinic','ochre','tilewall') else -v[2]/sc
                uv.append(((u/sc)+v[0]*.449-v[1]*.78, z/sc+(v[2]/sc if vu!=seed else seed)))
            self.face(f,m,uv,sm,base)
    def card(self,p,w,h,m,r=None,uv=(0,0,1,1)):
        R=rotmat(r);V0=V(p)
        base=self.add(V0+R@V((x,0,z))for x,z in ((-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)))
        a,c,d,l=uv
        self.face((0,1,2,3),m,((a,c),(d,c),(d,l),(a,l)),False,base)
    def quad(self,v,m,uv=None,sm=False):
        j=self.add(v);self.face(range(len(v)),m,uv,sm,j)
    def ringmesh(self,rings,m,sm=True,caps=True,period=None,wrap=True,uvfix=False):
        n=len(rings[0]);L=len(rings);o=self.add(p for row in rings for p in row)
        kk=SZ[m] if isinstance(m,str)else .6
        pp=period or max(sum(math.dist(a,d)for a,d in zip(v,v[1:]+v[:1]))for v in (rings[0],rings[L//2],rings[-1]))
        su=1 if uvfix else pp/kk
        cum=[0]
        for z in range(L-1):
            cum.append(cum[-1]+math.dist(rings[z][0],rings[z+1][0]))
        ll= (cum[-1]or 1)if uvfix else kk
        for z in range(L-1):
            v1,v2=cum[z]/ll,cum[z+1]/ll
            for j in range(n if wrap else n-1):
                t=(j+1)%n;u1=j/n*su;u2=(j+1)/n*su
                material=m if isinstance(m,str)else m(z,j)
                self.face((j,t,t+n,j+n),material,((u1,v1),(u2,v1),(u2,v2),(u1,v2)),sm,o+z*n)
        if caps:
            self.face(tuple(reversed(range(n))),m if isinstance(m,str)else m(0,0),base=o)
            self.face(range(n),m if isinstance(m,str)else m(L-2,0),base=o+n*(L-1))
    def cyl(self,a,c,r,m,n=16,r2=None,sm=True,caps=True):
        a=V(a);c=V(c)
        if (a-c).length<1e-5:return
        u,v=basis((c-a).normalized())
        self.ringmesh([[p+(u*cos(tau*i/n)+v*sin(tau*i/n))*R for i in range(n)]for p,R in ((a,r),(c,r if r2 is None else r2))],m,sm,caps)
    def stem(self,p,r,h,m,n=16,along=2,e=0):
        aa=V((0,0,0));aa[along]=h/2
        if not e:return self.cyl(V(p)-aa,V(p)+aa,r,m,n)
        self.lathe(p,[(r-e,-h/2),(r,-h/2+e),(r,h/2-e),(r-e,h/2)],m,n,d=aa.normalized())
    def ell(self,p,r,m,n=16,v=10,R=None,warp=None):
        E=rotmat(R);p=V(p)
        if isinstance(r,(int,float)):r=(r,r,r)
        def co(i,k):
            a=tau*i/n;t=pi*(k/v-.5)*.986
            q=(cos(t)*cos(a)*r[0],cos(t)*sin(a)*r[1],sin(t)*r[2])
            return p+E@V(warp(q,a,t)if warp else q)
        self.ringmesh([[co(i,k)for i in range(n)]for k in range(v+1)],m)
    def lathe(self,p,profile,m,n=24,d=(0,0,1),caps=True):
        p=V(p);d=V(d).normalized();u,v=basis(d)
        self.ringmesh([[p+(u*cos(tau*i/n)+v*sin(tau*i/n))*r+d*z for i in range(n)]for r,z in profile],m,True,caps)
    def tor(self,p,r,e,m,d=(0,0,1),n=24,k=7):
        # Revolved counterclockwise cross-section.
        self.lathe(p,[(r+cos(tau*i/k)*e,sin(tau*i/k)*e)for i in range(k+1)],m,n,d,False)
    def line(self,path,r,m,n=8,steps=1,cap=True):
        pp=[V(x)for x in path]
        rs=([r]*len(pp)if isinstance(r,(float,int)) else list(r))
        assert len(pp)==len(rs),(self.title,len(pp),rs)
        if steps>1:
            pp=[pp[0]]+pp+[pp[-1]]
            pts=[];rad=[]
            for i in range(1,len(pp)-2):
                A,B,C,D=pp[i-1:i+3]
                for k in range(steps):
                    t=k/steps;u=t*t
                    pts.append(B+.5*t*(C-A)+.5*u*(2*A-5*B+4*C-D)+.5*u*t*(3*B-A-3*C+D))
                    rad.append(rs[i-1]*(1-t)+rs[i]*t)
            pp=pts+[pp[-1]];rs=rad+[rs[-1]]
        rings=[];u=None
        for j,P in enumerate(pp):
            T=(pp[min(j+1,len(pp)-1)]-pp[max(j-1,0)]).normalized()
            if T.length<.01:continue
            if u is None or abs(u.dot(T))>.99:u,v=basis(T)
            else:u=(u-T.dot(u)*T).normalized();v=T.cross(u)
            rings.append([P+rs[j]*(u*cos(i*tau/n)+v*sin(i*tau/n)) for i in range(n)])
        if len(rings)>=2:self.ringmesh(rings,m,True,cap)
    def beam(self,p,q,w,h,m,e=0):
        v=V(p);u=V(q)
        self.box((u+v)*.5,(w,h,(v-u).length),m,e,(u-v).to_track_quat('Z','Y'))
    def disc(self,p,r,m,n=36,R=None):
        p=V(p);T=rotmat(R);uv=[(.5+.5*cos(i*tau/n),.5+.5*sin(i*tau/n))for i in range(n)]
        self.quad([p+T@V(((u-.5)*2*r,0,(v-.5)*2*r))for u,v in uv],m,uv)
    def end(self):
        if not self.f:return
        me=b.data.meshes.new('MSH-'+self.title);me.from_pydata(self.v,[],self.f);me.update()
        for tag in self.mat:me.materials.append(MATS[tag])
        me.polygons.foreach_set('material_index',np.asarray(self.tags,dtype=np.int32))
        me.polygons.foreach_set('use_smooth',np.asarray(self.sm,dtype=np.bool_))
        layer=me.uv_layers.new(name='Surface')
        layer.data.foreach_set('uv',np.asarray(self.uv,dtype=np.float32).ravel())
        ob=simple('GEO',self.title,self.root.users_collection[0],me,par=self.root)
        for bone,indices in self.wg.items():
            vg=ob.vertex_groups.new(name=bone);vg.add(indices,1,'REPLACE')
        self.v=[];self.f=[];self.uv=[];self.tags=[];self.sm=[]
        return ob
def geo(*args,**kwargs):return Geo(anchor(*args,**kwargs))
def key(o,t,prop,y):
    setattr(o,prop,y);o.keyframe_insert(data_path=prop,frame=t)
def put(o,t,v):key(o,t,'location',v)
def turn(o,t,r):key(o,t,'rotation_euler',r)
def light(tag,p,aim,w,color,size=.42,shape='AREA',spread=89,groupname='明场 / 检视'):
    da=b.data.lights.new('LGT-'+tag,shape)
    ob=simple('LGT',tag,group(groupname),da,p)
    da.color=color;da.energy=w
    if shape=='AREA':da.shape='DISK';da.size=size;ob.visible_glossy=False
    if shape=='SPOT':da.spot_size=rad(spread);da.spot_blend=.59
    if shape!='AREA':da.shadow_soft_size=size
    if hasattr(da,'specular_factor'):da.specular_factor=0.30
    if aim:ob.rotation_euler=(V(aim)-V(p)).to_track_quat('-Z','Y').to_euler()
    return ob
def cam(name,p,a,lens=25,ortho=0):
    ca=b.data.cameras.new('CAM-'+name);ob=simple('CAM',name,group('视点 / 摄影机'),ca,p)
    ca.lens=lens;ca.clip_start=.025;ca.clip_end=175
    if ortho:ca.type='ORTHO';ca.ortho_scale=ortho
    ob.rotation_euler=(V(a)-V(p)).to_track_quat('-Z','Y').to_euler()
    return ob
def init():
    global s
    b.ops.wm.read_factory_settings(use_empty=True)
    s=b.context.scene
    s.name='STATION 12  /  02';s.world=b.data.worlds.new('Night')
    s.world.use_nodes=True
    bg=next(n for n in s.world.node_tree.nodes if n.type=='BACKGROUND')
    bg.inputs[0].default_value=(.37,.51,.66,1);bg.inputs[1].default_value=.12
    s.render.engine='CYCLES';s.render.resolution_percentage=100;s.render.fps=24
    s.render.resolution_x=1920;s.render.resolution_y=1080;s.cycles.samples=32
    s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=96
    s.render.use_persistent_data=True;s.cycles.max_bounces=5;s.cycles.transmission_bounces=3
    s.cycles.glossy_bounces=2;s.cycles.diffuse_bounces=2;s.cycles.use_denoising=True
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
    s.render.use_file_extension=True;s.render.film_transparent=False
    palette()
    return s
def gpu(sample=8):
    add=b.context.preferences.addons['cycles'].preferences
    if 'METAL' in {e[0] for e in add.get_device_types(b.context)}: add.compute_device_type='METAL'
    if add.compute_device_type=='METAL':
        for d in add.get_devices_for_type('METAL'):d.use=d.type=='METAL'
        s.cycles.device='GPU'
    else:s.cycles.device='CPU'
    s.cycles.samples=sample;s.cycles.use_adaptive_sampling=False
    print('RENDER',s.cycles.device,s.cycles.samples,flush=True)
def jpg(path,w=1000,h=560,spl=6):
    assert s.camera and s.camera.data
    gpu(spl)
    s.render.resolution_x=w;s.render.resolution_y=h;s.render.filepath=str(path)
    t=time.time()
    b.ops.render.render(write_still=True)
    print('SAVED',path.name,round(time.time()-t,3),flush=True)
