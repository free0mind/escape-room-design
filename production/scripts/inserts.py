"""Three editorial inserts for the introduction. Original props, no external art.
1–168 the visitor, 169–312 still life, 313–552 rain. 24 fps. Bake > render.py
"""
import bpy as b,numpy as np,json,sys,time,math
from mathutils import Vector as V
from pathlib import Path
from math import sin,cos,pi,radians,exp
sys.path.insert(0,str(Path(__file__).resolve().parent))
from plan import BUILD,DEPT
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.name='ST12 · aluminium, brass, water'
s.render.engine='CYCLES';s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100;s.render.fps=24
s.cycles.samples=24;s.cycles.use_denoising=True
s.cycles.max_bounces=4;s.cycles.glossy_bounces=1;s.cycles.transparent_max_bounces=3
s.view_settings.view_transform='AgX'
try:s.view_settings.look='AgX - Medium High Contrast'
except TypeError:pass
s.world=b.data.worlds.new('Sodium vapour / night');s.world.use_nodes=True
bg=next(n for n in s.world.node_tree.nodes if n.type=='BACKGROUND')
bg.inputs[0].default_value=(.091,.143,.18,1);bg.inputs[1].default_value=.057
s.frame_start=1;s.frame_end=552
p=DEPT['04'];catalog=json.loads((p/'inventory.json').read_text())
def coll(n):
    c=b.data.collections.new(n);s.collection.children.link(c);return c
def asset(k,loc,rz=0):
    with b.data.libraries.load(str(p/catalog[k]['file']),link=False) as (src,dst):dst.collections=list(src.collections)
    c=dst.collections[0];c.name='Original / '+k
    section.children.link(c)
    root=next(o for o in c.all_objects if o.parent is None)
    root.location=loc;root.rotation_euler.z=radians(rz)
    return root
def add(n,data,p):
    o=b.data.objects.new(n,data);section.objects.link(o);o.location=p
    return o
def val(o,k,f,v):
    setattr(o,k,v);o.keyframe_insert(data_path=k,frame=f)
def frame(o,k,f):
    o.keyframe_insert(data_path=k,frame=f)
def aim(o,p,q,f=None):
    o.location=p
    o.rotation_euler=(V(q)-V(p)).to_track_quat('-Z','Y').to_euler()
    if f:
        frame(o,'location',f);frame(o,'rotation_euler',f)
def lamp(n,p,q,clr,e,w,h=0):
    d=b.data.lights.new(n,'AREA')
    d.shape='RECTANGLE' if h else 'DISK';d.energy=e;d.color=clr
    d.size=w
    if h:d.size_y=h
    o=add(n,d,p);aim(o,p,q)
    return o
def mat(n,color,r=.5,m=.0,speck=False):
    z=b.data.materials.new(n);z.diffuse_color=(*color,1);z.use_nodes=True
    tree=z.node_tree;nodes=tree.nodes;link=tree.links.new
    bs=next(x for x in nodes if x.type=='BSDF_PRINCIPLED')
    bs.inputs['Base Color'].default_value=(*color,1)
    bs.inputs['Roughness'].default_value=r
    bs.inputs['Metallic'].default_value=m
    if speck:
        uv=nodes.new('ShaderNodeTexCoord');uv.location=(-980,40)
        noise=nodes.new('ShaderNodeTexNoise');noise.location=(-780,100)
        noise.inputs['Scale'].default_value=66
        noise.inputs['Detail'].default_value=4
        noise.inputs['Roughness'].default_value=.61
        link(uv.outputs['Object'],noise.inputs['Vector'])
        ramp=nodes.new('ShaderNodeValToRGB');ramp.location=(-543,198)
        for ii,st,v in [(0,.286,.197),(1,.664,1.09)]:
            x=ramp.color_ramp.elements[ii];x.position=st;x.color=tuple(c*v for c in color)+(1,)
        link(noise.outputs['Fac'],ramp.inputs['Fac']);link(ramp.outputs[0],bs.inputs['Base Color'])
        nm=nodes.new('ShaderNodeBump');nm.location=(-388,-124);nm.inputs['Strength'].default_value=.26;nm.inputs['Distance'].default_value=.0012
        link(noise.outputs['Fac'],nm.inputs['Height']);link(nm.outputs[0],bs.inputs['Normal'])
    return z
def mesh(n,vs,fs,surf,loc=(0,0,0)):
    me=b.data.meshes.new(n);me.from_pydata(vs,[],fs);me.update();me.materials.append(surf)
    return add(n,me,loc)
def block(n,p,d,surf,bevel=0):
    x,y,z=(u*.5 for u in d)
    vs=[(x*a,y*b,z*c) for c in [-1,1] for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    ob=mesh(n,vs,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],surf,p)
    if bevel:
        mod=ob.modifiers.new('Edge','BEVEL');mod.width=bevel;mod.segments=3
        ob.modifiers.new('Normals','WEIGHTED_NORMAL')
    return ob
def lens(n,f,mm,foc,fstop):
    d=b.data.cameras.new(n);d.lens=mm;d.clip_start=.012;d.clip_end=25
    d.dof.use_dof=True;d.dof.aperture_fstop=fstop;d.dof.aperture_blades=8
    o=add('Lens / '+n,d,(0,0,0));focus=add('Focus / '+n,None,foc);focus.empty_display_type='PLAIN_AXES';focus.empty_display_size=.042;d.dof.focus_object=focus
    s.timeline_markers.new(n,frame=f).camera=o
    return o,focus
petrol=mat('Aged paint',(.058,.119,.108),.55,.29,True)
shadow=mat('Solid umber',(.014,.021,.022),.46,.42)
grain=mat('Bakelite',(.05,.041,.032),.65,.17,True)
amber=mat('Madder',(.51,.099,.025),.53,.14,True)
light=mat('Ivory',(.67,.619,.502),.76,.06,True)
black=mat('Roof paper',(.012,.019,.021),.64,.03,True)
zinc=mat('Lead grey',(.167,.199,.193),.36,.67,True)
cold=(.309,.81,1);warm=(1,.208,.045);cream=(1,.758,.542)
section=coll('01 · A line of light')
tin=asset('M1',(0,0,0),-16)
for ob in section.all_objects:
    if ob.name.startswith('GEO-Aluminium') or 'Aluminium can' in ob.name:
        drum=ob;al=mat('Drawn aluminium',(.364,.437,.436),.296,.945,True)
        ob.data.materials[0]=al
        for poly in ob.data.polygons:
            if abs(poly.normal.z)<.1:poly.use_smooth=True
block('Void',(0.,1.58,1.98),(6,.11,4),black)
for i in range(18):
    x=i*.176-1.58
    block('Lining',(x,1.477,1.924),(.161,.037,3.756),petrol,.012)
for i in range(7):block('Lead hook',(-1.15+i*.34,1.35,1.792),(.027,.03,3.318),grain)
for i in range(5):block('Wire',(0,1.31,1.26+i*.37),(4.3,.02,.019),zinc)
# Slotted framing is in a different plane from the suit.
for x in [-.685,-.52,.565]:
    block('Window edge',(x,-.505,1.83),(.055,.074,2.27),shadow,.005)
for z in [1.18,2.815]:
    block('Louvre',(0,-.433,z),(4,.103,.112),shadow,.014)
rim=lamp('Strip / red',(.53,-.21,2.16),(.02,-.046,2.19),warm,9,.059,.975)
for f,q in [(1,.64),(26,2.4),(60,1.02),(72,2),(79,13),(133,8),(168,5.6)]:val(rim.data,'energy',f,q)
blue=lamp('Skylight',(-.71,.25,2.31),(0,0,2.12),cold,9,.246,1.066)
lamp('Paper',(-.52,-1.44,2.86),(0,0,2.18),(.72,.86,.88),3.8,.085,.44)
lamp('Test bench',(1.19,1.056,1.47),(-.11,1.54,2.22),warm,1.52,.18,.423)
lamp('Smoke in light',(-.29,.97,2.36),(-.27,1.66,2.24),cold,1.2,.35,.43)
op,opmark=lens('A · aluminium',1,51,(0,-.164,2.143),4.8)
for f,pt,tg in [(1,(.59,-.899,1.928),(-.052,-.032,2.148)),(70,(.139,-1.496,1.878),(-.171,-.017,2.165)),(130,(-.242,-1.742,1.89),(-.286,-.038,2.227)),(168,(-.41,-1.831,1.871),(-.313,-.058,2.212))]:aim(op,pt,tg,f)
for f,z,rot in [(1,0,-16),(61,0,-17),(102,-.014,-6),(168,0,-3)]:
    val(tin,'location',f,(0,0,z));val(tin,'rotation_euler',f,(0,0,radians(rot)))
# The still life is intentionally separate from the performance blocking.
section=coll('02 · Inventory')
d=10
block('Field desk',(d,0,-.056),(3,2.4,.105),petrol,.008)
for i in range(4):
    block('Inset',(d,.48-i*.019,-.002),(2.74,.007,.004),grain)
asset('P02',(d+.131,.575,0),-3)
asset('P21',(d-.304,.075,0),11)
asset('H6',(d+.562,.306,0),17)
asset('P24',(d+.188,-.162,.001),-14)
asset('H2',(d-.139,-.195,.001),23)
asset('H4',(d+.117,.062,0),18)
asset('H14',(d+.015,-.04,.003),13)
asset('H1',(d-.592,.064,.002),-26)
asset('H5',(d+.431,-.008,.001),-44)
# Original weather chart print under the still-life.
def paper(label,x,y,w,h,angle,ref):
    m=mat(label,(.55,.49,.35),.849,.01)
    im=b.data.images.load(str(BUILD/('stock-%d.png'%ref)),check_existing=True);im.pack()
    tex=m.node_tree.nodes.new('ShaderNodeTexImage');tex.image=im;tex.location=(-546,287)
    bs=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED')
    m.node_tree.links.new(tex.outputs['Color'],bs.inputs['Base Color'])
    o=mesh('Paper / '+str(ref),[(-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0),(-w/2,h/2,0)],[(0,1,2,3)],m,(x,y,.0008))
    uv=o.data.uv_layers.new(name='Chart')
    for i,k in enumerate([(0,0),(1,0),(1,1),(0,1)]):uv.data[i].uv=k
    o.rotation_euler.z=radians(angle)
paper('Observation',d-.321,-.213,.302,.427,12,4)
paper('Ward print',d+.457,-.251,.264,.373,-21,2)
lamp('Daylight',(d-.44,-.238,.86),(d-.096,0,0),(.81,.877,.95),14.1,.52,.308)
lamp('Relay',(d+.55,.353,.60),(d+.169,.006,0),warm,8.64,.24,.29)
lamp('Short wave',(d-.862,.572,.62),(d-.283,.18,.016),cold,9.38,.32,.317)
lamp('Raking',(d+.204,-.945,.231),(d+.188,0,.145),cream,3.1,.212,.36)
table,tabmark=lens('B · evidence',169,42,(d-.105,-.171,.027),7.8)
for f,pt,to,fo in [(169,(-.362,-.72,.50),(-.103,-.108,.041),(-.101,-.183,.012)),(218,(-.229,-.67,.65),(-.022,-.042,.044),(.03,-.021,.026)),(285,(.229,-.678,.952),(.013,.047,.065),(.099,.056,.036)),(312,(.372,-.67,1.02),(.023,.063,.069),(-.09,.103,.076))]:
    pl=lambda v:(v[0]+d,*v[1:])
    aim(table,pl(pt),pl(to),f);val(tabmark,'location',f,pl(fo))
# Ripple study. Water responds to the exact times of 'rain' in sound.make_theme.
section=coll('03 · The next storm')
x0=20.
block('Pump room',(x0,0,-.033),(3,2.24,.066),black,.014)
asset('P26',(x0,0,0),-32)
for sign in (-1,1):
    for j in range(3):
        block('Join',(x0+sign*(.371+j*.019),0,.001),(.004,1.91,.002),shadow)
water=mat('Cool water',(.049,.123,.132),.125,.57)
bs=next(x for x in water.node_tree.nodes if x.type=='BSDF_PRINCIPLED')
bs.inputs['IOR'].default_value=1.333;bs.inputs['Coat Weight'].default_value=.764;bs.inputs['Coat Roughness'].default_value=.068
rng=np.random.default_rng(19790416)
marks=np.array([0,.468,1.116,1.315,1.477,1.98,2.123,2.274,2.381,2.488,2.645,3.845])*.894+2.7
locs=[(-.044,.041),(.053,-.044),(-.026,.052),(.019,.032),(.027,-.014),(.092,-.069),(-.035,.059),(-.018,.036),(-.075,-.022),(-.021,-.036),(.011,.08),(-.002,.011)]
height=.116;radius=.2025
n=160;nr=91
verts=[(0,0,0)];faces=[]
for ri in range(nr):
    r=radius*(ri+1)/nr
    for ai in range(n):
        angle=ai*2*pi/n
        verts.append((r*cos(angle),r*sin(angle),0))
        a=ri*n+ai+1;z=ri*n+(ai+1)%n+1
        faces.append((0,a,z) if ri==0 else (a-n,a,z,z-n))
surf=mesh('Shallow meniscus',verts,faces,water,(x0,0,height))
for face in surf.data.polygons:face.use_smooth=True
surf.shape_key_add(name='Rest')
m=np.array(verts,dtype=np.float32)
ds=[np.hypot(m[:,0]-x,m[:,1]-y) for x,y in locs]
surface_r=np.hypot(m[:,0],m[:,1])
for f in range(374,553,2):
    t=(f-313)/24
    z=.00052*np.exp((surface_r-radius)/.004)
    for h,(at,r) in enumerate(zip(marks,ds)):
        age=t-at
        if age<0 or age>3.2:continue
        dt=r-.315*age
        z+=np.exp(-2.56*age)*np.cos(dt*222)*np.exp(-(dt/.061)**2)*(.0086 if h==len(marks)-1 else .00263)
        z-=np.exp(-8.15*age-(r/.011)**2)*.009
        z+=np.exp(-2.9*age)*np.sin((.373-r-.315*age)*195)*np.exp(-((.373-r-.315*age)/.056)**2)*.00128
    m[:,2]=z
    k=surf.shape_key_add(name='Rain %03d'%f,from_mix=False)
    k.data.foreach_set('co',m.ravel())
    for i,w in [(f-2,0.),(f,1.),(f+2,0.)]:val(k,'value',i,w)
for la in surf.data.shape_keys.animation_data.action.layers:
    for strip in la.strips:
        for bag in strip.channelbags:
            for fc in bag.fcurves:
                for pt in fc.keyframe_points:pt.interpolation='LINEAR'
for i,(at,(px,py)) in enumerate(zip(marks[:-1],locs)):
    b.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=.0036,location=(x0+px,py,height))
    o=b.context.object
    o.name='Droplet %02d'%(i+1)
    for c in list(o.users_collection):c.objects.unlink(o)
    section.objects.link(o);o.data.materials.append(water)
    f=313+at*24
    for j in range(-5,2):
        tm=(f+j-313)/24
        dz=max(-.104,2.85*(at-tm)-4.905*(at-tm)**2)
        val(o,'location',f+j,(x0+px,py,height+dz))
        val(o,'scale',f+j,(.0001,)*3 if j>=1 else (.96,.96,1.48))
    val(o,'scale',f-6,(.0001,)*3)
# Reflections on the surface and the blue rim.
lamp('Ward light',(x0-.421,.463,.649),(x0,0,.074),(.825,.949,1),4.6,.035,.416)
lamp('Window strip',(x0+.126,.56,.662),(x0,.013,.106),cold,2.45,.043,.376)
lamp('Canopy',(x0-.547,-.42,.49),(x0,0,.101),(.34,.584,.74),1.41,.652)
lamp('Across the track',(x0+.593,.348,.38),(x0,0,.024),warm,3.81,.091,.409)
lamp('Glint',(x0+.041,.392,.853),(x0,0,.116),cream,1.427,.312,.019)
end,em=lens('C · weather',313,48,(x0-.03,.017,height),6.4)
for f,p0,q0 in [(313,(-.23,-.736,.482),(-.143,-.027,.097)),(382,(-.098,-.471,.558),(-.017,0,.107)),(460,(.051,-.36,.605),(.007,0,.107)),(552,(.104,-.366,.867),(-.239,-.058,.097))]:
    aim(end,(x0+p0[0],*p0[1:]),(x0+q0[0],*q0[1:]),f)
s['source']='ST12 / P26 / editorial insert. Water only in film. No liquid in live performance.'
s['timeline']='01: 1–168 / 02: 169–312 / 03: 313–552. 24 fps.'
s.camera=op;s.frame_set(108)
b.context.view_layer.update()
for area in b.context.screen.areas:
    if area.type=='VIEW_3D':
        area.spaces.active.region_3d.view_perspective='CAMERA'
        area.spaces.active.overlay.show_overlays=False
s.render.filepath='//frames/insert_'
b.context.preferences.filepaths.save_version=0
if 'portrait' in sys.argv:
    from vertical import compose
    compose(globals())
else:
    b.ops.wm.save_as_mainfile(filepath=str(p/'ST12_片头与片尾.blend'),compress=True)
    print('INSERT END',len(s.objects),flush=True)
