"""Render an editorial, tabletop view of the actual assembled model.
Invoked in a fresh Blender process on ST12.blend. No saves to the source file."""
from pathlib import Path
from math import pi,sin,cos,radians
import os,time,sys
import bpy as B
from mathutils import Vector as V
root=Path(__file__).resolve().parents[2]
temp=root/'.build'/'partner'
args=sys.argv[sys.argv.index('--')+1:]
test='test' in args
dest=temp/('shoot-test' if test else 'shoot')
dest.mkdir(parents=True,exist_ok=True)
sc=B.context.scene
sc.frame_set(2050)
B.context.view_layer.update()
for x in list(sc.timeline_markers):sc.timeline_markers.remove(x)
sc.render.use_stamp=False;sc.render.use_stamp_filename=False
sc.render.resolution_x=1008 if test else 1920
sc.render.resolution_y=567 if test else 1080
sc.render.resolution_percentage=100
sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=98
sc.render.engine='CYCLES'
sc.render.use_persistent_data=True;sc.cycles.samples=5 if test else 20
sc.cycles.use_adaptive_sampling=False;sc.cycles.use_denoising=True
sc.cycles.max_bounces=3;sc.cycles.glossy_bounces=1
cc=B.context.preferences.addons['cycles'].preferences;device=os.environ.get('DEVICE','METAL')
try:
    cc.compute_device_type=device
    for d in cc.get_devices_for_type(device):d.use=(d.type==device)
    sc.cycles.device='GPU'
except (TypeError,ValueError):sc.cycles.device='CPU'
sc.world=B.data.worlds.new('Editorial night')
sc.world.use_nodes=True
skt=sc.world.node_tree.nodes.get('Background')
skt.inputs[0].default_value=(.055,.078,.105,1);skt.inputs[1].default_value=.22
# Existing room keys are held at the drawing review frame and dimmed in camera.
fixtures=[]
for o in list(sc.objects):
    if o.type=='LIGHT':
        li=o.data
        if li.energy>0:fixtures.append((o,li.energy))
work=B.data.collections.new('Station 12 / partner desk')
sc.collection.children.link(work)
def add(n,ref,loc=(0,0,0),parent=None):
    o=B.data.objects.new(n,ref)
    work.objects.link(o);o.parent=parent;o.location=loc
    return o
def aim(o,t):o.rotation_euler=(V(t)-o.location).to_track_quat('-Z','Y').to_euler()
def mat(n,rgb,m=.0,r=.52,noise=None):
    a=B.data.materials.new('Prop / '+n);a.use_nodes=True
    t=a.node_tree;g=t.nodes.get('Principled BSDF')
    g.inputs['Base Color'].default_value=(*rgb,1)
    g.inputs['Roughness'].default_value=r;g.inputs['Metallic'].default_value=m
    if noise:
        tex=t.nodes.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=noise;tex.inputs['Detail'].default_value=3
        cr=t.nodes.new('ShaderNodeValToRGB');e=cr.color_ramp.elements
        e[0].position=.15;e[0].color=(*[c*.57 for c in rgb],1)
        e[1].position=.88;e[1].color=(*[c*1.34 for c in rgb],1)
        t.links.new(tex.outputs['Fac'],cr.inputs[0]);t.links.new(cr.outputs['Color'],g.inputs['Base Color'])
        bump=t.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.16;bump.inputs['Distance'].default_value=.022
        t.links.new(tex.outputs['Fac'],bump.inputs['Height']);t.links.new(bump.outputs['Normal'],g.inputs['Normal'])
    return a
def mesh(n,verts,faces,material,pos,parent=None,bevel=0,rz=0):
    g=B.data.meshes.new(n);g.from_pydata(verts,[],faces);g.update()
    o=add(n,g,pos,parent);g.materials.append(material);o.rotation_euler.z=rz
    if bevel:
        mod=o.modifiers.new('Radius','BEVEL');mod.width=bevel;mod.segments=3
        o.modifiers.new('Edge normals','WEIGHTED_NORMAL')
    return o
def box(n,p,dim,m,b=0,ang=0,parent=None):
    a,q,d=(i*.5 for i in dim)
    v=[(x,y,z)for z in(-d,d) for y in(-q,q)for x in(-a,a)]
    return mesh(n,v,[(2,3,1,0),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)],m,p,parent,b,ang)
felt=mat('Bench',(.014,.031,.03),0,.79,440)
gauge=mat('Thin engraved marks',(.074,.118,.099),.25,.5)
edge=mat('Black hardwood',(.023,.018,.014),.14,.35,70)
metal=mat('Dark brass',(.34,.175,.055),.82,.29,5)
rule=mat('Steel',(.21,.205,.16),.8,.35,30)
red=mat('Carpenter red',(.44,.043,.008),.09,.33,14)
graphite=mat('Graphite',(.018,.02,.019),.55,.37)
wood=mat('Shaved cedar',(.54,.283,.099),.03,.72,12)
paper=mat('Edges',(.62,.58,.436),.04,.63)
black=mat('Scale graduations',(.012,.013,.01),0,.4)
z=-.64
box('Table',(6,5,z-.24),(84,68,.48),felt)
for i in range(-23,36):
    w=.019 if i%5==0 else .008
    box('Mat / N',(i,5,z+.001),(w,60,.0015),gauge)
    box('Mat / E',(7,i,z+.001),(70,w,.0015),gauge)
box('Plinth',(7.5,5,-.391),(15.62,10.62,.48),edge,.075)
box('Lip',(7.5,5,-.258),(15.626,10.626,.023),metal,.009)
box('Foundation',(7.5,5,-.146),(15.31,10.31,.22),black,.022)
def blueprint(tag,x,y,w,angle,layer=0):
    pic=temp/'doc'/(tag+'.png')
    im=B.data.images.load(str(pic));h=w*im.size[1]/im.size[0]
    a=mat(tag,(.75,.73,.62),0,.8)
    t=a.node_tree;g=t.nodes.get('Principled BSDF')
    tex=t.nodes.new('ShaderNodeTexImage');tex.image=im;tex.extension='EXTEND'
    g.inputs['Specular IOR Level'].default_value=.2
    mul=t.nodes.new('ShaderNodeMixRGB');mul.blend_type='MULTIPLY'
    mul.inputs['Fac'].default_value=1;mul.inputs[2].default_value=(.66,.62,.49,1)
    t.links.new(tex.outputs['Color'],mul.inputs[1]);t.links.new(mul.outputs[0],g.inputs['Base Color'])
    q=add('Print holder',None,(x,y,z+.017+layer*.017));q.rotation_euler.z=radians(angle)
    box('Paper',(0,0,-.008),(w,h,.012),paper,.002,0,q)
    o=mesh(tag,[(-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0),(-w/2,h/2,0)],[(0,1,2,3)],a,(0,0,0),q)
    uv=o.data.uv_layers.new()
    for k,p in enumerate(((0,0),(1,0),(1,1),(0,1))):uv.data[k].uv=p
    return q
blueprint('cad02',-1.4,9.62,12.62,11)
blueprint('cad03',-2,9.9,12.28,17,1)
blueprint('cad08',.68,-3.92,12.84,-4)
blueprint('mecha01',.53,-3.64,12.59,-11,1)
blueprint('cad11',16.7,12.5,11.3,-19)
blueprint('mecha04',17.4,12.48,11.42,-11,1)
# Drafting tools, scaled with the six-room model. Pencil is 6.55 m in model units.
def pen(start,angle):
    q=add('Pencil',None,start);q.rotation_euler.z=radians(angle)
    def segment(name,x1,x2,r1,r2,m,n=6):
        vs=[(x,r*cos(2*pi*k/n),r*sin(2*pi*k/n)) for x,r in [(x1,r1),(x2,r2)] for k in range(n)]
        faces=[(i,(i+1)%n,(i+1)%n+n,i+n)for i in range(n)]+[tuple(reversed(range(n))),tuple(range(n,n*2))]
        return mesh(name,vs,faces,m,(0,0,0),q,.002)
    segment('Nib',0,.18,.006,.037,graphite,16)
    segment('Cone',.18,.87,.037,.16,wood)
    segment('Body',.87,6.32,.16,.16,red)
    segment('Grip',6.32,6.49,.16,.16,metal,24)
    segment('Cap',6.49,6.66,.162,.15,black,24)
pen((1.98,-1.31,z+.177),-141)
r=add('Rule',None,(12.75,-3.02,z+.064));r.rotation_euler.z=radians(11)
box('Steel ruler',(0,0,0),(11.8,1.04,.095),rule,.018,0,r)
for i in range(111):
    h=.35 if i%10==0 else .246 if i%5==0 else .129
    box('Scale',(-5.5+i*.1,.511-h/2,.05),(.012,h,.004),black,0,0,r)
    if i%10==0:
        font=B.data.curves.new('Scale label','FONT');font.body=str(i//10);font.align_x='CENTER';font.size=.232
        font.materials.append(black);add('Index',font,(-5.5+i*.1,-.14,.052),r)
for j in range(3):
    box('Spare red lead',(-3.78-j*.26,1.62+j*.09,z+.15),(.11,4.7-j*.81,.09),red if not j else graphite,.013,-.29)
def area(n,at,look,color,watts,sx,sy):
    lamp=B.data.lights.new(n,'AREA');lamp.shape='RECTANGLE'
    lamp.size=sx;lamp.size_y=sy;lamp.color=color;lamp.energy=watts
    v=add(n,lamp,at);aim(v,look);return v
edge1=area('Warm slit',(21.5,6.35,6.95),(9,4,1),(1,.37,.148),1730,1.65,8.6)
area('Window',(3.5,17,11.8),(7.7,5,1),(.42,.78,1),3240,9,5)
area('Top key',(10,-4,14),(10,6,1),(.86,.96,1),1570,12,8)
area('Low reflection',(4,-13,2.5),(6,3,.7),(.41,.72,.81),619,7,.56)
camdata=B.data.cameras.new('Miniature lens');cam=add('Miniature lens',camdata)
camdata.lens=55;camdata.sensor_width=36;camdata.dof.use_dof=True;camdata.dof.aperture_fstop=.46
camdata.dof.aperture_blades=9
sc.camera=cam
def position(f):
    start=f<=144
    u=(f-1)/143 if start else (f-145)/119
    t=.54*u+.46*u*u*(3-2*u)
    az=radians(-62-22*t if start else -125+19*t)
    el=radians(34+17*t if start else 67-9*t)
    dist=(35.65+8.92*t) if start else 42.7+4.78*t
    aimat=V((7.72,4.82,1.21))
    cam.location=aimat+dist*V((cos(az)*cos(el),sin(az)*cos(el),sin(el)))
    aim(cam,aimat);camdata.shift_x=-.173 if start else -.172
    camdata.shift_y=0 if start else .018
    camdata.dof.focus_distance=dist-(4.22-3.27*t) if start else dist-.93
    for obj,energy in fixtures:
        main=energy*(.48 if start else .29)
        if start:
            boost=min(1,max(0,(t-.025-(obj.location.x*.027))/ .34))
            main*=.17+.83*boost*boost*(3-2*boost)
        obj.data.energy=main
    edge1.location.x=20.8+1.75*sin(t*2.9)
    aim(edge1,(9,4,1))
    B.context.view_layer.update()
frames=[1,72,144,145,264] if test else range(1,265)
start=time.time()
for f in frames:
    p=dest/f'{f:04d}.jpg'
    if not test and p.exists() and p.stat().st_size>50000:continue
    position(f);sc.render.filepath=str(p)
    assert 'FINISHED' in B.ops.render.render(write_still=True)
    print('DESK',f,round(time.time()-start,2),flush=True)
