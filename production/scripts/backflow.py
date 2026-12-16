"""An alternate cue at the north return. ST12 G6F. Black head & tail.
This is a 4:3 isolated shadow plate. No attempt to move any physical equipment."""
import bpy as b,sys,os,json
from pathlib import Path
from mathutils import Vector as V,Quaternion as Q,Euler
from math import *
sys.path.insert(0,str(Path(__file__).resolve().parent))
from plan import BUILD,DEPT
d=BUILD/'backflow';d.mkdir(exist_ok=True)
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene;s.name='53.56 / Return air · G6F'
s.render.fps=24;s.frame_start=1;s.frame_end=384
s['start']='53:56 → 54:12';s['unit']='G6V';s['purpose']='只作替影。实演与影版二选一，景门不动。'
s.render.resolution_x=1024;s.render.resolution_y=768;s.render.resolution_percentage=100
s.render.engine='CYCLES';s.cycles.samples=6;s.cycles.use_denoising=True
s.cycles.max_bounces=3;s.cycles.use_adaptive_sampling=True
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
s.render.use_stamp=False;s.render.use_stamp_filename=False;s.render.filepath='//G6F/'
s.world=b.data.worlds.new('Folded black');s.world.color=(0.,0.,0.)
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
s.view_settings.exposure=-.55
inv=json.loads((DEPT['04']/'inventory.json').read_text())
with b.data.libraries.load(str(DEPT['04']/inv['M2']['file']),link=False) as (src,dst):dst.collections=list(src.collections)
c=dst.collections[0];s.collection.children.link(c)
rig=next(o for o in c.objects if o.type=='ARMATURE')
assert len(rig.data.bones)==16 and rig.get('id')=='M2'
assert all(not o.library for o in c.all_objects)
b.data.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
for entry in list(b.data.libraries):
    print('Link audit',entry.name,entry.users)
    assert not any(obj.library==entry for col in [b.data.objects,b.data.meshes,b.data.materials,b.data.images,b.data.armatures,b.data.curves] for obj in col)
    b.data.libraries.remove(entry,do_unlink=True)
assert not b.data.libraries and len(c.all_objects)==96
rig.animation_data_clear();rig.rotation_mode='XYZ';rig.scale=(1,1,1)
for pb in rig.pose.bones:pb.rotation_mode='QUATERNION';pb.rotation_quaternion=Q()
def point(name,data,p,target):
    o=b.data.objects.new(name,data);s.collection.objects.link(o);o.location=p
    o.rotation_euler=(V(target)-V(p)).to_track_quat('-Z','Y').to_euler()
    return o
cam=point('Isolated return',b.data.cameras.new('G6F · 4x3'),(0,-4.5,1.67),(0,0,1.54))
s.camera=cam;cam.data.lens=73;cam.data.clip_start=.04
def paint(n,c,r,m=0.):
    a=b.data.materials.new(n);a.use_nodes=True;t=a.node_tree;bs=t.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(*c,1)
    bs.inputs['Roughness'].default_value=r;bs.inputs['Metallic'].default_value=m
    noise=t.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=32;noise.inputs['Detail'].default_value=4.5
    tex=t.nodes.new('ShaderNodeTexCoord');t.links.new(tex.outputs['Object'],noise.inputs[0])
    u=t.nodes.new('ShaderNodeBump');u.inputs['Strength'].default_value=.26;u.inputs['Distance'].default_value=.005
    t.links.new(noise.outputs[0],u.inputs['Height']);t.links.new(u.outputs[0],bs.inputs['Normal'])
    return a
bar=paint('Matte crop / hidden floor',(.013,.015,.014),.65,.35)
steel=paint('Faded zinc',(.21,.25,.24),.46,.51)
def add(n,p,dim,m,edge=.004):
    b.ops.mesh.primitive_cube_add(size=1,location=p)
    ob=b.context.object;ob.scale=dim;b.ops.object.transform_apply(location=False,rotation=False,scale=True)
    ob.name=n;ob.data.materials.append(m)
    if edge:
        bevel=ob.modifiers.new('round','BEVEL');bevel.width=edge;bevel.segments=3
    return ob
add('Mask',(0,-1.1,.32),(3.5,.11,1.055),bar)
add('Intake lip',(0,-1.21,.861),(3.3,.145,.054),bar)
add('Inner cut',(0,.945,.4),(4.1,.045,.69),bar)
add('Intake return',(0,1.56,1.35),(4.3,.05,4.6),bar)
for j in range(8):
    o=add('Shut vane · %02d'%j,(0,1.17,.748+j*.154),(3.6,.051,.098),steel)
    o.rotation_euler.x=-.19
for side in (-1,1):
    add('Side light trap',(side*1.166,.5,1.45),(.105,1.31,2.95),bar)
    add('Edge',(side*.944,-.824,1.6),(.091,.1,1.53),bar)
def lamp(n,color,p,t,w,h):
    a=b.data.lights.new(n,'AREA');a.shape='RECTANGLE';a.color=color;a.size=w;a.size_y=h
    o=point(n,a,p,t);return a
rake=lamp('A · slivers',(.32,.76,.86),(-.24,1.025,1.126),(.21,1.22,1.132),1.48,.23)
rim=lamp('B · cold rim',(.34,.77,1.),(.19,.815,1.58),(-.27,.123,1.03),1.47,.178)
sodium=lamp('C · west', (1.,.34,.12),(-.96,-.295,.96),(-.05,.22,1.19),.145,.3)
gloss=lamp('D · lip',(.42,.82,.97),(.86,-.785,1.65),(.22,-.39,1.43),.157,.6)
knuckles=lamp('E · folded fingers',(.37,.89,1.),(.643,.052,1.47),(.559,-.562,1.41),.37,.17)
def key(o,k,f,v):setattr(o,k,v);o.keyframe_insert(data_path=k,frame=f)
def light(a,arr):
    for t,x in arr:key(a,'energy',1+round(t*24),x)
light(rake,[(0,0),(.6,0),(2,1.1),(3.9,1.64),(4.04,2.75),(4.31,1.53),(6,1.6),(9.5,1.24),(12,1.84),(13,1.06),(14.5,.68),(15.54,0),(15.96,0)])
light(rim,[(0,0),(1.78,0),(2.45,2.5),(3.33,9.4),(4.09,26),(4.92,8.6),(7,3.7),(8.8,7.5),(10.8,5.1),(12.52,12),(14.66,3.9),(15.62,0)])
light(sodium,[(0,0),(3.03,0),(3.98,4.65),(4.57,1.),(5,0),(8,0),(8.71,.66),(9.8,.35),(11.76,1.47),(13,.18),(13.7,0),(15.96,0)])
light(gloss,[(0,0),(3.68,0),(4.18,.95),(4.64,.12),(5.4,0),(8,0),(9,1.62),(9.3,.89),(10.45,.04),(12,.25),(13,0),(15.96,0)])
light(knuckles,[(0,0),(4,0),(7.44,0),(7.98,1.32),(8.89,4.32),(9.16,4.17),(9.83,2.57),(10.74,1.71),(11.6,.34),(12.28,0),(15.96,0)])
# The stooper climbs from the duct. Feet and any leg resets always remain below the reveal.
# t, shift, yaw, pelvis, spine, head pitch & turn, shoulder twist, roll.
poses=[
(0,-.69,.49,-.93,-44,6,23,14,-23,-5,0),
(1.4,-.66,.44,-.78,-52,5,26,12,-26,-6,0),
(2.47,-.54,.39,-.615,-44,8,20,10,7,0,1),
(3.20,-.50,.31,-.558,-36,7,16,12,-8,4,-5),
(3.57,-.40,.35,-.628,-31,9,23,14,-2,-4,1),
(3.84,-.227,.23,-.27,-26,2,8,6,18,-11,5),
(4.0,-.094,.104,-.038,-20,-6,-17,-14,13,-9,1),
(4.132,-.061,.078,.017,-13,-8,-12,-7,22,-5,1),
(4.42,-.07,.122,-.122,-18,3,10,12,15,4,4),
(4.76,-.113,.169,-.093,-16,-2,6,7,9,5,3),
(5.17,-.072,.18,-.068,-15,-1,6,-4,2,2,-3),
(5.98,-.024,.174,-.106,-9,2,6,3,8,-3,-1),
(7.48,.009,.185,-.128,-9,3,5,3,4,-3,2),
(7.91,.048,.18,-.113,-6,1,0,-4,18,3,5),
(8.11,.113,.155,-.105,7,0,-4,-9,32,10,7),
(8.75,.193,.16,-.041,13,-2,-11,-5,21,4,0),
(9.05,.184,.148,-.027,15,-2,-9,-6,19,3,-3),
(9.3,.2,.139,-.079,14,-1,-5,4,11,2,-1),
(10.1,.225,.15,-.143,22,7,6,12,4,1,2),
(10.91,.227,.17,-.146,19,5,3,10,3,0,-2),
(11.68,.206,.187,-.112,21,4,1,6,-5,1,-3),
(12.18,.151,.19,-.118,13,2,-1,-8,-32,-9,1),
(12.5,.082,.212,-.146,-8,4,4,-9,-37,-5,0),
(13.07,-.112,.22,-.217,-36,5,11,-5,-18,-9,2),
(13.68,-.285,.253,-.276,-53,7,11,7,-11,2,4),
(14.04,-.381,.24,-.318,-63,6,14,9,-6,-4,-1),
(14.52,-.498,.312,-.383,-70,4,18,5,-3,5,-2),
(15.06,-.644,.32,-.72,-78,3,19,13,-4,5,3),
(15.6,-.805,.36,-1.12,-80,3,22,19,-4,5,3),(15.96,-.99,.4,-1.29,-85,3,19,10,-8,4,1)]
last={}
def posebn(n,t,rx=0.,ry=0.,rz=0.):
    pb=rig.pose.bones[n];r=rig.data.bones[n].matrix_local.to_quaternion()
    v=r.inverted()@Euler(tuple(map(radians,(rx,ry,rz)))).to_quaternion()@r
    if n in last and last[n].dot(v)<0:v.negate()
    key(pb,'rotation_quaternion',t,v);last[n]=v
for t,x,y,z,yaw,hip,sp,h,turn,tw,roll in poses:
    fr=round(24*t)+1
    key(rig,'location',fr,(x,y,z));key(rig,'rotation_euler',fr,(0,0,radians(yaw)))
    posebn('pelvis',fr,hip,0,0);posebn('spine',fr,sp,roll*.51,tw)
    posebn('head',fr,h,roll,turn)
    for name,sgn in [('L',1),('R',-1)]:
        posebn('thigh.'+name,fr,-22+7*cos(t*3)*sgn-hip)
        posebn('shin.'+name,fr,19+4*sin(t*3)*sgn)
# 2-bone arms: the target is held still while the head turns independently.
def smooth(t,a,b):
    p=min(1,max(0.,(t-a)/(b-a)));return p*p*(3-2*p)
def get(t,path):
    for (a,*p),(z,*q) in zip(path,path[1:]):
        if t<=z:return [x+(y-x)*smooth(t,a,z)for x,y in zip(p,q)]
    return path[-1][1:]
def arm(side,e,point,dr,f):
    bones=[rig.pose.bones[n+'.'+side]for n in ['upperarm','forearm','palm']]
    inv=rig.matrix_world.inverted()
    a=bones[0].head.copy()
    l1,l2=(pb.bone.length for pb in bones[:2])
    goal=inv@point-a
    v=goal.normalized();d=max(abs(l1-l2)+.018,min(l1+l2-.026,goal.length))
    bias=inv.to_3x3()@V((.84*e,.61,-.9));bend=(bias-v*v.dot(bias)).normalized()
    along=(l1*l1-l2*l2+d*d)/(2*d)
    elbow=a+along*v+bend*sqrt(max(0,l1*l1-along*along))
    for pb,vec in zip(bones,(elbow-a,a+v*d-elbow,inv.to_3x3()@dr)):
        rest=pb.bone.matrix_local.to_quaternion()
        q=pb.parent.matrix.to_quaternion()@pb.parent.bone.matrix_local.to_quaternion().inverted()@rest
        r=q.inverted()@(q@V((0,1,0))).rotation_difference(vec.normalized())@q
        if pb.name in last and last[pb.name].dot(r)<0:r.negate()
        key(pb,'rotation_quaternion',f,r);last[pb.name]=r;b.context.view_layer.update()
    return (rig.matrix_world@bones[-1].head-point).length
left=[(0,-.13,-.3,.42,.32,-.22,.84),(1.69,-.15,-.27,.61,.29,-.32,.76),(2.43,-.086,-.31,.874,.23,-.55,.13),
 (3.42,-.086,-.31,.874,.23,-.55,.13),(3.78,.076,-.31,1.061,.39,-.68,.39),
 (4.06,.225,-.506,1.173,.2,-.28,.94),(5.17,.225,-.506,1.173,.34,-.28,.94),(5.62,.231,-.45,1.03,.38,-.55,.42),
 (7.62,.28,-.33,.86,.21,-.46,.01),(8.53,.58,-.44,1.066,.45,-.54,.44),
 (8.95,.498,-.513,1.313,.24,-.53,.91),(9.98,.498,-.513,1.313,.23,-.46,.96),(10.89,.541,-.452,1.143,.25,-.372,.76),
 (11.75,.604,-.392,1.084,.52,-.45,.49),(12.7,.38,-.44,.89,.16,-.92,.17),(13.7,-.054,-.438,.96,-.49,-.41,.43),
 (14.7,-.31,-.35,.893,-.7,-.32,.48),(15.55,-.64,-.29,.42,-.37,-.29,.19)]
right=[(0,-.7,.04,.116,-.11,-.74,.56),(2.4,-.827,-.098,.54,-.39,-.5,.66),(3.56,-.646,-.034,.64,-.21,-.47,.9),
 (3.86,-.584,-.35,1.256,-.28,-.5,1),(4,-.549,-.522,1.434,-.28,-.24,1.),
 (4.7,-.549,-.522,1.434,-.21,-.24,.9),(5.52,-.53,-.51,1.294,-.21,-.33,.89),(6.86,-.453,-.49,1.221,-.14,-.25,.968),
 (7.72,-.453,-.49,1.221,-.14,-.25,.968),(8.45,-.192,-.34,.972,.02,-.67,.51),(9.11,-.196,-.369,.958,.19,-.68,.03),
 (11.62,-.152,-.385,.921,.25,-.59,.11),(12.61,-.351,-.358,1.093,-.25,-.6,.41),
 (13.49,-.73,-.156,1.19,-.68,-.5,.41),(14.44,-.716,.103,.872,-.69,-.22,.484),(15.72,-.88,.16,.107,-.34,.071,.832)]
for f in [*range(1,385,2),384]:
    s.frame_set(f);t=(f-1)/24
    for side,k,values in [('R',-1,right),('L',1,left)]:
        p=get(t,values)
        err=arm(side,k,V(p[:3]),V(p[3:]),f)
        if f in [97,99,111,217,231]:print('contact',f,side,round(err*1000),flush=True)
for f,n in [(1,'53:56 · 预置黑'),(97,'54:00 · 第一撞'),(193,'54:04 · 换气'),(217,'54:05 · 吞字'),(313,'54:09 · 姐姐挡住'),(373,'54:11.5 · 西退')]:
    s.timeline_markers.new(n,frame=f)
s.frame_set(100)
for a in b.context.screen.areas:
    if a.type=='VIEW_3D':a.spaces.active.region_3d.view_perspective='CAMERA';a.spaces.active.overlay.show_overlays=False
b.context.preferences.filepaths.save_version=0
if 'save' in sys.argv:
    b.ops.wm.save_as_mainfile(filepath=str(DEPT['04']/'ST12_回风替影.blend'),compress=True)
if 'proof' in sys.argv:
    s.render.resolution_percentage=46;s.cycles.samples=4
    for f in (1,45,72,87,97,103,126,179,218,239,304,333,353,374):
        s.frame_set(f);s.render.filepath=str(d/f'test{f:03d}.png')
        b.ops.render.render(write_still=True)
        print('G6F',f,flush=True)
if 'render' in sys.argv:
    s.render.use_persistent_data=True
    s.render.threads_mode='FIXED';s.render.threads=5
    s.cycles.device='CPU'
    for f in range(1,385):
        p=d/f'{f:04d}.png'
        if os.getenv('RESUME') and p.is_file() and p.stat().st_size>1000:continue
        s.frame_set(f)
        s.render.filepath=str(p)
        b.ops.render.render(write_still=True)
        print('G6F',f,flush=True)
